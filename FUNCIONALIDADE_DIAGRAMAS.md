# 📊 Funcionalidade de Múltiplos Diagramas

## 🎯 Visão Geral

O sistema agora suporta **múltiplos diagramas** em uma única sessão de análise, permitindo:

- ✅ **Upload de vários diagramas** de arquitetura
- ✅ **Análise individual** de cada diagrama
- ✅ **Geração automática** de diagramas corrigidos
- ✅ **Comparação visual** no relatório final
- ✅ **Gerenciamento por sessão** de usuário

## 🚀 Como Funciona

### 1. **Upload de Diagramas**
```bash
# Upload de múltiplos arquivos
curl -X POST -F "file=@diagrama1.png" http://localhost:5000/upload
curl -X POST -F "file=@diagrama2.jpg" http://localhost:5000/upload
curl -X POST -F "file=@diagrama3.png" http://localhost:5000/upload
```

### 2. **Análise com Sessão**
```bash
# Análise com ID de sessão para agrupar diagramas
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "uploads/diagrama1.png",
    "session_id": "minha_sessao_123"
  }'
```

### 3. **Geração de Relatório**
O relatório incluirá automaticamente **todos os diagramas** da sessão:
- 🔍 **Diagrama Original** (lado esquerdo)
- ✅ **Diagrama Corrigido** (lado direito)
- 📝 **Análise individual** de cada diagrama

## 📋 Estrutura dos Dados

### Diagrama Individual
```json
{
  "original_path": "uploads/diagrama1.png",
  "corrected_path": "corrected_diagrams/corrected_diagram_20250915_143123.html",
  "analysis": "Arquitetura analisada em 15/09/2025 14:30"
}
```

### Sessão de Diagramas
```json
{
  "session_id": "minha_sessao_123",
  "diagrams": [
    {
      "original_path": "uploads/diagrama1.png",
      "corrected_path": "corrected_diagrams/corrected_diagram_1.html",
      "analysis": "Sistema de e-commerce com vulnerabilidades identificadas"
    },
    {
      "original_path": "uploads/diagrama2.jpg",
      "corrected_path": "corrected_diagrams/corrected_diagram_2.html",
      "analysis": "API Gateway com melhorias de segurança implementadas"
    }
  ]
}
```

## 🛠️ APIs Disponíveis

### 1. **Obter Diagramas da Sessão**
```bash
GET /diagrams/{session_id}
```

**Resposta:**
```json
{
  "success": true,
  "diagrams": [...],
  "count": 3
}
```

### 2. **Limpar Diagramas da Sessão**
```bash
DELETE /diagrams/{session_id}
```

**Resposta:**
```json
{
  "success": true,
  "message": "Diagramas da sessão removidos"
}
```

### 3. **Análise com Sessão**
```bash
POST /analyze
{
  "image_path": "uploads/diagrama.png",
  "session_id": "minha_sessao"
}
```

## 📊 Relatório com Diagramas

O relatório HTML inclui uma seção dedicada aos diagramas:

### Seção "📊 Diagramas de Arquitetura"
- **Comparação lado a lado** (Original vs Corrigido)
- **Suporte a múltiplos formatos** (PNG, JPG, HTML)
- **Análise individual** de cada diagrama
- **Layout responsivo** para diferentes tamanhos de tela

### Estilos CSS Incluídos
```css
.diagram-comparison {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}

.diagram-image {
    max-width: 100%;
    height: auto;
    border: 1px solid #ccc;
    border-radius: 5px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.diagram-html {
    width: 100%;
    height: 400px;
    border: 1px solid #ccc;
    border-radius: 5px;
}
```

## 🧪 Teste da Funcionalidade

Execute o script de teste:

```bash
python3 test_multiple_diagrams.py
```

**O que o teste faz:**
1. ✅ Verifica se a aplicação está rodando
2. 📊 Encontra diagramas de exemplo na pasta `diagramas/`
3. 🔄 Processa cada diagrama (upload + análise)
4. 🎨 Gera diagramas corrigidos automaticamente
5. 📋 Lista todos os diagramas da sessão
6. 📄 Gera relatório incluindo todos os diagramas
7. 🧹 Limpa os diagramas da sessão

## 💡 Casos de Uso

### 1. **Análise de Arquitetura Completa**
- Upload de diagramas de diferentes camadas (apresentação, negócio, dados)
- Análise unificada de toda a arquitetura
- Relatório consolidado com todas as melhorias

### 2. **Comparação de Versões**
- Upload de diagramas "antes" e "depois" de mudanças
- Análise de impacto das alterações
- Relatório comparativo de segurança

### 3. **Análise de Microserviços**
- Upload de diagramas individuais de cada serviço
- Análise de comunicação entre serviços
- Relatório unificado com melhorias de segurança

## 🔧 Configuração

### Variáveis de Ambiente
```bash
# Pasta para uploads
UPLOAD_FOLDER=uploads

# Pasta para diagramas corrigidos
CORRECTED_DIAGRAMS_FOLDER=corrected_diagrams

# Pasta para relatórios
REPORTS_FOLDER=reports
```

### Estrutura de Pastas
```
projeto/
├── uploads/                    # Diagramas originais
├── corrected_diagrams/         # Diagramas corrigidos
├── reports/                    # Relatórios gerados
└── diagramas/                  # Diagramas de exemplo
```

## 🎨 Formatos Suportados

### Diagramas Originais
- ✅ **PNG** - Imagens raster
- ✅ **JPG/JPEG** - Imagens raster
- ✅ **GIF** - Imagens animadas
- ✅ **BMP** - Imagens bitmap

### Diagramas Corrigidos
- ✅ **HTML** - Diagramas interativos
- ✅ **PNG** - Imagens estáticas (futuro)

## 🚀 Próximas Melhorias

- [ ] **Drag & Drop** na interface web
- [ ] **Preview** dos diagramas antes da análise
- [ ] **Zoom** nos diagramas do relatório
- [ ] **Exportação** em PDF com diagramas
- [ ] **Anotações** nos diagramas corrigidos
- [ ] **Histórico** de diagramas analisados

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs da aplicação
2. Execute o script de teste
3. Consulte a documentação da API
4. Verifique se todos os serviços estão rodando

---

**🎉 Funcionalidade implementada com sucesso!**

Agora você pode analisar múltiplos diagramas de arquitetura em uma única sessão e gerar relatórios completos com comparações visuais entre os diagramas originais e corrigidos.
