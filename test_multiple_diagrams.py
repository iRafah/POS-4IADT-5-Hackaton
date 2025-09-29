#!/usr/bin/env python3
"""
Script de teste para demonstrar a funcionalidade de múltiplos diagramas
"""

import requests
import json
import os
import time
from datetime import datetime

# Configuração
BASE_URL = "http://localhost:5000"
SESSION_ID = f"test_session_{int(time.time())}"

def test_multiple_diagrams():
    """Testa o upload e análise de múltiplos diagramas"""
    
    print("🧪 TESTE DE MÚLTIPLOS DIAGRAMAS")
    print("=" * 50)
    
    # 1. Verificar se a aplicação está rodando
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Aplicação está rodando")
        else:
            print("❌ Aplicação não está respondendo")
            return
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        return
    
    # 2. Listar diagramas de exemplo
    diagramas_exemplo = []
    for root, dirs, files in os.walk("diagramas"):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                diagramas_exemplo.append(os.path.join(root, file))
    
    if not diagramas_exemplo:
        print("❌ Nenhum diagrama encontrado na pasta 'diagramas'")
        return
    
    print(f"📊 Encontrados {len(diagramas_exemplo)} diagramas de exemplo")
    
    # 3. Processar cada diagrama
    diagramas_processados = []
    
    for i, diagrama_path in enumerate(diagramas_exemplo[:3]):  # Limitar a 3 diagramas
        print(f"\n🔄 Processando diagrama {i+1}: {os.path.basename(diagrama_path)}")
        
        # Upload do arquivo
        try:
            with open(diagrama_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{BASE_URL}/upload", files=files)
                
            if response.status_code == 200:
                upload_data = response.json()
                print(f"✅ Upload realizado: {upload_data['filename']}")
                
                # Análise da arquitetura
                analysis_data = {
                    'image_path': upload_data['filepath'],
                    'session_id': SESSION_ID
                }
                
                response = requests.post(
                    f"{BASE_URL}/analyze",
                    json=analysis_data,
                    headers={'Content-Type': 'application/json'}
                )
                
                if response.status_code == 200:
                    analysis_result = response.json()
                    print("✅ Análise concluída")
                    
                    # Verificar se diagrama corrigido foi gerado
                    if 'corrected_diagram' in analysis_result:
                        corrected_info = analysis_result['corrected_diagram']
                        if 'corrected_diagram_path' in corrected_info:
                            print(f"✅ Diagrama corrigido: {corrected_info['corrected_diagram_path']}")
                        else:
                            print("⚠️ Erro na geração do diagrama corrigido")
                    
                    diagramas_processados.append({
                        'original': upload_data['filepath'],
                        'analysis': analysis_result.get('analysis', {}),
                        'corrected': analysis_result.get('corrected_diagram', {})
                    })
                    
                else:
                    print(f"❌ Erro na análise: {response.text}")
                    
            else:
                print(f"❌ Erro no upload: {response.text}")
                
        except Exception as e:
            print(f"❌ Erro ao processar {diagrama_path}: {e}")
    
    # 4. Verificar diagramas da sessão
    print(f"\n📋 Verificando diagramas da sessão {SESSION_ID}")
    try:
        response = requests.get(f"{BASE_URL}/diagrams/{SESSION_ID}")
        if response.status_code == 200:
            diagrams_data = response.json()
            print(f"✅ Sessão contém {diagrams_data['count']} diagramas")
            
            for i, diagram in enumerate(diagrams_data['diagrams']):
                print(f"  Diagrama {i+1}:")
                print(f"    Original: {os.path.basename(diagram['original_path'])}")
                if diagram['corrected_path']:
                    print(f"    Corrigido: {os.path.basename(diagram['corrected_path'])}")
                else:
                    print("    Corrigido: Não gerado")
        else:
            print(f"❌ Erro ao obter diagramas: {response.text}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # 5. Gerar relatório com todos os diagramas
    if diagramas_processados:
        print(f"\n📄 Gerando relatório com {len(diagramas_processados)} diagramas...")
        
        # Usar o último diagrama processado para análise e ameaças
        last_analysis = diagramas_processados[-1]['analysis']
        
        # Análise de ameaças
        threats_data = {'threats': [], 'summary': {'total_threats': 0, 'critical_risks': 0, 'high_risks': 0, 'medium_risks': 0, 'low_risks': 0}}
        
        try:
            response = requests.post(
                f"{BASE_URL}/threats",
                json={'architecture_data': last_analysis},
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                threats_data = response.json()['threats']
                print("✅ Análise de ameaças concluída")
            else:
                print("⚠️ Usando dados de ameaças padrão")
        except Exception as e:
            print(f"⚠️ Erro na análise de ameaças: {e}")
        
        # Gerar relatório
        report_data = {
            'analysis_data': last_analysis,
            'threats_data': threats_data,
            'vulnerabilities_data': {'vulnerabilities': []},
            'format': 'html'
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/report",
                json=report_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                report_result = response.json()
                print(f"✅ Relatório gerado: {report_result['report_path']}")
                print(f"🌐 Acesse: {BASE_URL}/download/{os.path.basename(report_result['report_path'])}")
            else:
                print(f"❌ Erro na geração do relatório: {response.text}")
        except Exception as e:
            print(f"❌ Erro: {e}")
    
    # 6. Limpar diagramas da sessão
    print(f"\n🧹 Limpando diagramas da sessão {SESSION_ID}")
    try:
        response = requests.delete(f"{BASE_URL}/diagrams/{SESSION_ID}")
        if response.status_code == 200:
            print("✅ Diagramas removidos")
        else:
            print(f"⚠️ Erro ao limpar: {response.text}")
    except Exception as e:
        print(f"⚠️ Erro: {e}")
    
    print("\n🎉 Teste concluído!")

if __name__ == "__main__":
    test_multiple_diagrams()
