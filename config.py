import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')  # Adicionando para compatibilidade
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Diretórios
    UPLOAD_FOLDER = 'uploads'
    DATASET_FOLDER = 'dataset'
    MODELS_FOLDER = 'models'
    REPORTS_FOLDER = 'reports'
    
    # Configurações do modelo
    MAX_IMAGE_SIZE = 1024
    SUPPORTED_FORMATS = ['png', 'jpg', 'jpeg', 'gif', 'bmp']
    
    # Configurações da API Claude
    CLAUDE_MODEL = 'claude-3-5-sonnet-20240620'  # Modelo mais recente
    MAX_TOKENS = 4000
    
    # Configurações do LocalStack/S3
    LOCALSTACK_ENDPOINT = 'http://localhost:4566'
    AWS_ACCESS_KEY_ID = 'test'
    AWS_SECRET_ACCESS_KEY = 'test'
    AWS_DEFAULT_REGION = 'us-east-1'
    S3_BUCKET_NAME = 'threat-modeling-images'
