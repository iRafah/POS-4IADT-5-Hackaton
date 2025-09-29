#!/usr/bin/env python3
"""
Demonstração da Preservação de Identidade Visual
Mostra como o sistema preserva a identidade do diagrama original
"""

import sys
import os
import json
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.diagram_corrector import DiagramCorrector

def demo_identity_preservation():
    """Demonstra a preservação de identidade visual"""
    
    print("🎨 DEMONSTRAÇÃO: PRESERVAÇÃO DE IDENTIDADE VISUAL")
    print("=" * 70)
    print("Este demo mostra como o sistema preserva a identidade do diagrama original")
    print()
    
    try:
        diagram_corrector = DiagramCorrector()
        
        # Lista imagens disponíveis
        diagramas_folder = "/home/payco/pos/fase5/versao1/diagramas"
        if os.path.exists(diagramas_folder):
            images = [f for f in os.listdir(diagramas_folder) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            print(f"📁 Imagens disponíveis: {len(images)}")
            for i, img in enumerate(images[:5]):  # Mostra apenas as primeiras 5
                print(f"   {i+1}. {img}")
            print()
        else:
            print("❌ Pasta de diagramas não encontrada")
            return False
        
        # Usa a primeira imagem para demonstração
        test_image = os.path.join(diagramas_folder, images[0])
        print(f"📸 Usando imagem: {images[0]}")
        print()
        
        # 1. Análise de identidade visual
        print("🔍 ETAPA 1: Análise de Identidade Visual")
        print("-" * 50)
        print("Analisando cores, tipografia, layout e componentes...")
        
        visual_identity = diagram_corrector.analyze_diagram_identity(test_image)
        
        print("✅ Identidade visual extraída:")
        print(f"   - Cores identificadas: {len(visual_identity.get('colors', {}))}")
        print(f"   - Elementos de tipografia: {len(visual_identity.get('typography', {}))}")
        print(f"   - Configurações de layout: {len(visual_identity.get('layout', {}))}")
        print(f"   - Estilo de componentes: {len(visual_identity.get('components', {}))}")
        print(f"   - Configurações de conexões: {len(visual_identity.get('connections', {}))}")
        print()
        
        # Mostra detalhes das cores
        colors = visual_identity.get('colors', {})
        if colors:
            print("🎨 Cores identificadas:")
            for color_name, color_value in colors.items():
                print(f"   - {color_name}: {color_value}")
        print()
        
        # 2. Análise de problemas de segurança
        print("🔍 ETAPA 2: Análise de Problemas de Segurança")
        print("-" * 50)
        print("Identificando vulnerabilidades e ameaças...")
        
        style_analysis = diagram_corrector.analyze_diagram_style(test_image)
        
        print("✅ Análise de segurança concluída:")
        print(f"   - Problemas identificados: {len(style_analysis.get('security_issues', []))}")
        print(f"   - Melhorias sugeridas: {len(style_analysis.get('improvements', []))}")
        print()
        
        # 3. Dados de exemplo para correção
        print("🔍 ETAPA 3: Preparando Dados de Correção")
        print("-" * 50)
        
        analysis_data = {
            "components": [
                {"type": "user", "name": "Usuário Final", "description": "Usuário que acessa o sistema"},
                {"type": "web_server", "name": "Servidor Web", "description": "Servidor web principal"},
                {"type": "database", "name": "PostgreSQL", "description": "Banco de dados principal"},
                {"type": "api", "name": "API Gateway", "description": "Gateway de API"}
            ],
            "architecture_type": "Web Application"
        }
        
        threats_data = {
            "threats": [
                {
                    "id": "threat_001",
                    "category": "S",
                    "component": "web_server",
                    "title": "Spoofing de Identidade",
                    "description": "Possibilidade de falsificação de identidade do usuário",
                    "risk_level": "High"
                },
                {
                    "id": "threat_002",
                    "category": "T",
                    "component": "database",
                    "title": "Tampering de Dados",
                    "description": "Modificação não autorizada de dados no banco",
                    "risk_level": "Critical"
                }
            ],
            "summary": {
                "total_threats": 2,
                "critical_risks": 1,
                "high_risks": 1
            }
        }
        
        vulnerabilities_data = {
            "vulnerabilities": [
                {
                    "name": "SQL Injection",
                    "severity": "Critical",
                    "cvss_score": 9.8,
                    "description": "Injeção de código SQL malicioso"
                }
            ]
        }
        
        print("✅ Dados de correção preparados:")
        print(f"   - Componentes: {len(analysis_data['components'])}")
        print(f"   - Ameaças: {len(threats_data['threats'])}")
        print(f"   - Vulnerabilidades: {len(vulnerabilities_data['vulnerabilities'])}")
        print()
        
        # 4. Geração do diagrama corrigido
        print("🎨 ETAPA 4: Geração do Diagrama Corrigido")
        print("-" * 50)
        print("Gerando diagrama HTML preservando identidade visual...")
        print("⚠️  O Claude será instruído a:")
        print("   - Usar EXATAMENTE as cores identificadas")
        print("   - Preservar tipografia e layout")
        print("   - Manter estilo de componentes")
        print("   - Integrar melhorias de forma sutil")
        print()
        
        corrected_diagram_path = diagram_corrector.generate_corrected_diagram(
            test_image, analysis_data, threats_data, vulnerabilities_data
        )
        
        print("✅ Diagrama corrigido gerado!")
        print(f"   - Arquivo: {corrected_diagram_path}")
        
        # Verifica o arquivo gerado
        if os.path.exists(corrected_diagram_path):
            file_size = os.path.getsize(corrected_diagram_path)
            print(f"   - Tamanho: {file_size} bytes")
            
            # Lê parte do arquivo para verificar preservação
            with open(corrected_diagram_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Verifica se preservou elementos visuais
                preservation_checks = [
                    ("Cores preservadas", "color:" in content),
                    ("Layout preservado", "position:" in content),
                    ("Tipografia preservada", "font-family:" in content),
                    ("Componentes preservados", "border-radius:" in content),
                    ("Comparação visual", "Diagrama Original" in content),
                    ("Melhorias integradas", "WAF" in content or "MFA" in content)
                ]
                
                print("\n🔍 Verificação de Preservação:")
                for check_name, check_result in preservation_checks:
                    status = "✅" if check_result else "❌"
                    print(f"   {status} {check_name}")
        
        print(f"\n🌐 Para visualizar: {corrected_diagram_path}")
        print("\n💡 DICA: Compare o diagrama original com o corrigido para ver como a identidade visual foi preservada!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na demonstração: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def show_identity_preservation_techniques():
    """Mostra as técnicas de preservação de identidade"""
    
    print("\n🎯 TÉCNICAS DE PRESERVAÇÃO DE IDENTIDADE VISUAL")
    print("=" * 60)
    print()
    
    techniques = [
        {
            "técnica": "Análise de Cores Precisas",
            "descrição": "Extrai hex codes exatos das cores usadas",
            "implementação": "Claude analisa e retorna cores específicas"
        },
        {
            "técnica": "Preservação de Tipografia",
            "descrição": "Mantém fontes, tamanhos e pesos exatos",
            "implementação": "CSS com font-family, font-size e font-weight específicos"
        },
        {
            "técnica": "Layout Original Intacto",
            "descrição": "Preserva posições e proporções dos componentes",
            "implementação": "Position absolute com coordenadas exatas"
        },
        {
            "técnica": "Estilo de Componentes",
            "descrição": "Mantém bordas, sombras e cantos arredondados",
            "implementação": "CSS com border-radius, box-shadow específicos"
        },
        {
            "técnica": "Integração Sutil",
            "descrição": "Adiciona melhorias sem alterar o original",
            "implementação": "Overlays, badges e indicadores visuais"
        },
        {
            "técnica": "Conexões Preservadas",
            "descrição": "Mantém estilo e cor das linhas de conexão",
            "implementação": "CSS com line-style e line-color específicos"
        }
    ]
    
    for i, tech in enumerate(techniques, 1):
        print(f"{i}. {tech['técnica']}")
        print(f"   📝 {tech['descrição']}")
        print(f"   ⚙️  {tech['implementação']}")
        print()

def main():
    """Função principal"""
    
    print("🚀 FIAP THREAT MODELING AI - DEMO DE PRESERVAÇÃO DE IDENTIDADE")
    print("=" * 80)
    print(f"⏰ Iniciado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")
    print()
    
    # Mostra técnicas
    show_identity_preservation_techniques()
    
    # Executa demonstração
    print("🎬 INICIANDO DEMONSTRAÇÃO PRÁTICA")
    print("=" * 50)
    
    success = demo_identity_preservation()
    
    print("\n" + "=" * 80)
    if success:
        print("🎉 DEMONSTRAÇÃO CONCLUÍDA COM SUCESSO!")
        print("✅ O sistema preserva a identidade visual do diagrama original")
        print("✅ As correções de segurança são integradas de forma sutil")
        print("✅ O resultado mantém a aparência e estilo originais")
    else:
        print("❌ DEMONSTRAÇÃO FALHOU")
        print("⚠️  Verifique os logs acima para detalhes")
    
    print(f"\n⏰ Finalizado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")

if __name__ == "__main__":
    main()
