#!/usr/bin/env python3
import sys
sys.path.append('.')
from src.diagram_corrector_improved import DiagramCorrectorImproved
import json

corrector = DiagramCorrectorImproved()
print("🔍 Testando análise visual...")

try:
    structure = corrector.analyze_diagram_structure('diagramas/imagens-1.jpg')
    print("📊 Estrutura extraída:")
    print(json.dumps(structure, indent=2, ensure_ascii=False))
except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
