#!/usr/bin/env python3
"""
Configuração LocalStack para FIAP Threat Modeling AI
Configura todos os serviços AWS necessários
"""

import boto3
import json
import time
import os
from typing import Dict, Any
import sys
sys.path.append(".")
from config import Config

class LocalStackConfig:
    """Configurador de recursos LocalStack"""
    
    def __init__(self):
        self.endpoint_url = os.getenv('AWS_ENDPOINT_URL', 'http://localhost:4566')
        self.region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
        self.access_key = os.getenv('AWS_ACCESS_KEY_ID', 'test')
        self.secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', 'test')
        
        # Clientes AWS
        self.s3 = boto3.client('s3', endpoint_url=self.endpoint_url, 
                              aws_access_key_id=self.access_key, 
                              aws_secret_access_key=self.secret_key,
                              region_name=self.region)
        
        self.dynamodb = boto3.resource('dynamodb', endpoint_url=self.endpoint_url,
                                      aws_access_key_id=self.access_key,
                                      aws_secret_access_key=self.secret_key,
                                      region_name=self.region)
        
        self.sqs = boto3.client('sqs', endpoint_url=self.endpoint_url,
                               aws_access_key_id=self.access_key,
                               aws_secret_access_key=self.secret_key,
                               region_name=self.region)
        
        self.lambda_client = boto3.client('lambda', endpoint_url=self.endpoint_url,
                                         aws_access_key_id=self.access_key,
                                         aws_secret_access_key=self.secret_key,
                                         region_name=self.region)
        
        self.iam = boto3.client('iam', endpoint_url=self.endpoint_url,
                               aws_access_key_id=self.access_key,
                               aws_secret_access_key=self.secret_key,
                               region_name=self.region)
        
        self.cloudwatch = boto3.client('cloudwatch', endpoint_url=self.endpoint_url,
                                      aws_access_key_id=self.access_key,
                                      aws_secret_access_key=self.secret_key,
                                      region_name=self.region)
    
    def setup_all_resources(self) -> Dict[str, Any]:
        """Configura todos os recursos LocalStack"""
        print("🚀 Configurando recursos LocalStack...")
        
        results = {}
        
        try:
            # 1. S3 Buckets
            results['s3'] = self.setup_s3_buckets()
            
            # 2. DynamoDB Tables
            results['dynamodb'] = self.setup_dynamodb_tables()
            
            # 3. SQS Queues
            results['sqs'] = self.setup_sqs_queues()
            
            # 4. IAM Roles
            results['iam'] = self.setup_iam_roles()
            
            # 5. Lambda Functions
            results['lambda'] = self.setup_lambda_functions()
            
            # 6. CloudWatch Log Groups
            results['cloudwatch'] = self.setup_cloudwatch_logs()
            
            print("✅ Todos os recursos LocalStack configurados com sucesso!")
            return results
            
        except Exception as e:
            print(f"❌ Erro na configuração LocalStack: {str(e)}")
            return results
    
    def setup_s3_buckets(self) -> Dict[str, Any]:
        """Configura buckets S3"""
        print("📦 Configurando buckets S3...")
        
        buckets = {
            'threat-modeling-images': {
                'description': 'Imagens de diagramas de arquitetura',
                'folders': ['uploads/', 'corrected_diagrams/', 'reports/', 'cache/']
            },
            'threat-modeling-logs': {
                'description': 'Logs e métricas do sistema',
                'folders': ['analysis_logs/', 'error_logs/', 'cost_logs/']
            }
        }
        
        results = {}
        
        for bucket_name, config in buckets.items():
            try:
                # Criar bucket
                self.s3.create_bucket(Bucket=bucket_name)
                print(f"✅ Bucket {bucket_name} criado")
                
                # Configurar CORS
                cors_configuration = {
                    'CORSRules': [
                        {
                            'AllowedHeaders': ['*'],
                            'AllowedMethods': ['GET', 'PUT', 'POST', 'DELETE'],
                            'AllowedOrigins': ['*'],
                            'ExposeHeaders': ['ETag'],
                            'MaxAgeSeconds': 3000
                        }
                    ]
                }
                
                self.s3.put_bucket_cors(
                    Bucket=bucket_name,
                    CORSConfiguration=cors_configuration
                )
                
                results[bucket_name] = {
                    'status': 'created',
                    'cors': 'configured',
                    'folders': config['folders']
                }
                
            except Exception as e:
                print(f"⚠️ Erro ao criar bucket {bucket_name}: {str(e)}")
                results[bucket_name] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def setup_dynamodb_tables(self) -> Dict[str, Any]:
        """Configura tabelas DynamoDB"""
        print("🗄️ Configurando tabelas DynamoDB...")
        
        tables = {
            'claude-cache': {
                'partition_key': 'image_hash',
                'sort_key': None,
                'attributes': [
                    {'AttributeName': 'image_hash', 'AttributeType': 'S'},
                    {'AttributeName': 'analysis_result', 'AttributeType': 'S'},
                    {'AttributeName': 'ttl', 'AttributeType': 'N'},
                    {'AttributeName': 'created_at', 'AttributeType': 'S'}
                ],
                'ttl_attribute': 'ttl'
            },
            'user-sessions': {
                'partition_key': 'user_id',
                'sort_key': None,
                'attributes': [
                    {'AttributeName': 'user_id', 'AttributeType': 'S'},
                    {'AttributeName': 'session_data', 'AttributeType': 'S'},
                    {'AttributeName': 'expires_at', 'AttributeType': 'N'}
                ],
                'ttl_attribute': 'expires_at'
            },
            'analysis-queue': {
                'partition_key': 'job_id',
                'sort_key': 'created_at',
                'attributes': [
                    {'AttributeName': 'job_id', 'AttributeType': 'S'},
                    {'AttributeName': 'created_at', 'AttributeType': 'S'},
                    {'AttributeName': 'status', 'AttributeType': 'S'},
                    {'AttributeName': 'user_id', 'AttributeType': 'S'}
                ],
                'ttl_attribute': None
            }
        }
        
        results = {}
        
        for table_name, config in tables.items():
            try:
                # Definir schema da tabela
                table_schema = {
                    'TableName': table_name,
                    'KeySchema': [
                        {'AttributeName': config['partition_key'], 'KeyType': 'HASH'}
                    ],
                    'AttributeDefinitions': config['attributes'],
                    'BillingMode': 'PAY_PER_REQUEST'
                }
                
                # Adicionar sort key se existir
                if config['sort_key']:
                    table_schema['KeySchema'].append(
                        {'AttributeName': config['sort_key'], 'KeyType': 'RANGE'}
                    )
                
                # Criar tabela
                self.dynamodb.create_table(**table_schema)
                print(f"✅ Tabela {table_name} criada")
                
                # Configurar TTL se especificado
                if config['ttl_attribute']:
                    time.sleep(2)  # Aguardar tabela ser criada
                    table = self.dynamodb.Table(table_name)
                    table.update_time_to_live(
                        TimeToLiveSpecification={
                            'AttributeName': config['ttl_attribute'],
                            'Enabled': True
                        }
                    )
                    print(f"✅ TTL configurado para {table_name}")
                
                results[table_name] = {
                    'status': 'created',
                    'ttl': config['ttl_attribute'] is not None
                }
                
            except Exception as e:
                print(f"⚠️ Erro ao criar tabela {table_name}: {str(e)}")
                results[table_name] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def setup_sqs_queues(self) -> Dict[str, Any]:
        """Configura filas SQS"""
        print("📬 Configurando filas SQS...")
        
        queues = {
            'claude-analysis-queue': {
                'description': 'Fila para análise de imagens com Claude',
                'visibility_timeout': 300,
                'message_retention_period': 1209600,
                'receive_message_wait_time_seconds': 20
            },
            'report-generation-queue': {
                'description': 'Fila para geração de relatórios',
                'visibility_timeout': 180,
                'message_retention_period': 1209600,
                'receive_message_wait_time_seconds': 20
            },
            'diagram-correction-queue': {
                'description': 'Fila para correção de diagramas',
                'visibility_timeout': 300,
                'message_retention_period': 1209600,
                'receive_message_wait_time_seconds': 20
            }
        }
        
        results = {}
        
        for queue_name, config in queues.items():
            try:
                # Criar fila
                response = self.sqs.create_queue(
                    QueueName=queue_name,
                    Attributes={
                        'VisibilityTimeoutSeconds': str(config['visibility_timeout']),
                        'MessageRetentionPeriod': str(config['message_retention_period']),
                        'ReceiveMessageWaitTimeSeconds': str(config['receive_message_wait_time_seconds'])
                    }
                )
                
                queue_url = response['QueueUrl']
                print(f"✅ Fila {queue_name} criada: {queue_url}")
                
                results[queue_name] = {
                    'status': 'created',
                    'url': queue_url,
                    'config': config
                }
                
            except Exception as e:
                print(f"⚠️ Erro ao criar fila {queue_name}: {str(e)}")
                results[queue_name] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def setup_iam_roles(self) -> Dict[str, Any]:
        """Configura roles IAM"""
        print("🔐 Configurando roles IAM...")
        
        roles = {
            'lambda-execution-role': {
                'description': 'Role para execução de funções Lambda',
                'policies': [
                    {
                        'name': 'S3Access',
                        'document': {
                            'Version': '2012-10-17',
                            'Statement': [
                                {
                                    'Effect': 'Allow',
                                    'Action': [
                                        's3:GetObject',
                                        's3:PutObject',
                                        's3:DeleteObject'
                                    ],
                                    'Resource': 'arn:aws:s3:::threat-modeling-*/*'
                                }
                            ]
                        }
                    },
                    {
                        'name': 'DynamoDBAccess',
                        'document': {
                            'Version': '2012-10-17',
                            'Statement': [
                                {
                                    'Effect': 'Allow',
                                    'Action': [
                                        'dynamodb:GetItem',
                                        'dynamodb:PutItem',
                                        'dynamodb:UpdateItem',
                                        'dynamodb:DeleteItem',
                                        'dynamodb:Query',
                                        'dynamodb:Scan'
                                    ],
                                    'Resource': 'arn:aws:dynamodb:*:*:table/*'
                                }
                            ]
                        }
                    },
                    {
                        'name': 'CloudWatchLogs',
                        'document': {
                            'Version': '2012-10-17',
                            'Statement': [
                                {
                                    'Effect': 'Allow',
                                    'Action': [
                                        'logs:CreateLogGroup',
                                        'logs:CreateLogStream',
                                        'logs:PutLogEvents'
                                    ],
                                    'Resource': 'arn:aws:logs:*:*:*'
                                }
                            ]
                        }
                    }
                ]
            }
        }
        
        results = {}
        
        for role_name, config in roles.items():
            try:
                # Criar role
                assume_role_policy = {
                    'Version': '2012-10-17',
                    'Statement': [
                        {
                            'Effect': 'Allow',
                            'Principal': {'Service': 'lambda.amazonaws.com'},
                            'Action': 'sts:AssumeRole'
                        }
                    ]
                }
                
                self.iam.create_role(
                    RoleName=role_name,
                    AssumeRolePolicyDocument=json.dumps(assume_role_policy),
                    Description=config['description']
                )
                
                # Anexar políticas
                for policy in config['policies']:
                    self.iam.put_role_policy(
                        RoleName=role_name,
                        PolicyName=policy['name'],
                        PolicyDocument=json.dumps(policy['document'])
                    )
                
                print(f"✅ Role {role_name} criada com {len(config['policies'])} políticas")
                
                results[role_name] = {
                    'status': 'created',
                    'policies': len(config['policies'])
                }
                
            except Exception as e:
                print(f"⚠️ Erro ao criar role {role_name}: {str(e)}")
                results[role_name] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def setup_lambda_functions(self) -> Dict[str, Any]:
        """Configura funções Lambda"""
        print("⚡ Configurando funções Lambda...")
        
        # Aguardar role ser criada
        time.sleep(2)
        
        functions = {
            'image-analysis': {
                'description': 'Analisa imagens de diagramas de arquitetura',
                'handler': 'lambda_functions.image_analysis.handler',
                'timeout': 300,
                'memory': 1024,
                'runtime': 'python3.11'
            },
            'threat-analysis': {
                'description': 'Executa análise de ameaças STRIDE',
                'handler': 'lambda_functions.threat_analysis.handler',
                'timeout': 180,
                'memory': 512,
                'runtime': 'python3.11'
            },
            'diagram-correction': {
                'description': 'Gera diagramas corrigidos',
                'handler': 'lambda_functions.diagram_correction.handler',
                'timeout': 300,
                'memory': 1024,
                'runtime': 'python3.11'
            },
            'report-generation': {
                'description': 'Gera relatórios PDF/HTML',
                'handler': 'lambda_functions.report_generation.handler',
                'timeout': 120,
                'memory': 512,
                'runtime': 'python3.11'
            }
        }
        
        results = {}
        
        for function_name, config in functions.items():
            try:
                # Criar pacote ZIP da função
                zip_path = f"lambda_functions/{function_name}.zip"
                
                # Criar função Lambda
                with open(zip_path, 'rb') as zip_file:
                    self.lambda_client.create_function(
                        FunctionName=function_name,
                        Runtime=config['runtime'],
                        Role=f'arn:aws:iam::000000000000:role/lambda-execution-role',
                        Handler=config['handler'],
                        Code={'ZipFile': zip_file.read()},
                        Description=config['description'],
                        Timeout=config['timeout'],
                        MemorySize=config['memory'],
                        Environment={
                            'Variables': {
                                'CLAUDE_API_KEY': os.getenv('CLAUDE_API_KEY', ''),
                                'AWS_ENDPOINT_URL': self.endpoint_url,
                                'AWS_DEFAULT_REGION': self.region
                            }
                        }
                    )
                
                print(f"✅ Função Lambda {function_name} criada")
                
                results[function_name] = {
                    'status': 'created',
                    'config': config
                }
                
            except Exception as e:
                print(f"⚠️ Erro ao criar função {function_name}: {str(e)}")
                results[function_name] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def setup_cloudwatch_logs(self) -> Dict[str, Any]:
        """Configura log groups CloudWatch"""
        print("📊 Configurando CloudWatch Logs...")
        
        log_groups = [
            '/aws/lambda/image-analysis',
            '/aws/lambda/threat-analysis',
            '/aws/lambda/diagram-correction',
            '/aws/lambda/report-generation',
            '/threat-modeling/application',
            '/threat-modeling/cache',
            '/threat-modeling/costs'
        ]
        
        results = {}
        
        for log_group in log_groups:
            try:
                self.cloudwatch.create_log_group(
                    logGroupName=log_group,
                    retentionInDays=30
                )
                print(f"✅ Log group {log_group} criado")
                
                results[log_group] = {'status': 'created'}
                
            except Exception as e:
                print(f"⚠️ Erro ao criar log group {log_group}: {str(e)}")
                results[log_group] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def cleanup_all_resources(self):
        """Remove todos os recursos LocalStack"""
        print("🧹 Limpando recursos LocalStack...")
        
        try:
            # Limpar buckets S3
            for bucket in ['threat-modeling-images', 'threat-modeling-logs']:
                try:
                    # Listar e deletar objetos
                    objects = self.s3.list_objects_v2(Bucket=bucket)
                    if 'Contents' in objects:
                        for obj in objects['Contents']:
                            self.s3.delete_object(Bucket=bucket, Key=obj['Key'])
                    
                    # Deletar bucket
                    self.s3.delete_bucket(Bucket=bucket)
                    print(f"✅ Bucket {bucket} removido")
                except:
                    pass
            
            # Limpar tabelas DynamoDB
            for table in ['claude-cache', 'user-sessions', 'analysis-queue']:
                try:
                    self.dynamodb.Table(table).delete()
                    print(f"✅ Tabela {table} removida")
                except:
                    pass
            
            # Limpar filas SQS
            for queue in ['claude-analysis-queue', 'report-generation-queue', 'diagram-correction-queue']:
                try:
                    queue_url = self.sqs.get_queue_url(QueueName=queue)['QueueUrl']
                    self.sqs.delete_queue(QueueUrl=queue_url)
                    print(f"✅ Fila {queue} removida")
                except:
                    pass
            
            print("✅ Limpeza concluída!")
            
        except Exception as e:
            print(f"⚠️ Erro na limpeza: {str(e)}")

def main():
    """Função principal para configurar LocalStack"""
    config = LocalStackConfig()
    
    print("🛡️ FIAP Threat Modeling AI - Configuração LocalStack")
    print("=" * 60)
    
    # Aguardar LocalStack estar pronto
    print("⏳ Aguardando LocalStack estar pronto...")
    time.sleep(10)
    
    # Configurar todos os recursos
    results = config.setup_all_resources()
    
    # Mostrar resumo
    print("\n📊 RESUMO DA CONFIGURAÇÃO:")
    print("=" * 40)
    
    for service, result in results.items():
        print(f"\n{service.upper()}:")
        for resource, status in result.items():
            if isinstance(status, dict):
                print(f"  ✅ {resource}: {status.get('status', 'OK')}")
            else:
                print(f"  ✅ {resource}: {status}")
    
    print("\n🎉 Configuração LocalStack concluída!")
    print("🌐 Acesse: http://localhost:5000")
    print("📊 LocalStack: http://localhost:4566")

if __name__ == "__main__":
    main()
