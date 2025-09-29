#!/usr/bin/env python3
import sys
sys.path.append('.')
from src.diagram_corrector_improved import DiagramCorrectorImproved
import json

# Teste completo
corrector = DiagramCorrectorImproved()
print("✅ DiagramCorrectorImproved inicializado")

# Dados de teste
image_path = 'diagramas/imagens-1.jpg'
analysis_data = {
    'components': [
        {'name': 'Frontend', 'type': 'web'},
        {'name': 'API', 'type': 'api'},
        {'name': 'Database', 'type': 'database'}
    ]
}
threats_data = {'threats': []}
vulnerabilities_data = {'vulnerabilities': []}

print("🔍 Testando geração completa...")
try:
    result = corrector.generate_corrected_diagram(
        image_path, 
        analysis_data, 
        threats_data, 
        vulnerabilities_data
    )
    print(f"✅ Diagrama gerado: {result}")
    
    # Verificar se o arquivo foi criado
    import os
    if os.path.exists(result):
        print(f"✅ Arquivo existe: {os.path.getsize(result)} bytes")
    else:
        print("❌ Arquivo não foi criado")
        
except Exception as e:
    print(f"❌ Erro na geração: {e}")
    import traceback
    traceback.print_exc()
