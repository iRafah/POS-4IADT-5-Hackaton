#!/usr/bin/env python3
"""
Aplicação Principal FIAP Threat Modeling AI com LocalStack
Migração completa para arquitetura LocalStack
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import boto3
import redis

# Adiciona o diretório src ao path
sys.path.append(os.path.dirname(__file__))

from cache_service import IntelligentCacheService
from .image_analyzer import ImageAnalyzer
from .stride_analyzer import StrideAnalyzer
from diagram_corrector import DiagramCorrector
from config import Config

# Inicializar Flask
app = Flask(__name__)
CORS(app)

# Configurações LocalStack
AWS_ENDPOINT_URL = os.getenv('AWS_ENDPOINT_URL', 'http://localhost:4566')
AWS_REGION = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
S3_BUCKET = os.getenv('S3_BUCKET', 'threat-modeling-images')
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')

# Clientes AWS
s3_client = boto3.client('s3', endpoint_url=AWS_ENDPOINT_URL,
                        aws_access_key_id='test',
                        aws_secret_access_key='test',
                        region_name=AWS_REGION)

sqs_client = boto3.client('sqs', endpoint_url=AWS_ENDPOINT_URL,
                         aws_access_key_id='test',
                         aws_secret_access_key='test',
                         region_name=AWS_REGION)

# Redis
redis_client = redis.Redis.from_url(REDIS_URL)

# Serviços
cache_service = IntelligentCacheService()
image_analyzer = ImageAnalyzer()
stride_analyzer = StrideAnalyzer()
diagram_corrector = DiagramCorrector()

# URLs das filas
QUEUE_URLS = {
    'image_analysis': None,
    'report_generation': None,
    'diagram_correction': None
}

def initialize_localstack():
    """Inicializa recursos LocalStack"""
    global QUEUE_URLS
    
    try:
        # Obter URLs das filas
        for queue_name in QUEUE_URLS.keys():
            try:
                response = sqs_client.get_queue_url(QueueName=f'claude-{queue_name}-queue')
                QUEUE_URLS[queue_name] = response['QueueUrl']
                print(f"✅ Fila {queue_name} conectada")
            except Exception as e:
                print(f"⚠️ Fila {queue_name} não disponível: {e}")
        
        # Verificar bucket S3
        try:
            s3_client.head_bucket(Bucket=S3_BUCKET)
            print(f"✅ Bucket S3 {S3_BUCKET} disponível")
        except:
            print(f"⚠️ Bucket S3 {S3_BUCKET} não encontrado")
        
        print("🚀 LocalStack inicializado com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro na inicialização LocalStack: {e}")

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check"""
    try:
        # Verificar Redis
        redis_client.ping()
        redis_status = "OK"
    except:
        redis_status = "ERROR"
    
    try:
        # Verificar S3
        s3_client.head_bucket(Bucket=S3_BUCKET)
        s3_status = "OK"
    except:
        s3_status = "ERROR"
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'redis': redis_status,
            's3': s3_status,
            'localstack': 'OK'
        }
    })

@app.route('/api/v1/analyze', methods=['POST'])
def analyze_image():
    """Endpoint para análise de imagem com cache"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        analysis_type = data.get('analysis_type', 'full')
        user_id = data.get('user_id', 'anonymous')
        
        if not image_path:
            return jsonify({'error': 'image_path é obrigatório'}), 400
        
        # Upload da imagem para S3
        s3_key = f"uploads/{user_id}/{os.path.basename(image_path)}"
        s3_client.upload_file(image_path, S3_BUCKET, s3_key)
        
        # Gerar hash da imagem
        image_hash = cache_service.generate_image_hash(image_path)
        
        # Verificar cache primeiro
        cached_result = cache_service.get_cached_analysis('image_analysis', image_hash)
        if cached_result:
            return jsonify({
                'success': True,
                'from_cache': True,
                'result': cached_result,
                'image_hash': image_hash
            })
        
        # Se não estiver em cache, enfileirar para processamento assíncrono
        if QUEUE_URLS['image_analysis']:
            message = {
                'image_s3_key': s3_key,
                'user_id': user_id,
                'analysis_type': analysis_type,
                'image_hash': image_hash
            }
            
            sqs_client.send_message(
                QueueUrl=QUEUE_URLS['image_analysis'],
                MessageBody=json.dumps(message)
            )
            
            return jsonify({
                'success': True,
                'from_cache': False,
                'status': 'queued',
                'message': 'Análise enfileirada para processamento',
                'image_hash': image_hash
            })
        else:
            # Processamento síncrono se fila não disponível
            result = cache_service.analyze_with_cache(
                'image_analysis',
                image_hash,
                perform_image_analysis,
                image_path,
                analysis_type
            )
            
            return jsonify({
                'success': True,
                'from_cache': False,
                'result': result,
                'image_hash': image_hash
            })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise: {str(e)}'}), 500

def perform_image_analysis(image_path: str, analysis_type: str) -> Dict[str, Any]:
    """Executa análise de imagem"""
    try:
        # Análise de componentes
        components = image_analyzer.analyze_architecture(image_path)
        
        # Análise de ameaças
        threats = stride_analyzer.analyze_threats(components)
        
        # Análise de vulnerabilidades
        vulnerabilities = stride_analyzer.analyze_vulnerabilities(components)
        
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

@app.route('/api/v1/diagram/correct', methods=['POST'])
def correct_diagram():
    """Endpoint para correção de diagrama"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        analysis_data = data.get('analysis_data')
        threats_data = data.get('threats_data')
        vulnerabilities_data = data.get('vulnerabilities_data', {})
        user_id = data.get('user_id', 'anonymous')
        
        if not all([image_path, analysis_data, threats_data]):
            return jsonify({'error': 'Parâmetros obrigatórios ausentes'}), 400
        
        # Upload da imagem para S3
        s3_key = f"uploads/{user_id}/{os.path.basename(image_path)}"
        s3_client.upload_file(image_path, S3_BUCKET, s3_key)
        
        # Enfileirar para processamento assíncrono
        if QUEUE_URLS['diagram_correction']:
            message = {
                'image_s3_key': s3_key,
                'user_id': user_id,
                'analysis_data': analysis_data,
                'threats_data': threats_data,
                'vulnerabilities_data': vulnerabilities_data
            }
            
            sqs_client.send_message(
                QueueUrl=QUEUE_URLS['diagram_correction'],
                MessageBody=json.dumps(message)
            )
            
            return jsonify({
                'success': True,
                'status': 'queued',
                'message': 'Correção de diagrama enfileirada'
            })
        else:
            # Processamento síncrono
            corrected_path = diagram_corrector.generate_corrected_diagram(
                image_path, analysis_data, threats_data, vulnerabilities_data
            )
            
            return jsonify({
                'success': True,
                'corrected_diagram_path': corrected_path
            })
    
    except Exception as e:
        return jsonify({'error': f'Erro na correção: {str(e)}'}), 500

@app.route('/api/v1/reports', methods=['POST'])
def generate_report():
    """Endpoint para geração de relatórios"""
    try:
        data = request.get_json()
        analysis_data = data.get('analysis_data')
        report_type = data.get('report_type', 'html')
        user_id = data.get('user_id', 'anonymous')
        
        if not analysis_data:
            return jsonify({'error': 'analysis_data é obrigatório'}), 400
        
        # Enfileirar para processamento assíncrono
        if QUEUE_URLS['report_generation']:
            message = {
                'user_id': user_id,
                'analysis_data': analysis_data,
                'report_type': report_type
            }
            
            sqs_client.send_message(
                QueueUrl=QUEUE_URLS['report_generation'],
                MessageBody=json.dumps(message)
            )
            
            return jsonify({
                'success': True,
                'status': 'queued',
                'message': 'Geração de relatório enfileirada'
            })
        else:
            # Processamento síncrono básico
            report_data = {
                'report_type': report_type,
                'data': analysis_data,
                'generated_at': datetime.now().isoformat()
            }
            
            return jsonify({
                'success': True,
                'report': report_data
            })
    
    except Exception as e:
        return jsonify({'error': f'Erro na geração de relatório: {str(e)}'}), 500

@app.route('/api/v1/cache/stats')
def cache_stats():
    """Estatísticas do cache"""
    try:
        stats = cache_service.get_cache_stats()
        savings = cache_service.get_cost_savings()
        
        return jsonify({
            'success': True,
            'cache_stats': stats,
            'cost_savings': savings
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao obter estatísticas: {str(e)}'}), 500

@app.route('/api/v1/notifications/<user_id>')
def get_notifications(user_id: str):
    """Obtém notificações do usuário"""
    try:
        notifications = []
        
        # Buscar notificações no Redis
        notification_key = f"notifications:{user_id}"
        raw_notifications = redis_client.lrange(notification_key, 0, -1)
        
        for raw_notification in raw_notifications:
            try:
                notification = json.loads(raw_notification)
                notifications.append(notification)
            except:
                continue
        
        return jsonify({
            'success': True,
            'notifications': notifications
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao obter notificações: {str(e)}'}), 500

@app.route('/api/v1/worker/stats')
def worker_stats():
    """Estatísticas do worker"""
    try:
        # Estatísticas das filas
        queue_stats = {}
        for queue_name, queue_url in QUEUE_URLS.items():
            if queue_url:
                try:
                    attrs = sqs_client.get_queue_attributes(
                        QueueUrl=queue_url,
                        AttributeNames=['ApproximateNumberOfMessages', 'ApproximateNumberOfMessagesNotVisible']
                    )
                    queue_stats[queue_name] = {
                        'messages': attrs['Attributes'].get('ApproximateNumberOfMessages', '0'),
                        'in_flight': attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', '0')
                    }
                except:
                    queue_stats[queue_name] = {'error': 'unavailable'}
        
        return jsonify({
            'success': True,
            'queue_stats': queue_stats,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao obter estatísticas do worker: {str(e)}'}), 500

@app.route('/api/v1/s3/upload', methods=['POST'])
def upload_to_s3():
    """Upload de arquivo para S3"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['file']
        user_id = request.form.get('user_id', 'anonymous')
        
        if file.filename == '':
            return jsonify({'error': 'Nome do arquivo vazio'}), 400
        
        # Upload para S3
        s3_key = f"uploads/{user_id}/{file.filename}"
        s3_client.upload_fileobj(file, S3_BUCKET, s3_key)
        
        # Gerar URL assinada
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': s3_key},
            ExpiresIn=3600
        )
        
        return jsonify({
            'success': True,
            's3_key': s3_key,
            'presigned_url': presigned_url
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro no upload: {str(e)}'}), 500

@app.route('/api/v1/s3/download/<path:s3_key>')
def download_from_s3(s3_key: str):
    """Download de arquivo do S3"""
    try:
        # Gerar URL assinada
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': s3_key},
            ExpiresIn=3600
        )
        
        return jsonify({
            'success': True,
            'download_url': presigned_url
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro no download: {str(e)}'}), 500

@app.route('/api/v1/cache/cleanup', methods=['POST'])
def cleanup_cache():
    """Limpeza manual do cache"""
    try:
        removed_count = cache_service.cleanup_expired_cache()
        
        return jsonify({
            'success': True,
            'removed_items': removed_count,
            'message': f'{removed_count} itens removidos do cache'
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na limpeza: {str(e)}'}), 500

def main():
    """Função principal"""
    print("🛡️ FIAP Threat Modeling AI - LocalStack Edition")
    print("=" * 60)
    
    # Inicializar LocalStack
    initialize_localstack()
    
    # Iniciar aplicação
    print("🌐 Iniciando servidor web...")
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    main()
