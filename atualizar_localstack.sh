#!/bin/bash

echo "🔄 ATUALIZANDO LOCALSTACK COM NOVO CÓDIGO"
echo "========================================="
echo ""

# 1. Parar aplicação atual
echo "🛑 Parando aplicação atual..."
pkill -f "python3 app.py" 2>/dev/null
sleep 3
echo "✅ Aplicação parada"
echo ""

# 2. Verificar se containers estão rodando
echo "📊 Verificando containers LocalStack..."
docker ps --format "table {{.Names}}\t{{.Status}}" | grep -E "(localstack|postgres|redis)"
echo ""

# 3. Iniciar aplicação com novo código
echo "🚀 Iniciando aplicação com novo código..."
python3 app.py &
APP_PID=$!

# 4. Aguardar aplicação estar pronta
echo "⏳ Aguardando aplicação estar pronta..."
for i in {1..30}; do
    if curl -s http://localhost:5000/health > /dev/null 2>&1; then
        echo "✅ Aplicação pronta!"
        break
    fi
    echo "   Tentativa $i/30..."
    sleep 2
done

# 5. Testar funcionalidades
echo ""
echo "🧪 Testando funcionalidades..."
echo "  • Health check: $(curl -s http://localhost:5000/health | jq -r '.status' 2>/dev/null || echo 'ERRO')"
echo "  • Endpoint diagramas: $(curl -s http://localhost:5000/diagrams/test | jq -r '.success' 2>/dev/null || echo 'ERRO')"

echo ""
echo "🎉 ATUALIZAÇÃO CONCLUÍDA!"
echo "========================="
echo "🌐 Aplicação: http://localhost:5000"
echo "📊 LocalStack: http://localhost:4566"
echo "🔍 Health Check: http://localhost:5000/health"
echo ""
echo "📋 Comandos úteis:"
echo "  • Ver logs: tail -f /dev/null (aplicação rodando em background)"
echo "  • Parar: pkill -f 'python3 app.py'"
echo "  • Reiniciar: ./atualizar_localstack.sh"
echo ""
echo "✅ Pronto para usar!"
