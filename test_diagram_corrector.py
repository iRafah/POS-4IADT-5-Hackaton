#!/usr/bin/env python3
import sys
sys.path.append('.')
from src.diagram_corrector_improved import DiagramCorrectorImproved

# Teste básico
corrector = DiagramCorrectorImproved()
print("✅ DiagramCorrectorImproved inicializado com sucesso")

# Teste com uma imagem existente
import os
if os.path.exists('diagramas/imagens-1.jpg'):
    print("🔍 Testando análise de estrutura...")
    try:
        structure = corrector.analyze_diagram_structure('diagramas/imagens-1.jpg')
        print(f"✅ Estrutura analisada: {len(structure.get('components', []))} componentes")
        print(f"📊 Dados extraídos: {list(structure.keys())}")
    except Exception as e:
        print(f"❌ Erro na análise: {e}")
else:
    print("❌ Imagem de teste não encontrada")
