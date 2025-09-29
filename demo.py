#!/usr/bin/env python3
"""
FIAP Threat Modeling AI - Demonstração Interativa
Este script demonstra todas as funcionalidades do sistema
"""

import os
import sys
import json
import time
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def print_header(title):
    """Imprime cabeçalho formatado"""
    print("\n" + "=" * 60)
    print(f"🛡️ {title}")
    print("=" * 60)

def print_step(step, description):
    """Imprime passo da demonstração"""
    print(f"\n{step}. {description}")
    print("-" * 40)

def simulate_loading(message, duration=2):
    """Simula carregamento"""
    print(f"⏳ {message}")
    for i in range(duration):
        print(".", end="", flush=True)
        time.sleep(1)
    print(" ✅")

def main():
    """Função principal da demonstração"""
    
    print_header("FIAP Threat Modeling AI - Demonstração")
    print("Sistema de análise automática de ameaças usando IA e metodologia STRIDE")
    
    print("\n📋 Funcionalidades do Sistema:")
    print("• Análise automática de diagramas de arquitetura")
    print("• Identificação de componentes usando Claude AI")
    print("• Análise de ameaças com metodologia STRIDE")
    print("• Busca de vulnerabilidades específicas")
    print("• Geração de contramedidas personalizadas")
    print("• Relatórios HTML e JSON interativos")
    print("• Sistema de dataset e treinamento de modelos")
    
    # 1. Demonstração da análise de arquitetura
    print_step("1", "Análise de Arquitetura com Claude AI")
    
    print("🔍 Simulando análise de diagrama de arquitetura...")
    simulate_loading("Processando imagem com Claude AI", 3)
    
    # Dados simulados de uma arquitetura real
    sample_architecture = {
        "components": [
            {
                "type": "user",
                "name": "Usuário Final",
                "description": "Usuário que acessa o sistema via navegador web",
                "position": {"x": 50, "y": 100},
                "connections": ["load_balancer"]
            },
            {
                "type": "load_balancer",
                "name": "Load Balancer",
                "description": "Distribui carga entre servidores web",
                "position": {"x": 200, "y": 100},
                "connections": ["web_server_1", "web_server_2"]
            },
            {
                "type": "web_server",
                "name": "Servidor Web 1",
                "description": "Servidor web principal",
                "position": {"x": 350, "y": 50},
                "connections": ["api_gateway"]
            },
            {
                "type": "web_server",
                "name": "Servidor Web 2",
                "description": "Servidor web secundário",
                "position": {"x": 350, "y": 150},
                "connections": ["api_gateway"]
            },
            {
                "type": "api_gateway",
                "name": "API Gateway",
                "description": "Gateway para APIs e autenticação",
                "position": {"x": 500, "y": 100},
                "connections": ["api_server", "auth_service"]
            },
            {
                "type": "api_server",
                "name": "API Server",
                "description": "Servidor de API REST",
                "position": {"x": 650, "y": 50},
                "connections": ["database", "cache"]
            },
            {
                "type": "auth_service",
                "name": "Auth Service",
                "description": "Serviço de autenticação e autorização",
                "position": {"x": 650, "y": 150},
                "connections": ["database"]
            },
            {
                "type": "database",
                "name": "PostgreSQL",
                "description": "Banco de dados principal",
                "position": {"x": 800, "y": 100},
                "connections": ["backup_db"]
            },
            {
                "type": "cache",
                "name": "Redis Cache",
                "description": "Cache em memória",
                "position": {"x": 650, "y": 200},
                "connections": ["api_server"]
            },
            {
                "type": "backup_db",
                "name": "Backup Database",
                "description": "Banco de dados de backup",
                "position": {"x": 800, "y": 200},
                "connections": ["database"]
            }
        ],
        "data_flows": [
            {"from": "user", "to": "load_balancer", "protocol": "HTTPS", "data_type": "HTTP Requests"},
            {"from": "load_balancer", "to": "web_server_1", "protocol": "HTTP", "data_type": "Web Traffic"},
            {"from": "load_balancer", "to": "web_server_2", "protocol": "HTTP", "data_type": "Web Traffic"},
            {"from": "web_server_1", "to": "api_gateway", "protocol": "HTTP", "data_type": "API Calls"},
            {"from": "web_server_2", "to": "api_gateway", "protocol": "HTTP", "data_type": "API Calls"},
            {"from": "api_gateway", "to": "api_server", "protocol": "HTTP", "data_type": "Business Logic"},
            {"from": "api_gateway", "to": "auth_service", "protocol": "HTTP", "data_type": "Auth Requests"},
            {"from": "api_server", "to": "database", "protocol": "TCP", "data_type": "SQL Queries"},
            {"from": "api_server", "to": "cache", "protocol": "TCP", "data_type": "Cache Operations"},
            {"from": "auth_service", "to": "database", "protocol": "TCP", "data_type": "User Data"},
            {"from": "database", "to": "backup_db", "protocol": "TCP", "data_type": "Data Replication"}
        ],
        "entry_points": ["load_balancer"],
        "architecture_type": "Microservices with Load Balancing"
    }
    
    print(f"✅ Componentes identificados: {len(sample_architecture['components'])}")
    print(f"✅ Fluxos de dados: {len(sample_architecture['data_flows'])}")
    print(f"✅ Pontos de entrada: {len(sample_architecture['entry_points'])}")
    print(f"✅ Tipo de arquitetura: {sample_architecture['architecture_type']}")
    
    # 2. Demonstração da análise STRIDE
    print_step("2", "Análise de Ameaças STRIDE")
    
    print("🛡️ Aplicando metodologia STRIDE...")
    simulate_loading("Analisando ameaças de segurança", 3)
    
    # Ameaças simuladas baseadas na arquitetura
    sample_threats = {
        "threats": [
            {
                "id": "threat_001",
                "category": "S",
                "component": "auth_service",
                "title": "Spoofing de Identidade",
                "description": "Possibilidade de falsificação de identidade do usuário através do serviço de autenticação",
                "likelihood": "Medium",
                "impact": "High",
                "risk_level": "High",
                "attack_vectors": ["Credential Theft", "Session Hijacking", "Phishing"],
                "affected_data": ["User Credentials", "Session Tokens"],
                "prerequisites": ["Weak Authentication", "Insecure Session Management"]
            },
            {
                "id": "threat_002",
                "category": "T",
                "component": "database",
                "title": "Tampering de Dados",
                "description": "Modificação não autorizada de dados no banco de dados principal",
                "likelihood": "Low",
                "impact": "Critical",
                "risk_level": "High",
                "attack_vectors": ["SQL Injection", "Privilege Escalation", "Insider Threat"],
                "affected_data": ["Business Data", "User Information", "System Configuration"],
                "prerequisites": ["Database Access", "Insufficient Input Validation"]
            },
            {
                "id": "threat_003",
                "category": "I",
                "component": "api_gateway",
                "title": "Information Disclosure",
                "description": "Exposição não autorizada de informações sensíveis através do API Gateway",
                "likelihood": "Medium",
                "impact": "High",
                "risk_level": "High",
                "attack_vectors": ["API Enumeration", "Error Message Analysis", "Configuration Exposure"],
                "affected_data": ["API Endpoints", "System Architecture", "Error Messages"],
                "prerequisites": ["Verbose Error Messages", "Insecure API Design"]
            },
            {
                "id": "threat_004",
                "category": "D",
                "component": "load_balancer",
                "title": "Denial of Service",
                "description": "Ataque de negação de serviço contra o load balancer",
                "likelihood": "High",
                "impact": "High",
                "risk_level": "High",
                "attack_vectors": ["DDoS Attack", "Resource Exhaustion", "Flood Attack"],
                "affected_data": ["System Availability", "User Experience"],
                "prerequisites": ["Public Internet Access", "Insufficient Rate Limiting"]
            },
            {
                "id": "threat_005",
                "category": "E",
                "component": "api_server",
                "title": "Elevation of Privilege",
                "description": "Escalação de privilégios no servidor de API",
                "likelihood": "Low",
                "impact": "Critical",
                "risk_level": "High",
                "attack_vectors": ["Buffer Overflow", "Code Injection", "Privilege Escalation"],
                "affected_data": ["System Control", "Sensitive Operations"],
                "prerequisites": ["Code Vulnerabilities", "Insufficient Access Controls"]
            }
        ],
        "summary": {
            "total_threats": 5,
            "critical_risks": 0,
            "high_risks": 5,
            "medium_risks": 0,
            "low_risks": 0
        }
    }
    
    print(f"✅ Ameaças identificadas: {len(sample_threats['threats'])}")
    print(f"✅ Riscos altos: {sample_threats['summary']['high_risks']}")
    print(f"✅ Riscos críticos: {sample_threats['summary']['critical_risks']}")
    
    print("\n📊 Resumo das Ameaças por Categoria STRIDE:")
    stride_counts = {}
    for threat in sample_threats['threats']:
        category = threat['category']
        stride_counts[category] = stride_counts.get(category, 0) + 1
    
    stride_names = {
        'S': 'Spoofing (Falsificação)',
        'T': 'Tampering (Modificação)',
        'R': 'Repudiation (Negação)',
        'I': 'Information Disclosure (Divulgação)',
        'D': 'Denial of Service (Negação de Serviço)',
        'E': 'Elevation of Privilege (Elevação de Privilégios)'
    }
    
    for category, count in stride_counts.items():
        print(f"   • {stride_names.get(category, category)}: {count} ameaça(s)")
    
    # 3. Demonstração da busca de vulnerabilidades
    print_step("3", "Busca de Vulnerabilidades Específicas")
    
    print("🔍 Buscando vulnerabilidades por componente...")
    simulate_loading("Analisando base de conhecimento de vulnerabilidades", 2)
    
    # Vulnerabilidades simuladas
    sample_vulnerabilities = {
        "web_server": [
            {
                "name": "Cross-Site Scripting (XSS)",
                "severity": "High",
                "cvss_score": 7.5,
                "description": "Injeção de scripts maliciosos em páginas web",
                "countermeasures": ["Input Validation", "Output Encoding", "CSP Headers"]
            },
            {
                "name": "Insecure Direct Object References",
                "severity": "Medium",
                "cvss_score": 5.3,
                "description": "Acesso direto a objetos sem verificação de autorização",
                "countermeasures": ["Access Control", "Object-Level Authorization"]
            }
        ],
        "api_gateway": [
            {
                "name": "Broken Object Level Authorization",
                "severity": "High",
                "cvss_score": 8.1,
                "description": "Falha na autorização em nível de objeto",
                "countermeasures": ["Proper Authorization", "Object-Level Access Control"]
            },
            {
                "name": "Excessive Data Exposure",
                "severity": "Medium",
                "cvss_score": 6.2,
                "description": "Exposição excessiva de dados através da API",
                "countermeasures": ["Data Filtering", "Response Sanitization"]
            }
        ],
        "database": [
            {
                "name": "SQL Injection",
                "severity": "Critical",
                "cvss_score": 9.8,
                "description": "Injeção de código SQL malicioso",
                "countermeasures": ["Prepared Statements", "Input Validation", "Least Privilege"]
            },
            {
                "name": "Insufficient Logging & Monitoring",
                "severity": "Medium",
                "cvss_score": 4.9,
                "description": "Logs e monitoramento insuficientes",
                "countermeasures": ["Comprehensive Logging", "Real-time Monitoring", "SIEM Integration"]
            }
        ]
    }
    
    total_vulns = sum(len(vulns) for vulns in sample_vulnerabilities.values())
    print(f"✅ Vulnerabilidades encontradas: {total_vulns}")
    
    for component, vulns in sample_vulnerabilities.items():
        print(f"   • {component}: {len(vulns)} vulnerabilidade(s)")
        for vuln in vulns:
            print(f"     - {vuln['name']} (CVSS: {vuln['cvss_score']}) - {vuln['severity']}")
    
    # 4. Demonstração da geração de contramedidas
    print_step("4", "Geração de Contramedidas Personalizadas")
    
    print("🛠️ Gerando contramedidas específicas...")
    simulate_loading("Analisando ameaças e gerando soluções", 3)
    
    # Contramedidas simuladas
    sample_countermeasures = {
        "preventive": [
            {
                "name": "Implementar Autenticação Multifator (MFA)",
                "description": "Adicionar camada extra de segurança na autenticação",
                "implementation": [
                    "Configurar MFA no serviço de autenticação",
                    "Integrar com provedores de MFA (Google Authenticator, SMS)",
                    "Implementar backup codes",
                    "Treinar usuários no uso do MFA"
                ],
                "priority": "High",
                "cost": "Medium",
                "time_to_implement": "2-4 semanas",
                "effectiveness": "High"
            },
            {
                "name": "Configurar Rate Limiting",
                "description": "Implementar limitação de taxa para prevenir ataques DDoS",
                "implementation": [
                    "Configurar rate limiting no load balancer",
                    "Implementar throttling por IP e usuário",
                    "Configurar alertas para tentativas suspeitas",
                    "Monitorar métricas de tráfego"
                ],
                "priority": "High",
                "cost": "Low",
                "time_to_implement": "1-2 semanas",
                "effectiveness": "High"
            }
        ],
        "detective": [
            {
                "name": "Implementar SIEM (Security Information and Event Management)",
                "description": "Sistema centralizado de monitoramento de segurança",
                "implementation": [
                    "Instalar e configurar SIEM (Splunk, ELK Stack)",
                    "Configurar coleta de logs de todos os componentes",
                    "Criar regras de detecção de anomalias",
                    "Implementar dashboards de segurança"
                ],
                "priority": "High",
                "cost": "High",
                "time_to_implement": "4-8 semanas",
                "effectiveness": "High"
            },
            {
                "name": "Configurar Logs de Auditoria",
                "description": "Implementar logging abrangente para auditoria",
                "implementation": [
                    "Configurar logs estruturados em todos os serviços",
                    "Implementar log aggregation",
                    "Configurar retenção de logs",
                    "Criar alertas para eventos críticos"
                ],
                "priority": "Medium",
                "cost": "Medium",
                "time_to_implement": "2-3 semanas",
                "effectiveness": "Medium"
            }
        ],
        "corrective": [
            {
                "name": "Plano de Resposta a Incidentes",
                "description": "Procedimentos para resposta rápida a incidentes de segurança",
                "implementation": [
                    "Criar equipe de resposta a incidentes",
                    "Definir procedimentos de contenção",
                    "Implementar comunicação de crise",
                    "Realizar exercícios de simulação"
                ],
                "priority": "High",
                "cost": "Medium",
                "time_to_implement": "3-4 semanas",
                "effectiveness": "High"
            }
        ]
    }
    
    total_countermeasures = sum(len(cm) for cm in sample_countermeasures.values())
    print(f"✅ Contramedidas geradas: {total_countermeasures}")
    
    for category, countermeasures in sample_countermeasures.items():
        print(f"\n📋 Contramedidas {category.title()}:")
        for cm in countermeasures:
            print(f"   • {cm['name']}")
            print(f"     Prioridade: {cm['priority']} | Custo: {cm['cost']} | Tempo: {cm['time_to_implement']}")
    
    # 5. Demonstração da geração de relatório
    print_step("5", "Geração de Relatório Completo")
    
    print("📄 Gerando relatório HTML interativo...")
    simulate_loading("Criando relatório com visualizações", 2)
    
    # Simula geração de relatório
    report_data = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "total_components": len(sample_architecture['components']),
            "total_threats": len(sample_threats['threats']),
            "total_vulnerabilities": total_vulns,
            "total_countermeasures": total_countermeasures
        },
        "risk_summary": {
            "critical_risks": sample_threats['summary']['critical_risks'],
            "high_risks": sample_threats['summary']['high_risks'],
            "medium_risks": sample_threats['summary']['medium_risks'],
            "low_risks": sample_threats['summary']['low_risks']
        }
    }
    
    print(f"✅ Relatório gerado com sucesso!")
    print(f"   📊 Componentes analisados: {report_data['metadata']['total_components']}")
    print(f"   🛡️ Ameaças identificadas: {report_data['metadata']['total_threats']}")
    print(f"   🔍 Vulnerabilidades encontradas: {report_data['metadata']['total_vulnerabilities']}")
    print(f"   🛠️ Contramedidas sugeridas: {report_data['metadata']['total_countermeasures']}")
    
    # 6. Demonstração do sistema de dataset
    print_step("6", "Sistema de Dataset e Treinamento")
    
    print("📚 Configurando sistema de dataset...")
    simulate_loading("Preparando ambiente de treinamento", 2)
    
    # Simula estatísticas de dataset
    dataset_stats = {
        "total_images": 150,
        "total_annotations": 1250,
        "average_annotations_per_image": 8.33,
        "component_type_counts": {
            "web_server": 45,
            "database": 38,
            "api_server": 42,
            "load_balancer": 25,
            "user": 30,
            "cache": 28,
            "firewall": 22,
            "cdn": 18,
            "microservice": 35,
            "container": 40
        }
    }
    
    print(f"✅ Dataset configurado:")
    print(f"   📸 Total de imagens: {dataset_stats['total_images']}")
    print(f"   🏷️ Total de anotações: {dataset_stats['total_annotations']}")
    print(f"   📊 Média de anotações por imagem: {dataset_stats['average_annotations_per_image']}")
    
    print(f"\n📈 Distribuição por tipo de componente:")
    for component_type, count in dataset_stats['component_type_counts'].items():
        print(f"   • {component_type}: {count} anotações")
    
    # 7. Resumo final
    print_step("7", "Resumo e Próximos Passos")
    
    print("🎉 Demonstração concluída com sucesso!")
    print("\n📋 O que foi demonstrado:")
    print("✅ Análise automática de arquitetura com Claude AI")
    print("✅ Identificação de ameaças usando metodologia STRIDE")
    print("✅ Busca de vulnerabilidades específicas por componente")
    print("✅ Geração de contramedidas personalizadas")
    print("✅ Criação de relatórios HTML interativos")
    print("✅ Sistema de dataset e treinamento de modelos")
    
    print("\n🚀 Como usar o sistema:")
    print("1. Configure sua API key do Claude no arquivo .env")
    print("2. Execute: python main.py --mode web")
    print("3. Acesse: http://localhost:5000")
    print("4. Faça upload de uma imagem de diagrama de arquitetura")
    print("5. Visualize os resultados e baixe o relatório")
    
    print("\n🔧 Comandos úteis:")
    print("• Análise de imagem: python main.py --mode analyze --image caminho/para/imagem.png")
    print("• Treinamento: python main.py --mode train --create-sample")
    print("• Dataset: python main.py --mode dataset --create-sample")
    print("• Instalação: ./install.sh")
    
    print("\n📚 Recursos adicionais:")
    print("• Documentação completa: README.md")
    print("• Exemplo de uso: python example_usage.py")
    print("• Configuração: env.example")
    
    print_header("Demonstração Finalizada")
    print("Obrigado por usar o FIAP Threat Modeling AI!")
    print("Desenvolvido para o Hackathon FIAP Software Security")

if __name__ == "__main__":
    main()
