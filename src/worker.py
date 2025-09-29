#!/usr/bin/env python3
"""
Worker de Processamento Assíncrono para FIAP Threat Modeling AI
Processa análises em background usando SQS e LocalStack
"""

import json
import time
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional
import boto3
import redis
from concurrent.futures import ThreadPoolExecutor
import threading

# Adiciona o diretório src ao path
sys.path.append(os.path.dirname(__file__))

from cache_service import IntelligentCacheService
from .image_analyzer import ImageAnalyzer
from .stride_analyzer import StrideAnalyzer
from diagram_corrector import DiagramCorrector
from config import Config

class AsyncWorker:
    """Worker para processamento assíncrono de análises"""
    
    def __init__(self):
        self.endpoint_url = os.getenv('AWS_ENDPOINT_URL', 'http://localhost:4566')
        self.region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
        
        # Clientes AWS
        self.sqs = boto3.client('sqs', endpoint_url=self.endpoint_url,
                               aws_access_key_id='test',
                               aws_secret_access_key='test',
                               region_name=self.region)
        
        self.s3 = boto3.client('s3', endpoint_url=self.endpoint_url,
                              aws_access_key_id='test',
                              aws_secret_access_key='test',
                              region_name=self.region)
        
        # Redis para comunicação
        self.redis = redis.Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379'))
        
        # Serviços
        self.cache_service = IntelligentCacheService()
        self.image_analyzer = ImageAnalyzer()
        self.stride_analyzer = StrideAnalyzer()
        self.diagram_corrector = DiagramCorrector()
        
        # Configurações
        self.bucket_name = os.getenv('S3_BUCKET', 'threat-modeling-images')
        self.max_workers = int(os.getenv('MAX_WORKERS', '4'))
        self.running = False
        
        # URLs das filas
        self.queue_urls = {
            'image_analysis': self.get_queue_url('claude-analysis-queue'),
            'report_generation': self.get_queue_url('report-generation-queue'),
            'diagram_correction': self.get_queue_url('diagram-correction-queue')
        }
    
    def get_queue_url(self, queue_name: str) -> str:
        """Obtém URL da fila SQS"""
        try:
            response = self.sqs.get_queue_url(QueueName=queue_name)
            return response['QueueUrl']
        except Exception as e:
            print(f"Erro ao obter URL da fila {queue_name}: {e}")
            return None
    
    def start_worker(self):
        """Inicia o worker de processamento"""
        print("🚀 Iniciando worker de processamento assíncrono...")
        print(f"📊 Máximo de workers: {self.max_workers}")
        print(f"📬 Filas monitoradas: {list(self.queue_urls.keys())}")
        
        self.running = True
        
        # Criar pool de threads para processamento paralelo
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Iniciar workers para cada fila
            futures = []
            
            # Worker para análise de imagens
            futures.append(executor.submit(self.process_image_analysis_queue))
            
            # Worker para geração de relatórios
            futures.append(executor.submit(self.process_report_generation_queue))
            
            # Worker para correção de diagramas
            futures.append(executor.submit(self.process_diagram_correction_queue))
            
            # Worker para limpeza de cache
            futures.append(executor.submit(self.cleanup_worker))
            
            # Aguardar todos os workers
            try:
                for future in futures:
                    future.result()
            except KeyboardInterrupt:
                print("\n⏹️ Parando worker...")
                self.running = False
            except Exception as e:
                print(f"❌ Erro no worker: {e}")
                self.running = False
    
    def process_image_analysis_queue(self):
        """Processa fila de análise de imagens"""
        queue_url = self.queue_urls['image_analysis']
        if not queue_url:
            print("❌ URL da fila de análise de imagens não disponível")
            return
        
        print("🖼️ Worker de análise de imagens iniciado")
        
        while self.running:
            try:
                # Receber mensagens da fila
                response = self.sqs.receive_message(
                    QueueUrl=queue_url,
                    MaxNumberOfMessages=1,
                    WaitTimeSeconds=20,
                    VisibilityTimeoutSeconds=300
                )
                
                if 'Messages' in response:
                    for message in response['Messages']:
                        try:
                            # Processar mensagem
                            self.process_image_analysis_message(message)
                            
                            # Remover mensagem da fila
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                            
                        except Exception as e:
                            print(f"❌ Erro ao processar mensagem: {e}")
                            # Em caso de erro, remover mensagem para evitar loop
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                
            except Exception as e:
                print(f"❌ Erro na fila de análise de imagens: {e}")
                time.sleep(5)
    
    def process_image_analysis_message(self, message: Dict[str, Any]):
        """Processa uma mensagem de análise de imagem"""
        try:
            # Parse da mensagem
            body = json.loads(message['Body'])
            image_s3_key = body['image_s3_key']
            user_id = body['user_id']
            analysis_type = body.get('analysis_type', 'full')
            
            print(f"🔄 Processando análise: {image_s3_key}")
            
            # Download da imagem do S3
            local_image_path = self.download_image_from_s3(image_s3_key)
            if not local_image_path:
                raise Exception("Falha ao baixar imagem do S3")
            
            # Gerar hash da imagem para cache
            image_hash = self.cache_service.generate_image_hash(local_image_path)
            
            # Análise com cache inteligente
            analysis_result = self.cache_service.analyze_with_cache(
                'image_analysis',
                image_hash,
                self.perform_image_analysis,
                local_image_path,
                analysis_type
            )
            
            # Salvar resultado no S3
            result_s3_key = f"analysis_results/{user_id}/{image_hash}.json"
            self.upload_result_to_s3(result_s3_key, analysis_result)
            
            # Notificar usuário via Redis
            self.notify_user(user_id, {
                'status': 'completed',
                'analysis_type': 'image_analysis',
                'result_s3_key': result_s3_key,
                'image_hash': image_hash
            })
            
            print(f"✅ Análise concluída: {image_hash}")
            
            # Limpar arquivo local
            os.remove(local_image_path)
            
        except Exception as e:
            print(f"❌ Erro no processamento: {e}")
            # Notificar erro
            if 'user_id' in locals():
                self.notify_user(user_id, {
                    'status': 'error',
                    'error': str(e)
                })
    
    def perform_image_analysis(self, image_path: str, analysis_type: str) -> Dict[str, Any]:
        """Executa análise de imagem"""
        try:
            # Análise de componentes
            components = self.image_analyzer.analyze_architecture(image_path)
            
            # Análise de ameaças STRIDE
            threats = self.stride_analyzer.analyze_threats(components)
            
            # Análise de vulnerabilidades
            vulnerabilities = self.stride_analyzer.analyze_vulnerabilities(components)
            
            return {
                'components': components,
                'threats': threats,
                'vulnerabilities': vulnerabilities,
                'analysis_type': analysis_type,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Erro na análise de imagem: {e}")
            raise
    
    def process_report_generation_queue(self):
        """Processa fila de geração de relatórios"""
        queue_url = self.queue_urls['report_generation']
        if not queue_url:
            return
        
        print("📄 Worker de geração de relatórios iniciado")
        
        while self.running:
            try:
                response = self.sqs.receive_message(
                    QueueUrl=queue_url,
                    MaxNumberOfMessages=1,
                    WaitTimeSeconds=20,
                    VisibilityTimeoutSeconds=180
                )
                
                if 'Messages' in response:
                    for message in response['Messages']:
                        try:
                            self.process_report_generation_message(message)
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                        except Exception as e:
                            print(f"❌ Erro ao processar relatório: {e}")
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                
            except Exception as e:
                print(f"❌ Erro na fila de relatórios: {e}")
                time.sleep(5)
    
    def process_report_generation_message(self, message: Dict[str, Any]):
        """Processa geração de relatório"""
        try:
            body = json.loads(message['Body'])
            user_id = body['user_id']
            analysis_data = body['analysis_data']
            report_type = body.get('report_type', 'html')
            
            print(f"📄 Gerando relatório: {report_type}")
            
            # Gerar relatório (implementar conforme necessário)
            report_result = self.generate_report(analysis_data, report_type)
            
            # Upload do relatório para S3
            report_s3_key = f"reports/{user_id}/{datetime.now().strftime('%Y%m%d_%H%M%S')}.{report_type}"
            self.upload_result_to_s3(report_s3_key, report_result)
            
            # Notificar usuário
            self.notify_user(user_id, {
                'status': 'completed',
                'analysis_type': 'report_generation',
                'report_s3_key': report_s3_key,
                'report_type': report_type
            })
            
        except Exception as e:
            print(f"❌ Erro na geração de relatório: {e}")
            raise
    
    def process_diagram_correction_queue(self):
        """Processa fila de correção de diagramas"""
        queue_url = self.queue_urls['diagram_correction']
        if not queue_url:
            return
        
        print("🎨 Worker de correção de diagramas iniciado")
        
        while self.running:
            try:
                response = self.sqs.receive_message(
                    QueueUrl=queue_url,
                    MaxNumberOfMessages=1,
                    WaitTimeSeconds=20,
                    VisibilityTimeoutSeconds=300
                )
                
                if 'Messages' in response:
                    for message in response['Messages']:
                        try:
                            self.process_diagram_correction_message(message)
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                        except Exception as e:
                            print(f"❌ Erro ao processar diagrama: {e}")
                            self.sqs.delete_message(
                                QueueUrl=queue_url,
                                ReceiptHandle=message['ReceiptHandle']
                            )
                
            except Exception as e:
                print(f"❌ Erro na fila de diagramas: {e}")
                time.sleep(5)
    
    def process_diagram_correction_message(self, message: Dict[str, Any]):
        """Processa correção de diagrama"""
        try:
            body = json.loads(message['Body'])
            user_id = body['user_id']
            image_s3_key = body['image_s3_key']
            analysis_data = body['analysis_data']
            threats_data = body['threats_data']
            
            print(f"🎨 Corrigindo diagrama: {image_s3_key}")
            
            # Download da imagem
            local_image_path = self.download_image_from_s3(image_s3_key)
            if not local_image_path:
                raise Exception("Falha ao baixar imagem")
            
            # Gerar diagrama corrigido
            corrected_diagram_path = self.diagram_corrector.generate_corrected_diagram(
                local_image_path, analysis_data, threats_data, {}
            )
            
            # Upload do diagrama corrigido para S3
            corrected_s3_key = f"corrected_diagrams/{user_id}/{os.path.basename(corrected_diagram_path)}"
            self.upload_file_to_s3(corrected_diagram_path, corrected_s3_key)
            
            # Notificar usuário
            self.notify_user(user_id, {
                'status': 'completed',
                'analysis_type': 'diagram_correction',
                'corrected_diagram_s3_key': corrected_s3_key
            })
            
            # Limpar arquivos locais
            os.remove(local_image_path)
            os.remove(corrected_diagram_path)
            
        except Exception as e:
            print(f"❌ Erro na correção de diagrama: {e}")
            raise
    
    def cleanup_worker(self):
        """Worker para limpeza periódica do cache"""
        print("🧹 Worker de limpeza iniciado")
        
        while self.running:
            try:
                # Limpar cache expirado a cada 30 minutos
                time.sleep(1800)
                
                if self.running:
                    removed_count = self.cache_service.cleanup_expired_cache()
                    print(f"🧹 Limpeza concluída: {removed_count} itens removidos")
                
            except Exception as e:
                print(f"❌ Erro na limpeza: {e}")
                time.sleep(60)
    
    def download_image_from_s3(self, s3_key: str) -> Optional[str]:
        """Download de imagem do S3"""
        try:
            local_path = f"/tmp/{os.path.basename(s3_key)}"
            self.s3.download_file(self.bucket_name, s3_key, local_path)
            return local_path
        except Exception as e:
            print(f"Erro ao baixar imagem do S3: {e}")
            return None
    
    def upload_result_to_s3(self, s3_key: str, data: Dict[str, Any]):
        """Upload de resultado para S3"""
        try:
            json_data = json.dumps(data, indent=2)
            self.s3.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=json_data,
                ContentType='application/json'
            )
        except Exception as e:
            print(f"Erro ao fazer upload para S3: {e}")
    
    def upload_file_to_s3(self, local_path: str, s3_key: str):
        """Upload de arquivo para S3"""
        try:
            self.s3.upload_file(local_path, self.bucket_name, s3_key)
        except Exception as e:
            print(f"Erro ao fazer upload de arquivo para S3: {e}")
    
    def notify_user(self, user_id: str, notification: Dict[str, Any]):
        """Notifica usuário via Redis"""
        try:
            notification['timestamp'] = datetime.now().isoformat()
            self.redis.lpush(f"notifications:{user_id}", json.dumps(notification))
            self.redis.expire(f"notifications:{user_id}", 86400)  # 24h
        except Exception as e:
            print(f"Erro ao notificar usuário: {e}")
    
    def generate_report(self, analysis_data: Dict[str, Any], report_type: str) -> Dict[str, Any]:
        """Gera relatório (implementação básica)"""
        # Implementar geração de relatório conforme necessário
        return {
            'report_type': report_type,
            'data': analysis_data,
            'generated_at': datetime.now().isoformat()
        }
    
    def get_worker_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do worker"""
        try:
            # Estatísticas das filas
            queue_stats = {}
            for queue_name, queue_url in self.queue_urls.items():
                if queue_url:
                    try:
                        attrs = self.sqs.get_queue_attributes(
                            QueueUrl=queue_url,
                            AttributeNames=['ApproximateNumberOfMessages', 'ApproximateNumberOfMessagesNotVisible']
                        )
                        queue_stats[queue_name] = {
                            'messages': attrs['Attributes'].get('ApproximateNumberOfMessages', '0'),
                            'in_flight': attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', '0')
                        }
                    except:
                        queue_stats[queue_name] = {'error': 'unavailable'}
            
            # Estatísticas do cache
            cache_stats = self.cache_service.get_cache_stats()
            
            return {
                'worker_status': 'running' if self.running else 'stopped',
                'max_workers': self.max_workers,
                'queue_stats': queue_stats,
                'cache_stats': cache_stats,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': str(e)}

def main():
    """Função principal do worker"""
    print("🛡️ FIAP Threat Modeling AI - Worker de Processamento Assíncrono")
    print("=" * 70)
    
    worker = AsyncWorker()
    
    try:
        worker.start_worker()
    except KeyboardInterrupt:
        print("\n⏹️ Worker interrompido pelo usuário")
    except Exception as e:
        print(f"❌ Erro fatal no worker: {e}")
    finally:
        worker.running = False
        print("👋 Worker finalizado")

if __name__ == "__main__":
    main()
