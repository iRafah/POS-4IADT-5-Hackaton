#!/bin/bash
# Script de Setup LocalStack para FIAP Threat Modeling AI

set -e

echo "🛡️ FIAP Threat Modeling AI - Setup LocalStack"
echo "=============================================="

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para log colorido
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
}

# Verificar se Docker está rodando
check_docker() {
    log "Verificando Docker..."
    if ! docker info > /dev/null 2>&1; then
        error "Docker não está rodando. Inicie o Docker e tente novamente."
        exit 1
    fi
    log "✅ Docker está rodando"
}

# Verificar se Docker Compose está disponível
check_docker_compose() {
    log "Verificando Docker Compose..."
    if ! command -v docker > /dev/null 2>&1 || ! docker compose version > /dev/null 2>&1; then
        error "Docker Compose não encontrado. Instale e tente novamente."
        exit 1
    fi
    log "✅ Docker Compose disponível"
}

# Criar arquivo .env se não existir
create_env_file() {
    log "Criando arquivo .env..."
    if [ ! -f .env ]; then
        cat > .env << EOF
# Claude API
CLAUDE_API_KEY=your_claude_api_key_here

# Database
DB_PASSWORD=threat_modeling_2024

# LocalStack
AWS_ENDPOINT_URL=http://localhost:4566
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_DEFAULT_REGION=us-east-1
S3_BUCKET=threat-modeling-images

# Redis
REDIS_URL=redis://localhost:6379

# Database
DATABASE_URL=postgresql://admin:threat_modeling_2024@localhost:5432/threat_modeling
EOF
        log "✅ Arquivo .env criado"
        warn "⚠️  Configure sua CLAUDE_API_KEY no arquivo .env"
    else
        log "✅ Arquivo .env já existe"
    fi
}

# Criar diretórios necessários
create_directories() {
    log "Criando diretórios necessários..."
    mkdir -p uploads reports corrected_diagrams logs lambda_functions
    log "✅ Diretórios criados"
}

# Parar containers existentes
stop_existing_containers() {
    log "Parando containers existentes..."
    docker compose -f docker-compose.simple.yml down --remove-orphans || true
    log "✅ Containers parados"
}

# Iniciar LocalStack
start_localstack() {
    log "Iniciando LocalStack..."
    docker compose -f docker-compose.simple.yml up -d localstack redis postgres
    
    # Aguardar LocalStack estar pronto
    log "Aguardando LocalStack estar pronto..."
    for i in {1..30}; do
        if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
            log "✅ LocalStack está pronto"
            break
        fi
        if [ $i -eq 30 ]; then
            error "LocalStack não ficou pronto em 30 tentativas"
            exit 1
        fi
        sleep 2
    done
}

# Configurar recursos LocalStack
setup_localstack_resources() {
    log "Configurando recursos LocalStack..."
    
    # Aguardar um pouco mais para garantir que LocalStack está totalmente pronto
    sleep 10
    
    # Executar script de configuração
    python3 src/localstack_config.py
    
    if [ $? -eq 0 ]; then
        log "✅ Recursos LocalStack configurados"
    else
        error "Falha na configuração dos recursos LocalStack"
        exit 1
    fi
}

# Iniciar aplicação
start_application() {
    log "Iniciando aplicação..."
    docker compose -f docker-compose.simple.yml up -d
    
    # Aguardar aplicação estar pronta
    log "Aguardando aplicação estar pronta..."
    for i in {1..30}; do
        if curl -s http://localhost:5000/health > /dev/null 2>&1; then
            log "✅ Aplicação está pronta"
            break
        fi
        if [ $i -eq 30 ]; then
            error "Aplicação não ficou pronta em 30 tentativas"
            exit 1
        fi
        sleep 2
    done
}

# Verificar status dos serviços
check_services() {
    log "Verificando status dos serviços..."
    
    # LocalStack
    if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
        log "✅ LocalStack: OK"
    else
        error "❌ LocalStack: ERRO"
    fi
    
    # Aplicação
    if curl -s http://localhost:5000/health > /dev/null 2>&1; then
        log "✅ Aplicação: OK"
    else
        error "❌ Aplicação: ERRO"
    fi
    
    # Redis
    if docker exec threat-modeling-redis redis-cli ping > /dev/null 2>&1; then
        log "✅ Redis: OK"
    else
        error "❌ Redis: ERRO"
    fi
    
    # PostgreSQL
    if docker exec threat-modeling-postgres pg_isready -U admin > /dev/null 2>&1; then
        log "✅ PostgreSQL: OK"
    else
        error "❌ PostgreSQL: ERRO"
    fi
}

# Mostrar informações de acesso
show_access_info() {
    echo ""
    echo "🎉 SETUP CONCLUÍDO COM SUCESSO!"
    echo "================================"
    echo ""
    echo "🌐 Aplicação: http://localhost:5000"
    echo "📊 LocalStack: http://localhost:4566"
    echo "🔍 Health Check: http://localhost:5000/health"
    echo "📈 Cache Stats: http://localhost:5000/api/v1/cache/stats"
    echo "👷 Worker Stats: http://localhost:5000/api/v1/worker/stats"
    echo ""
    echo "📋 Comandos úteis:"
    echo "  - Ver logs: docker compose -f docker-compose.simple.yml logs -f"
    echo "  - Parar: docker compose -f docker-compose.simple.yml down"
    echo "  - Reiniciar: docker compose -f docker-compose.simple.yml restart"
    echo "  - Limpar: docker compose -f docker-compose.simple.yml down -v"
    echo ""
    echo "⚠️  Lembre-se de configurar sua CLAUDE_API_KEY no arquivo .env"
    echo ""
}

# Função principal
main() {
    log "Iniciando setup do LocalStack..."
    
    check_docker
    check_docker_compose
    create_env_file
    create_directories
    stop_existing_containers
    start_localstack
    setup_localstack_resources
    start_application
    check_services
    show_access_info
    
    log "Setup concluído com sucesso! 🎉"
}

# Executar função principal
main "$@"
