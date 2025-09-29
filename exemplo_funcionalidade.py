#!/usr/bin/env python3
"""
Exemplo de Uso da Análise de Funcionalidade do Sistema
Demonstra como usar a nova funcionalidade para entender o que o sistema faz
"""

import sys
import os
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.image_analyzer import ImageAnalyzer
from src.stride_analyzer import STRIDEAnalyzer
from src.vulnerability_analyzer import VulnerabilityAnalyzer
from src.report_generator import ReportGenerator

def exemplo_analise_completa():
    """Exemplo de análise completa com funcionalidade do sistema"""
    
    print("🚀 EXEMPLO: ANÁLISE COMPLETA COM FUNCIONALIDADE")
    print("=" * 60)
    
    # Caminho para uma imagem de exemplo
    image_path = "/home/payco/pos/fase5/versao1/diagramas/imagens-000.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Imagem não encontrada: {image_path}")
        print("💡 Coloque uma imagem de arquitetura no diretório diagramas/")
        return
    
    try:
        # 1. Análise de imagem (inclui funcionalidade)
        print("🔍 Passo 1: Analisando arquitetura e funcionalidade...")
        image_analyzer = ImageAnalyzer()
        analysis_data = image_analyzer.analyze_architecture(image_path)
        
        print("✅ Análise concluída!")
        print(f"   📊 Componentes identificados: {len(analysis_data.get('components', []))}")
        
        # Mostrar análise de funcionalidade
        if 'functionality_analysis' in analysis_data:
            functionality = analysis_data['functionality_analysis']
            print("\n🧠 FUNCIONALIDADE DO SISTEMA:")
            print("-" * 40)
            print(f"🎯 Propósito: {functionality.get('system_purpose', 'N/A')}")
            print(f"🏗️ Arquitetura: {functionality.get('architecture_type', 'N/A')}")
            print(f"💼 Domínio: {functionality.get('business_domain', 'N/A')}")
            print(f"💡 Valor: {functionality.get('business_value', 'N/A')}")
        
        # 2. Análise de ameaças STRIDE
        print("\n🔍 Passo 2: Analisando ameaças STRIDE...")
        stride_analyzer = STRIDEAnalyzer()
        threats_data = stride_analyzer.analyze_threats(analysis_data)
        
        print("✅ Análise de ameaças concluída!")
        print(f"   ⚠️ Ameaças encontradas: {len(threats_data.get('threats', []))}")
        
        # 3. Análise de vulnerabilidades
        print("\n🔍 Passo 3: Analisando vulnerabilidades...")
        vulnerability_analyzer = VulnerabilityAnalyzer()
        vulnerabilities_data = vulnerability_analyzer.find_vulnerabilities(analysis_data, threats_data)
        
        print("✅ Análise de vulnerabilidades concluída!")
        print(f"   🔓 Vulnerabilidades encontradas: {len(vulnerabilities_data.get('vulnerabilities', []))}")
        
        # 4. Geração de relatório completo
        print("\n📄 Passo 4: Gerando relatório completo...")
        report_generator = ReportGenerator()
        report_path = report_generator.generate_html_report(
            analysis_data, threats_data, vulnerabilities_data
        )
        
        print("✅ Relatório gerado!")
        print(f"   📁 Arquivo: {report_path}")
        print(f"   📊 Tamanho: {os.path.getsize(report_path)} bytes")
        
        # 5. Mostrar resumo executivo
        print("\n📋 RESUMO EXECUTIVO:")
        print("=" * 40)
        
        if 'functionality_analysis' in analysis_data:
            from src.system_analyzer import SystemAnalyzer
            system_analyzer = SystemAnalyzer()
            summary = system_analyzer.generate_system_summary(analysis_data['functionality_analysis'])
            print(summary)
        
        print(f"\n🎉 ANÁLISE COMPLETA FINALIZADA!")
        print(f"📄 Relatório salvo em: {report_path}")
        print(f"🌐 Abra o arquivo no navegador para ver o relatório completo")
        
    except Exception as e:
        print(f"❌ Erro na análise: {str(e)}")
        import traceback
        traceback.print_exc()

def exemplo_apenas_funcionalidade():
    """Exemplo focado apenas na análise de funcionalidade"""
    
    print("\n🧠 EXEMPLO: ANÁLISE APENAS DE FUNCIONALIDADE")
    print("=" * 50)
    
    image_path = "/home/payco/pos/fase5/versao1/diagramas/imagens-000.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Imagem não encontrada: {image_path}")
        return
    
    try:
        from src.system_analyzer import SystemAnalyzer
        
        # Análise básica de componentes primeiro
        image_analyzer = ImageAnalyzer()
        analysis_data = image_analyzer.analyze_architecture(image_path)
        
        # Análise de funcionalidade
        system_analyzer = SystemAnalyzer()
        functionality = system_analyzer.analyze_system_functionality(
            image_path, 
            analysis_data.get('components', [])
        )
        
        print("🧠 ANÁLISE DE FUNCIONALIDADE:")
        print("=" * 40)
        
        # Mostrar cada seção
        sections = [
            ("🎯 Propósito do Sistema", "system_purpose"),
            ("🏗️ Tipo de Arquitetura", "architecture_type"),
            ("💼 Domínio de Negócio", "business_domain"),
            ("🔄 Fluxo de Dados", "data_flow"),
            ("💡 Valor de Negócio", "business_value")
        ]
        
        for title, key in sections:
            value = functionality.get(key, "Não identificado")
            print(f"{title}: {value}")
        
        # Mostrar funções dos componentes
        if 'component_functions' in functionality:
            print(f"\n⚙️ FUNÇÕES DOS COMPONENTES:")
            for component, function in functionality['component_functions'].items():
                print(f"   • {component}: {function}")
        
        # Mostrar processos principais
        if 'key_processes' in functionality:
            print(f"\n🔧 PROCESSOS PRINCIPAIS:")
            for i, process in enumerate(functionality['key_processes'], 1):
                print(f"   {i}. {process}")
        
        # Mostrar tipos de usuários
        if 'user_types' in functionality:
            print(f"\n👥 TIPOS DE USUÁRIOS:")
            for user_type in functionality['user_types']:
                print(f"   • {user_type}")
        
        print(f"\n✅ Análise de funcionalidade concluída!")
        
    except Exception as e:
        print(f"❌ Erro na análise de funcionalidade: {str(e)}")

def main():
    """Função principal"""
    
    print("🚀 FIAP THREAT MODELING AI - EXEMPLO DE FUNCIONALIDADE")
    print("=" * 70)
    print(f"⏰ Iniciado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")
    print()
    
    # Verificar se existe imagem de teste
    test_image = "/home/payco/pos/fase5/versao1/diagramas/imagens-000.jpg"
    
    if not os.path.exists(test_image):
        print("❌ Imagem de teste não encontrada!")
        print("💡 Coloque uma imagem de arquitetura em diagramas/imagens-000.jpg")
        return
    
    # Exemplo 1: Análise completa
    exemplo_analise_completa()
    
    # Exemplo 2: Apenas funcionalidade
    exemplo_apenas_funcionalidade()
    
    print(f"\n⏰ Finalizado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")
    print("\n💡 DICAS DE USO:")
    print("   • A análise de funcionalidade é automática em todas as análises")
    print("   • Os relatórios incluem seção dedicada à funcionalidade")
    print("   • Use para entender o que o sistema faz antes da análise de segurança")
    print("   • Ideal para apresentações para stakeholders de negócio")

if __name__ == "__main__":
    main()
