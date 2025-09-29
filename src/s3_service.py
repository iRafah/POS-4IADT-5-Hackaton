"""
Serviço S3 para gerenciar upload e download de imagens
"""
import boto3
import os
from datetime import datetime, timedelta
from config import Config
from dotenv import load_dotenv

load_dotenv()

class S3Service:
    def __init__(self):
        """Inicializa o cliente S3 para LocalStack"""
        self.s3_client = boto3.client(
            's3',
            endpoint_url=Config.LOCALSTACK_ENDPOINT,
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
            region_name=Config.AWS_DEFAULT_REGION
        )
        self.bucket_name = Config.S3_BUCKET_NAME
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Garante que o bucket S3 existe"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            print(f"✅ Bucket {self.bucket_name} já existe")
        except:
            try:
                self.s3_client.create_bucket(Bucket=self.bucket_name)
                print(f"✅ Bucket {self.bucket_name} criado com sucesso")
            except Exception as e:
                print(f"❌ Erro ao criar bucket: {e}")
    
    def upload_file(self, local_file_path, s3_key=None):
        """
        Faz upload de um arquivo para o S3
        
        Args:
            local_file_path: Caminho do arquivo local
            s3_key: Chave S3 (opcional, será gerada automaticamente se não fornecida)
        
        Returns:
            dict: Informações do upload (url, key, bucket)
        """
        try:
            if not s3_key:
                # Gerar chave baseada no timestamp e nome do arquivo
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = os.path.basename(local_file_path)
                s3_key = f"images/{timestamp}_{filename}"
            
            # Fazer upload
            self.s3_client.upload_file(
                local_file_path, 
                self.bucket_name, 
                s3_key,
                ExtraArgs={'ContentType': self._get_content_type(local_file_path)}
            )
            
            # Gerar URL pública
            url = f"{Config.LOCALSTACK_ENDPOINT}/{self.bucket_name}/{s3_key}"
            
            print(f"✅ Arquivo enviado para S3: {s3_key}")
            
            return {
                'success': True,
                'url': url,
                'key': s3_key,
                'bucket': self.bucket_name
            }
            
        except Exception as e:
            print(f"❌ Erro ao fazer upload para S3: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_presigned_url(self, s3_key, expiration=3600):
        """
        Gera URL pré-assinada para acesso ao arquivo
        
        Args:
            s3_key: Chave S3 do arquivo
            expiration: Tempo de expiração em segundos (padrão: 1 hora)
        
        Returns:
            str: URL pré-assinada
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expiration
            )
            return url
        except Exception as e:
            print(f"❌ Erro ao gerar URL pré-assinada: {e}")
            return None
    
    def get_public_url(self, s3_key):
        """
        Gera URL pública para o arquivo (para LocalStack)
        
        Args:
            s3_key: Chave S3 do arquivo
        
        Returns:
            str: URL pública
        """
        return f"{Config.LOCALSTACK_ENDPOINT}/{self.bucket_name}/{s3_key}"
    
    def _get_content_type(self, file_path):
        """Determina o tipo de conteúdo do arquivo"""
        import mimetypes
        content_type, _ = mimetypes.guess_type(file_path)
        return content_type or 'application/octet-stream'
    
    def list_files(self, prefix="images/"):
        """
        Lista arquivos no bucket com prefixo específico
        
        Args:
            prefix: Prefixo para filtrar arquivos
        
        Returns:
            list: Lista de arquivos
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified'],
                        'url': self.get_public_url(obj['Key'])
                    })
            
            return files
        except Exception as e:
            print(f"❌ Erro ao listar arquivos: {e}")
            return []
    
    def delete_file(self, s3_key):
        """
        Deleta um arquivo do S3
        
        Args:
            s3_key: Chave S3 do arquivo
        
        Returns:
            bool: True se deletado com sucesso
        """
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            print(f"✅ Arquivo deletado do S3: {s3_key}")
            return True
        except Exception as e:
            print(f"❌ Erro ao deletar arquivo: {e}")
            return False
