#!/bin/bash

# FIAP Threat Modeling AI - Script de Instalação
# Instala e configura o sistema de análise de ameaças

echo "🛡️ FIAP Threat Modeling AI - Instalação"
echo "========================================"

# Verifica se Python 3.8+ está instalado
echo "🔍 Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION encontrado"

# Verifica se pip está instalado
echo "🔍 Verificando pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Instalando..."
    sudo apt-get update
    sudo apt-get install -y python3-pip
fi

echo "✅ pip3 encontrado"

# Cria ambiente virtual (opcional)
echo "🔍 Configurando ambiente virtual..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Ambiente virtual criado"
else
    echo "✅ Ambiente virtual já existe"
fi

# Ativa ambiente virtual
source venv/bin/activate
echo "✅ Ambiente virtual ativado"

# Instala dependências
echo "📦 Instalando dependências..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependências instaladas com sucesso"
else
    echo "❌ Erro na instalação das dependências"
    exit 1
fi

# Cria diretórios necessários
echo "📁 Criando diretórios..."
mkdir -p uploads
mkdir -p dataset/images
mkdir -p dataset/annotations
mkdir -p dataset/raw
mkdir -p models
mkdir -p reports

echo "✅ Diretórios criados"

# Cria arquivo .env de exemplo
echo "⚙️ Configurando variáveis de ambiente..."
if [ ! -f ".env" ]; then
    cat > .env << EOF
# Configurações do FIAP Threat Modeling AI
ANTHROPIC_API_KEY=your_claude_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True

# Diretórios
UPLOAD_FOLDER=uploads
DATASET_FOLDER=dataset
MODELS_FOLDER=models
REPORTS_FOLDER=reports

# Configurações do modelo
MAX_IMAGE_SIZE=1024
SUPPORTED_FORMATS=png,jpg,jpeg,gif,bmp

# Configurações da API Claude
CLAUDE_MODEL=claude-3-sonnet-20240229
MAX_TOKENS=4000
EOF
    echo "✅ Arquivo .env criado"
    echo "⚠️  IMPORTANTE: Configure sua API key do Claude no arquivo .env"
else
    echo "✅ Arquivo .env já existe"
fi

# Testa a instalação
echo "🧪 Testando instalação..."
python3 -c "
import sys
sys.path.append('src')
try:
    from src.image_analyzer import ImageAnalyzer
    from src.stride_analyzer import STRIDEAnalyzer
    from src.vulnerability_analyzer import VulnerabilityAnalyzer
    from src.report_generator import ReportGenerator
    from src.dataset_manager import DatasetManager
    from src.model_trainer import ModelTrainer
    print('✅ Todos os módulos importados com sucesso')
except ImportError as e:
    print(f'❌ Erro na importação: {e}')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Instalação concluída com sucesso!"
    echo ""
    echo "📋 Próximos passos:"
    echo "1. Configure sua API key do Claude no arquivo .env"
    echo "2. Execute: python main.py --mode web"
    echo "3. Acesse: http://localhost:5000"
    echo ""
    echo "🔧 Comandos úteis:"
    echo "• Análise de imagem: python main.py --mode analyze --image caminho/para/imagem.png"
    echo "• Treinamento: python main.py --mode train --create-sample"
    echo "• Dataset: python main.py --mode dataset --create-sample"
    echo "• Demonstração: python example_usage.py"
    echo ""
    echo "📚 Documentação: README.md"
    echo "🆘 Suporte: Abra uma issue no GitHub"
else
    echo "❌ Erro na instalação. Verifique as dependências."
    exit 1
fi
