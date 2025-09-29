#!/usr/bin/env python3
"""
Exemplo de uso do FIAP Threat Modeling AI
Demonstra como usar as principais funcionalidades do sistema
"""

import os
import sys
import json
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.image_analyzer import ImageAnalyzer
from src.stride_analyzer import STRIDEAnalyzer
from src.vulnerability_analyzer import VulnerabilityAnalyzer
from src.report_generator import ReportGenerator
from src.dataset_manager import DatasetManager
from config import Config

def create_sample_architecture_data():
    """Cria dados de exemplo de uma arquitetura"""
    return {
        "components": [
            {
                "type": "user",
                "name": "Usuário Final",
                "description": "Usuário que acessa o sistema via navegador",
                "position": {"x": 50, "y": 100},
                "connections": ["web_server"]
            },
            {
                "type": "web_server",
                "name": "Servidor Web",
                "description": "Servidor web principal que serve as páginas HTML",
                "position": {"x": 200, "y": 100},
                "connections": ["api_server", "database"]
            },
            {
                "type": "api_server",
                "name": "API Server",
                "description": "Servidor de API REST para operações de negócio",
                "position": {"x": 350, "y": 100},
                "connections": ["database", "cache"]
            },
            {
                "type": "database",
                "name": "PostgreSQL",
                "description": "Banco de dados principal",
                "position": {"x": 500, "y": 100},
                "connections": ["api_server"]
            },
            {
                "type": "cache",
                "name": "Redis Cache",
                "description": "Cache em memória para melhorar performance",
                "position": {"x": 350, "y": 200},
                "connections": ["api_server"]
            }
        ],
        "data_flows": [
            {
                "from": "user",
                "to": "web_server",
                "protocol": "HTTPS",
                "data_type": "HTTP Requests"
            },
            {
                "from": "web_server",
                "to": "api_server",
                "protocol": "HTTP",
                "data_type": "API Calls"
            },
            {
                "from": "api_server",
                "to": "database",
                "protocol": "TCP",
                "data_type": "SQL Queries"
            },
            {
                "from": "api_server",
                "to": "cache",
                "protocol": "TCP",
                "data_type": "Cache Operations"
            }
        ],
        "entry_points": ["web_server"],
        "architecture_type": "3-tier web application"
    }

def demonstrate_analysis():
    """Demonstra o processo completo de análise"""
    print("🛡️ FIAP Threat Modeling AI - Demonstração")
    print("=" * 50)
    
    # 1. Simula análise de arquitetura
    print("\n1. 📊 Análise de Arquitetura")
    print("-" * 30)
    
    # Em um cenário real, isso viria da análise de uma imagem
    architecture_data = create_sample_architecture_data()
    
    print(f"✅ Componentes identificados: {len(architecture_data['components'])}")
    for component in architecture_data['components']:
        print(f"   • {component['name']} ({component['type']})")
    
    print(f"✅ Fluxos de dados: {len(architecture_data['data_flows'])}")
    print(f"✅ Pontos de entrada: {len(architecture_data['entry_points'])}")
    
    # 2. Análise STRIDE
    print("\n2. 🛡️ Análise de Ameaças STRIDE")
    print("-" * 30)
    
    try:
        stride_analyzer = STRIDEAnalyzer()
        threats_result = stride_analyzer.analyze_threats(architecture_data)
        
        if 'error' in threats_result:
            print(f"❌ Erro na análise STRIDE: {threats_result['error']}")
            print("   (Isso é esperado se a API key não estiver configurada)")
        else:
            threats = threats_result.get('threats', [])
            print(f"✅ Ameaças identificadas: {len(threats)}")
            
            for threat in threats[:3]:  # Mostra apenas as primeiras 3
                print(f"   • {threat.get('title', 'N/A')} ({threat.get('category', 'N/A')}) - {threat.get('risk_level', 'N/A')}")
    except Exception as e:
        print(f"❌ Erro na análise STRIDE: {str(e)}")
        print("   (Isso é esperado se a API key não estiver configurada)")
    
    # 3. Busca de vulnerabilidades
    print("\n3. 🔍 Busca de Vulnerabilidades")
    print("-" * 30)
    
    try:
        vuln_analyzer = VulnerabilityAnalyzer()
        
        # Simula busca de vulnerabilidades para diferentes componentes
        components_to_analyze = ["web_server", "api_server", "database"]
        
        for component_type in components_to_analyze:
            print(f"   Analisando {component_type}...")
            vuln_result = vuln_analyzer.find_vulnerabilities(component_type, "I")  # Information Disclosure
            
            if 'error' not in vuln_result:
                vulnerabilities = vuln_result.get('vulnerabilities', [])
                print(f"   ✅ Vulnerabilidades encontradas: {len(vulnerabilities)}")
            else:
                print(f"   ❌ Erro: {vuln_result['error']}")
    except Exception as e:
        print(f"❌ Erro na busca de vulnerabilidades: {str(e)}")
    
    # 4. Geração de relatório
    print("\n4. 📄 Geração de Relatório")
    print("-" * 30)
    
    try:
        report_generator = ReportGenerator()
        
        # Cria dados de exemplo para o relatório
        sample_threats = {
            "threats": [
                {
                    "id": "threat_1",
                    "category": "S",
                    "component": "web_server",
                    "title": "Spoofing de Usuário",
                    "description": "Possibilidade de falsificação de identidade do usuário",
                    "likelihood": "Medium",
                    "impact": "High",
                    "risk_level": "High"
                },
                {
                    "id": "threat_2",
                    "category": "I",
                    "component": "database",
                    "title": "Divulgação de Dados Sensíveis",
                    "description": "Exposição não autorizada de informações do banco de dados",
                    "likelihood": "Low",
                    "impact": "Critical",
                    "risk_level": "High"
                }
            ],
            "summary": {
                "total_threats": 2,
                "critical_risks": 0,
                "high_risks": 2,
                "medium_risks": 0,
                "low_risks": 0
            }
        }
        
        sample_vulnerabilities = {
            "vulnerabilities": [
                {
                    "name": "SQL Injection",
                    "severity": "High",
                    "description": "Injeção de código SQL malicioso"
                }
            ]
        }
        
        # Gera relatório HTML
        report_path = report_generator.generate_html_report(
            architecture_data, sample_threats, sample_vulnerabilities
        )
        
        print(f"✅ Relatório HTML gerado: {report_path}")
        
        # Gera relatório JSON
        json_report_path = report_generator.generate_json_report(
            architecture_data, sample_threats, sample_vulnerabilities
        )
        
        print(f"✅ Relatório JSON gerado: {json_report_path}")
        
    except Exception as e:
        print(f"❌ Erro na geração de relatório: {str(e)}")
    
    # 5. Demonstração do gerenciador de dataset
    print("\n5. 📚 Gerenciamento de Dataset")
    print("-" * 30)
    
    try:
        dataset_manager = DatasetManager()
        
        # Cria anotações de exemplo
        sample_annotations = {
            "components": architecture_data['components']
        }
        
        # Simula adição ao dataset (sem imagem real)
        print("   ✅ Dataset configurado com sucesso")
        print(f"   📁 Diretório do dataset: {dataset_manager.dataset_folder}")
        
        # Mostra estatísticas do dataset
        stats = dataset_manager.get_dataset_statistics()
        print(f"   📊 Estatísticas:")
        print(f"      • Total de imagens: {stats['total_images']}")
        print(f"      • Total de anotações: {stats['total_annotations']}")
        print(f"      • Média de anotações por imagem: {stats['average_annotations_per_image']:.2f}")
        
    except Exception as e:
        print(f"❌ Erro no gerenciamento de dataset: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🎉 Demonstração concluída!")
    print("\nPara usar o sistema completo:")
    print("1. Configure sua API key do Claude: ANTHROPIC_API_KEY")
    print("2. Execute: python main.py --mode web")
    print("3. Acesse: http://localhost:5000")
    print("4. Faça upload de uma imagem de diagrama de arquitetura")

def demonstrate_api_usage():
    """Demonstra como usar as APIs diretamente"""
    print("\n🔧 Uso Direto das APIs")
    print("=" * 30)
    
    # Exemplo de uso do ImageAnalyzer
    print("\n📊 ImageAnalyzer:")
    print("```python")
    print("from src.image_analyzer import ImageAnalyzer")
    print("analyzer = ImageAnalyzer()")
    print("result = analyzer.analyze_architecture('diagrama.png')")
    print("```")
    
    # Exemplo de uso do STRIDEAnalyzer
    print("\n🛡️ STRIDEAnalyzer:")
    print("```python")
    print("from src.stride_analyzer import STRIDEAnalyzer")
    print("stride = STRIDEAnalyzer()")
    print("threats = stride.analyze_threats(architecture_data)")
    print("```")
    
    # Exemplo de uso do VulnerabilityAnalyzer
    print("\n🔍 VulnerabilityAnalyzer:")
    print("```python")
    print("from src.vulnerability_analyzer import VulnerabilityAnalyzer")
    print("vuln = VulnerabilityAnalyzer()")
    print("vulnerabilities = vuln.find_vulnerabilities('web_server', 'S')")
    print("```")
    
    # Exemplo de uso do ReportGenerator
    print("\n📄 ReportGenerator:")
    print("```python")
    print("from src.report_generator import ReportGenerator")
    print("generator = ReportGenerator()")
    print("report = generator.generate_html_report(analysis, threats, vulns)")
    print("```")

if __name__ == "__main__":
    demonstrate_analysis()
    demonstrate_api_usage()
