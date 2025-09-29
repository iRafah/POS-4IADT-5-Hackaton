#!/usr/bin/env python3
"""
Script de Monitoramento LocalStack para FIAP Threat Modeling AI
Monitora performance, custos e saúde dos serviços
"""

import requests
import json
import time
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, List
import boto3
import redis

class LocalStackMonitor:
    """Monitor de serviços LocalStack"""
    
    def __init__(self):
        self.app_url = "http://localhost:5000"
        self.localstack_url = "http://localhost:4566"
        self.redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        
        # Clientes
        self.redis = redis.Redis.from_url(self.redis_url)
        self.s3 = boto3.client('s3', endpoint_url=self.localstack_url,
                              aws_access_key_id='test',
                              aws_secret_access_key='test')
        self.sqs = boto3.client('sqs', endpoint_url=self.localstack_url,
                               aws_access_key_id='test',
                               aws_secret_access_key='test')
    
    def check_health(self) -> Dict[str, Any]:
        """Verifica saúde dos serviços"""
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'services': {}
        }
        
        # Aplicação principal
        try:
            response = requests.get(f"{self.app_url}/health", timeout=5)
            if response.status_code == 200:
                health_status['services']['application'] = {
                    'status': 'healthy',
                    'response_time': response.elapsed.total_seconds()
                }
            else:
                health_status['services']['application'] = {
                    'status': 'unhealthy',
                    'error': f"HTTP {response.status_code}"
                }
        except Exception as e:
            health_status['services']['application'] = {
                'status': 'unhealthy',
                'error': str(e)
            }
        
        # LocalStack
        try:
            response = requests.get(f"{self.localstack_url}/_localstack/health", timeout=5)
            if response.status_code == 200:
                health_status['services']['localstack'] = {
                    'status': 'healthy',
                    'response_time': response.elapsed.total_seconds()
                }
            else:
                health_status['services']['localstack'] = {
                    'status': 'unhealthy',
                    'error': f"HTTP {response.status_code}"
                }
        except Exception as e:
            health_status['services']['localstack'] = {
                'status': 'unhealthy',
                'error': str(e)
            }
        
        # Redis
        try:
            self.redis.ping()
            health_status['services']['redis'] = {
                'status': 'healthy',
                'response_time': 0.001  # Ping é muito rápido
            }
        except Exception as e:
            health_status['services']['redis'] = {
                'status': 'unhealthy',
                'error': str(e)
            }
        
        # S3
        try:
            self.s3.list_buckets()
            health_status['services']['s3'] = {
                'status': 'healthy',
                'response_time': 0.1
            }
        except Exception as e:
            health_status['services']['s3'] = {
                'status': 'unhealthy',
                'error': str(e)
            }
        
        return health_status
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas do cache"""
        try:
            response = requests.get(f"{self.app_url}/api/v1/cache/stats", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {'error': f"HTTP {response.status_code}"}
        except Exception as e:
            return {'error': str(e)}
    
    def get_worker_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas do worker"""
        try:
            response = requests.get(f"{self.app_url}/api/v1/worker/stats", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {'error': f"HTTP {response.status_code}"}
        except Exception as e:
            return {'error': str(e)}
    
    def get_s3_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas do S3"""
        try:
            bucket_name = os.getenv('S3_BUCKET', 'threat-modeling-images')
            
            # Listar objetos no bucket
            response = self.s3.list_objects_v2(Bucket=bucket_name)
            
            total_objects = response.get('KeyCount', 0)
            total_size = 0
            
            if 'Contents' in response:
                for obj in response['Contents']:
                    total_size += obj.get('Size', 0)
            
            # Organizar por tipo
            object_types = {}
            for obj in response.get('Contents', []):
                key = obj['Key']
                if '/' in key:
                    obj_type = key.split('/')[0]
                else:
                    obj_type = 'root'
                
                if obj_type not in object_types:
                    object_types[obj_type] = {'count': 0, 'size': 0}
                
                object_types[obj_type]['count'] += 1
                object_types[obj_type]['size'] += obj.get('Size', 0)
            
            return {
                'bucket_name': bucket_name,
                'total_objects': total_objects,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'object_types': object_types
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_sqs_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas das filas SQS"""
        try:
            queue_stats = {}
            
            # Listar filas
            queues = ['claude-analysis-queue', 'report-generation-queue', 'diagram-correction-queue']
            
            for queue_name in queues:
                try:
                    queue_url = self.sqs.get_queue_url(QueueName=queue_name)['QueueUrl']
                    attrs = self.sqs.get_queue_attributes(
                        QueueUrl=queue_url,
                        AttributeNames=[
                            'ApproximateNumberOfMessages',
                            'ApproximateNumberOfMessagesNotVisible',
                            'ApproximateNumberOfMessagesDelayed'
                        ]
                    )
                    
                    queue_stats[queue_name] = {
                        'messages': int(attrs['Attributes'].get('ApproximateNumberOfMessages', 0)),
                        'in_flight': int(attrs['Attributes'].get('ApproximateNumberOfMessagesNotVisible', 0)),
                        'delayed': int(attrs['Attributes'].get('ApproximateNumberOfMessagesDelayed', 0))
                    }
                except Exception as e:
                    queue_stats[queue_name] = {'error': str(e)}
            
            return queue_stats
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_cost_analysis(self) -> Dict[str, Any]:
        """Análise de custos"""
        try:
            cache_stats = self.get_cache_stats()
            
            if 'error' in cache_stats:
                return cache_stats
            
            # Calcular economia de custos
            hit_rate = 0
            if 'overall_hit_rate' in cache_stats:
                hit_rate = float(cache_stats['overall_hit_rate'].replace('%', ''))
            
            # Estimativas de custo
            cost_per_analysis = 0.081  # $0.081 por análise completa
            analyses_per_day = 1000
            
            # Cálculos
            cache_hit_rate = hit_rate / 100
            daily_analyses = analyses_per_day
            daily_claude_calls = daily_analyses * (1 - cache_hit_rate)
            
            cost_without_cache = daily_analyses * cost_per_analysis
            cost_with_cache = daily_claude_calls * cost_per_analysis
            daily_savings = cost_without_cache - cost_with_cache
            
            return {
                'hit_rate_percentage': hit_rate,
                'analyses_per_day': daily_analyses,
                'claude_calls_per_day': int(daily_claude_calls),
                'cost_per_analysis': f"${cost_per_analysis:.3f}",
                'daily_cost_without_cache': f"${cost_without_cache:.2f}",
                'daily_cost_with_cache': f"${cost_with_cache:.2f}",
                'daily_savings': f"${daily_savings:.2f}",
                'monthly_savings': f"${daily_savings * 30:.2f}",
                'savings_percentage': f"{(daily_savings / cost_without_cache * 100):.1f}%"
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def generate_report(self) -> Dict[str, Any]:
        """Gera relatório completo de monitoramento"""
        print("📊 Gerando relatório de monitoramento...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'health': self.check_health(),
            'cache_stats': self.get_cache_stats(),
            'worker_stats': self.get_worker_stats(),
            's3_stats': self.get_s3_stats(),
            'sqs_stats': self.get_sqs_stats(),
            'cost_analysis': self.get_cost_analysis()
        }
        
        return report
    
    def print_dashboard(self):
        """Imprime dashboard no terminal"""
        report = self.generate_report()
        
        print("\n" + "="*80)
        print("🛡️ FIAP THREAT MODELING AI - DASHBOARD LOCALSTACK")
        print("="*80)
        print(f"📅 {report['timestamp']}")
        print()
        
        # Status dos serviços
        print("🏥 STATUS DOS SERVIÇOS:")
        print("-" * 40)
        for service, status in report['health']['services'].items():
            status_icon = "✅" if status['status'] == 'healthy' else "❌"
            response_time = f"({status.get('response_time', 0):.3f}s)" if 'response_time' in status else ""
            print(f"  {status_icon} {service.upper()}: {status['status']} {response_time}")
        print()
        
        # Estatísticas do cache
        if 'cache_stats' in report and 'error' not in report['cache_stats']:
            cache = report['cache_stats']
            print("🧠 CACHE STATISTICS:")
            print("-" * 40)
            if 'redis' in cache:
                print(f"  📊 Hit Rate: {cache['redis'].get('hit_rate', 'N/A')}")
                print(f"  💾 Memory: {cache['redis'].get('used_memory', 'N/A')}")
                print(f"  🔗 Clients: {cache['redis'].get('connected_clients', 'N/A')}")
            print()
        
        # Análise de custos
        if 'cost_analysis' in report and 'error' not in report['cost_analysis']:
            cost = report['cost_analysis']
            print("💰 ANÁLISE DE CUSTOS:")
            print("-" * 40)
            print(f"  📈 Hit Rate: {cost.get('hit_rate_percentage', 0):.1f}%")
            print(f"  🔄 Análises/dia: {cost.get('analyses_per_day', 0)}")
            print(f"  🤖 Chamadas Claude/dia: {cost.get('claude_calls_per_day', 0)}")
            print(f"  💵 Custo/dia (com cache): {cost.get('daily_cost_with_cache', 'N/A')}")
            print(f"  💸 Economia/dia: {cost.get('daily_savings', 'N/A')}")
            print(f"  📅 Economia/mês: {cost.get('monthly_savings', 'N/A')}")
            print(f"  📊 % Economia: {cost.get('savings_percentage', 'N/A')}")
            print()
        
        # Estatísticas S3
        if 's3_stats' in report and 'error' not in report['s3_stats']:
            s3 = report['s3_stats']
            print("📦 S3 STORAGE:")
            print("-" * 40)
            print(f"  🗂️  Total Objects: {s3.get('total_objects', 0)}")
            print(f"  💾 Total Size: {s3.get('total_size_mb', 0)} MB")
            if 'object_types' in s3:
                for obj_type, stats in s3['object_types'].items():
                    print(f"    📁 {obj_type}: {stats['count']} files ({stats['size']/1024/1024:.1f} MB)")
            print()
        
        # Estatísticas SQS
        if 'sqs_stats' in report and 'error' not in report['sqs_stats']:
            sqs = report['sqs_stats']
            print("📬 SQS QUEUES:")
            print("-" * 40)
            for queue_name, stats in sqs.items():
                if 'error' not in stats:
                    print(f"  📋 {queue_name}:")
                    print(f"    📨 Messages: {stats.get('messages', 0)}")
                    print(f"    ⏳ In Flight: {stats.get('in_flight', 0)}")
                    print(f"    ⏰ Delayed: {stats.get('delayed', 0)}")
                else:
                    print(f"  ❌ {queue_name}: {stats['error']}")
            print()
        
        print("="*80)
    
    def monitor_continuous(self, interval: int = 30):
        """Monitoramento contínuo"""
        print(f"🔄 Iniciando monitoramento contínuo (intervalo: {interval}s)")
        print("Pressione Ctrl+C para parar")
        
        try:
            while True:
                os.system('clear' if os.name == 'posix' else 'cls')
                self.print_dashboard()
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n⏹️ Monitoramento interrompido")

def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Monitor LocalStack FIAP Threat Modeling AI')
    parser.add_argument('--continuous', '-c', action='store_true', 
                       help='Monitoramento contínuo')
    parser.add_argument('--interval', '-i', type=int, default=30,
                       help='Intervalo em segundos para monitoramento contínuo')
    parser.add_argument('--report', '-r', action='store_true',
                       help='Gerar relatório JSON')
    
    args = parser.parse_args()
    
    monitor = LocalStackMonitor()
    
    if args.report:
        # Gerar relatório JSON
        report = monitor.generate_report()
        print(json.dumps(report, indent=2))
    elif args.continuous:
        # Monitoramento contínuo
        monitor.monitor_continuous(args.interval)
    else:
        # Dashboard único
        monitor.print_dashboard()

if __name__ == "__main__":
    main()
