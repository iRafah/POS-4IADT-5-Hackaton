# 🚀 COMO USAR - FIAP Threat Modeling AI

## ⚡ INSTALAÇÃO EM 3 MINUTOS

### **1. Instalar Python**
- **Windows/Mac:** https://python.org → Download → Instalar
- **Linux:** `sudo apt install python3`

### **2. Instalar sistema**
```bash
python -m pip install -r requirements.txt
```

### **3. Configurar API**
1. Acesse: https://console.anthropic.com/
2. Crie conta → API Keys → Create Key
3. Crie arquivo `.env` com: `ANTHROPIC_API_KEY=sua_chave_aqui`

### **4. Executar**
```bash
python app.py
```
**Acesse:** http://localhost:5000

---

## 💰 DOIS MODOS

### 🟢 **SIMPLES** (Recomendado)
- ✅ Fácil
- ❌ Caro ($81/dia)

### 🔵 **LOCALSTACK** (Economiza 95%)
- ✅ Barato ($4/dia)
- ❌ Complexo (precisa Docker)

**Para LocalStack:** `docker-compose -f docker-compose.localstack.yml up`

---

## 📱 USAR

1. **Upload** de imagem de diagrama
2. **Aguarde** análise
3. **Veja** resultados
4. **Baixe** relatório PDF

---

## 🆘 PROBLEMAS

- **"Python não encontrado"** → Reinstale Python
- **"pip não encontrado"** → `python -m pip install -r requirements.txt`
- **"Chave inválida"** → Verifique se começa com "sk-ant-"
- **"Porta 5000 em uso"** → `python app.py --port 5001`

---

## 🎯 PRONTO!

**Sistema que usa IA para analisar diagramas de software e encontrar problemas de segurança automaticamente.**

**Funciona:** Upload → Análise → Relatório
**Economia:** 95% com LocalStack
**Tempo:** 3 minutos para instalar

**🚀 Divirta-se!**
