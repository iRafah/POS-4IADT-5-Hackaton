#!/usr/bin/env python3
"""
Análise de Compliance para FIAP Threat Modeling AI
Verifica conformidade com LGPD, PCI DSS, SOX, ISO 27001, NIST
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum

class ComplianceFramework(Enum):
    LGPD = "lgpd"
    PCI_DSS = "pci_dss"
    SOX = "sox"
    ISO_27001 = "iso_27001"
    NIST = "nist"

class ComplianceAnalyzer:
    """Analisador de compliance e conformidade regulatória"""
    
    def __init__(self):
        self.compliance_rules = self.load_compliance_rules()
        self.reports_folder = "compliance_reports"
        os.makedirs(self.reports_folder, exist_ok=True)
    
    def load_compliance_rules(self) -> Dict[str, Any]:
        """Carrega regras de compliance de diferentes frameworks"""
        
        return {
            "lgpd": {
                "name": "Lei Geral de Proteção de Dados (LGPD)",
                "description": "Lei brasileira de proteção de dados pessoais",
                "requirements": {
                    "data_protection": {
                        "title": "Proteção de Dados Pessoais",
                        "description": "Garantir proteção adequada de dados pessoais",
                        "checks": [
                            "encryption_in_transit",
                            "encryption_at_rest",
                            "access_controls",
                            "data_classification",
                            "retention_policies"
                        ],
                        "weight": 0.3
                    },
                    "consent_management": {
                        "title": "Gestão de Consentimento",
                        "description": "Sistema para gerenciar consentimento dos titulares",
                        "checks": [
                            "consent_capture",
                            "consent_withdrawal",
                            "consent_audit_trail",
                            "privacy_notices"
                        ],
                        "weight": 0.2
                    },
                    "data_subject_rights": {
                        "title": "Direitos dos Titulares",
                        "description": "Implementar direitos dos titulares de dados",
                        "checks": [
                            "data_portability",
                            "data_rectification",
                            "data_erasure",
                            "data_access"
                        ],
                        "weight": 0.2
                    },
                    "data_governance": {
                        "title": "Governança de Dados",
                        "description": "Estrutura de governança para dados pessoais",
                        "checks": [
                            "dpo_appointment",
                            "privacy_impact_assessment",
                            "data_mapping",
                            "vendor_management"
                        ],
                        "weight": 0.3
                    }
                }
            },
            "pci_dss": {
                "name": "Payment Card Industry Data Security Standard",
                "description": "Padrão de segurança para dados de cartão de pagamento",
                "requirements": {
                    "network_security": {
                        "title": "Segurança de Rede",
                        "description": "Proteger dados de cartão em redes",
                        "checks": [
                            "firewall_configuration",
                            "network_segmentation",
                            "secure_remote_access",
                            "network_monitoring"
                        ],
                        "weight": 0.25
                    },
                    "data_protection": {
                        "title": "Proteção de Dados de Cartão",
                        "description": "Proteger dados armazenados de cartão",
                        "checks": [
                            "pan_encryption",
                            "key_management",
                            "data_masking",
                            "secure_deletion"
                        ],
                        "weight": 0.3
                    },
                    "access_control": {
                        "title": "Controle de Acesso",
                        "description": "Restringir acesso a dados de cartão",
                        "checks": [
                            "unique_user_ids",
                            "strong_authentication",
                            "access_review",
                            "physical_access_control"
                        ],
                        "weight": 0.2
                    },
                    "monitoring": {
                        "title": "Monitoramento e Testes",
                        "description": "Monitorar e testar regularmente",
                        "checks": [
                            "log_monitoring",
                            "vulnerability_scanning",
                            "penetration_testing",
                            "security_awareness"
                        ],
                        "weight": 0.25
                    }
                }
            },
            "iso_27001": {
                "name": "ISO/IEC 27001",
                "description": "Sistema de Gestão de Segurança da Informação",
                "requirements": {
                    "information_security_policy": {
                        "title": "Política de Segurança da Informação",
                        "description": "Estabelecer política de segurança",
                        "checks": [
                            "security_policy_document",
                            "policy_approval",
                            "policy_communication",
                            "policy_review"
                        ],
                        "weight": 0.15
                    },
                    "risk_management": {
                        "title": "Gestão de Riscos",
                        "description": "Implementar gestão de riscos de segurança",
                        "checks": [
                            "risk_assessment",
                            "risk_treatment",
                            "risk_monitoring",
                            "risk_communication"
                        ],
                        "weight": 0.25
                    },
                    "access_control": {
                        "title": "Controle de Acesso",
                        "description": "Controlar acesso à informação",
                        "checks": [
                            "access_control_policy",
                            "user_registration",
                            "privilege_management",
                            "access_review"
                        ],
                        "weight": 0.2
                    },
                    "cryptography": {
                        "title": "Criptografia",
                        "description": "Usar criptografia adequadamente",
                        "checks": [
                            "cryptographic_policy",
                            "key_management",
                            "encryption_standards",
                            "digital_signatures"
                        ],
                        "weight": 0.15
                    },
                    "incident_management": {
                        "title": "Gestão de Incidentes",
                        "description": "Gerenciar incidentes de segurança",
                        "checks": [
                            "incident_response_plan",
                            "incident_reporting",
                            "incident_analysis",
                            "lessons_learned"
                        ],
                        "weight": 0.15
                    },
                    "business_continuity": {
                        "title": "Continuidade de Negócio",
                        "description": "Garantir continuidade de negócio",
                        "checks": [
                            "business_impact_analysis",
                            "disaster_recovery_plan",
                            "backup_procedures",
                            "testing_procedures"
                        ],
                        "weight": 0.1
                    }
                }
            },
            "nist": {
                "name": "NIST Cybersecurity Framework",
                "description": "Framework de cibersegurança do NIST",
                "requirements": {
                    "identify": {
                        "title": "Identificar",
                        "description": "Identificar ativos e riscos",
                        "checks": [
                            "asset_inventory",
                            "business_environment",
                            "governance",
                            "risk_assessment"
                        ],
                        "weight": 0.2
                    },
                    "protect": {
                        "title": "Proteger",
                        "description": "Proteger ativos e infraestrutura",
                        "checks": [
                            "identity_management",
                            "access_control",
                            "awareness_training",
                            "data_security"
                        ],
                        "weight": 0.25
                    },
                    "detect": {
                        "title": "Detectar",
                        "description": "Detectar eventos de segurança",
                        "checks": [
                            "anomaly_detection",
                            "continuous_monitoring",
                            "detection_processes",
                            "event_correlation"
                        ],
                        "weight": 0.2
                    },
                    "respond": {
                        "title": "Responder",
                        "description": "Responder a incidentes",
                        "checks": [
                            "response_planning",
                            "communications",
                            "analysis",
                            "mitigation"
                        ],
                        "weight": 0.2
                    },
                    "recover": {
                        "title": "Recuperar",
                        "description": "Recuperar de incidentes",
                        "checks": [
                            "recovery_planning",
                            "improvements",
                            "communications",
                            "lessons_learned"
                        ],
                        "weight": 0.15
                    }
                }
            }
        }
    
    def analyze_compliance(self, analysis_data: Dict[str, Any], 
                          threats_data: Dict[str, Any], 
                          vulnerabilities_data: Dict[str, Any],
                          frameworks: List[ComplianceFramework] = None) -> Dict[str, Any]:
        """Analisa compliance com frameworks especificados"""
        
        if frameworks is None:
            frameworks = list(ComplianceFramework)
        
        results = {}
        
        for framework in frameworks:
            framework_name = framework.value
            framework_rules = self.compliance_rules.get(framework_name, {})
            
            if not framework_rules:
                continue
            
            framework_result = self.analyze_framework_compliance(
                analysis_data, threats_data, vulnerabilities_data, framework_rules
            )
            
            results[framework_name] = framework_result
        
        # Gera relatório de compliance
        compliance_report = self.generate_compliance_report(results)
        
        return {
            'compliance_results': results,
            'compliance_report': compliance_report,
            'overall_score': self.calculate_overall_compliance_score(results),
            'critical_gaps': self.identify_critical_gaps(results),
            'recommendations': self.generate_compliance_recommendations(results)
        }
    
    def analyze_framework_compliance(self, analysis_data: Dict[str, Any], 
                                   threats_data: Dict[str, Any], 
                                   vulnerabilities_data: Dict[str, Any],
                                   framework_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa compliance com um framework específico"""
        
        requirements = framework_rules.get('requirements', {})
        compliance_scores = {}
        total_score = 0
        total_weight = 0
        
        for req_id, req_data in requirements.items():
            req_score = self.evaluate_requirement(
                analysis_data, threats_data, vulnerabilities_data, req_data
            )
            
            weight = req_data.get('weight', 1.0)
            weighted_score = req_score * weight
            
            compliance_scores[req_id] = {
                'title': req_data.get('title', ''),
                'description': req_data.get('description', ''),
                'score': req_score,
                'weight': weight,
                'weighted_score': weighted_score,
                'status': self.get_compliance_status(req_score)
            }
            
            total_score += weighted_score
            total_weight += weight
        
        overall_score = (total_score / total_weight) if total_weight > 0 else 0
        
        return {
            'framework_name': framework_rules.get('name', ''),
            'framework_description': framework_rules.get('description', ''),
            'overall_score': overall_score,
            'compliance_status': self.get_compliance_status(overall_score),
            'requirements': compliance_scores,
            'critical_requirements': self.get_critical_requirements(compliance_scores),
            'compliant_requirements': self.get_compliant_requirements(compliance_scores)
        }
    
    def evaluate_requirement(self, analysis_data: Dict[str, Any], 
                           threats_data: Dict[str, Any], 
                           vulnerabilities_data: Dict[str, Any],
                           requirement: Dict[str, Any]) -> float:
        """Avalia uma requisição específica de compliance"""
        
        checks = requirement.get('checks', [])
        if not checks:
            return 0.0
        
        total_score = 0
        checked_items = 0
        
        for check in checks:
            score = self.evaluate_check(analysis_data, threats_data, vulnerabilities_data, check)
            total_score += score
            checked_items += 1
        
        return (total_score / checked_items) if checked_items > 0 else 0.0
    
    def evaluate_check(self, analysis_data: Dict[str, Any], 
                      threats_data: Dict[str, Any], 
                      vulnerabilities_data: Dict[str, Any],
                      check: str) -> float:
        """Avalia um check específico de compliance"""
        
        # Mapeia checks para funções de avaliação
        check_evaluators = {
            # LGPD checks
            'encryption_in_transit': self.check_encryption_in_transit,
            'encryption_at_rest': self.check_encryption_at_rest,
            'access_controls': self.check_access_controls,
            'data_classification': self.check_data_classification,
            'consent_capture': self.check_consent_capture,
            'data_portability': self.check_data_portability,
            
            # PCI DSS checks
            'firewall_configuration': self.check_firewall_configuration,
            'network_segmentation': self.check_network_segmentation,
            'pan_encryption': self.check_pan_encryption,
            'key_management': self.check_key_management,
            
            # ISO 27001 checks
            'security_policy_document': self.check_security_policy,
            'risk_assessment': self.check_risk_assessment,
            'incident_response_plan': self.check_incident_response,
            
            # NIST checks
            'asset_inventory': self.check_asset_inventory,
            'continuous_monitoring': self.check_continuous_monitoring,
            'response_planning': self.check_response_planning
        }
        
        evaluator = check_evaluators.get(check, self.check_generic)
        return evaluator(analysis_data, threats_data, vulnerabilities_data)
    
    def check_encryption_in_transit(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica se há criptografia em trânsito"""
        components = analysis_data.get('components', [])
        threats = threats_data.get('threats', [])
        
        # Verifica se há componentes de rede
        network_components = [c for c in components if 'network' in c.get('type', '').lower() or 'api' in c.get('type', '').lower()]
        
        if not network_components:
            return 0.5  # Parcial se não há componentes de rede
        
        # Verifica se há ameaças relacionadas a criptografia
        encryption_threats = [t for t in threats if 'encryption' in t.get('description', '').lower() or 'ssl' in t.get('description', '').lower()]
        
        if encryption_threats:
            return 0.8  # Alto se há menção a criptografia
        else:
            return 0.3  # Baixo se não há menção
    
    def check_encryption_at_rest(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica se há criptografia em repouso"""
        components = analysis_data.get('components', [])
        
        # Verifica se há componentes de armazenamento
        storage_components = [c for c in components if 'database' in c.get('type', '').lower() or 'storage' in c.get('type', '').lower()]
        
        if not storage_components:
            return 0.5
        
        # Verifica se há menção a criptografia de dados
        for component in storage_components:
            if 'encrypt' in component.get('description', '').lower():
                return 0.9
        
        return 0.4
    
    def check_access_controls(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica controles de acesso"""
        threats = threats_data.get('threats', [])
        
        # Verifica se há ameaças relacionadas a autenticação/autorização
        auth_threats = [t for t in threats if any(keyword in t.get('description', '').lower() 
                        for keyword in ['authentication', 'authorization', 'access', 'login', 'password'])]
        
        if auth_threats:
            return 0.7  # Alto se há controles de acesso identificados
        else:
            return 0.3  # Baixo se não há menção
    
    def check_data_classification(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica classificação de dados"""
        components = analysis_data.get('components', [])
        
        # Verifica se há menção a classificação de dados
        for component in components:
            description = component.get('description', '').lower()
            if any(keyword in description for keyword in ['personal', 'sensitive', 'confidential', 'public']):
                return 0.8
        
        return 0.2
    
    def check_consent_capture(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica captura de consentimento"""
        components = analysis_data.get('components', [])
        
        # Verifica se há componentes de interface de usuário
        ui_components = [c for c in components if 'user' in c.get('type', '').lower() or 'interface' in c.get('type', '').lower()]
        
        if ui_components:
            return 0.6  # Médio se há interface de usuário
        else:
            return 0.2
    
    def check_data_portability(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica portabilidade de dados"""
        components = analysis_data.get('components', [])
        
        # Verifica se há APIs ou serviços de dados
        api_components = [c for c in components if 'api' in c.get('type', '').lower() or 'service' in c.get('type', '').lower()]
        
        if api_components:
            return 0.7
        else:
            return 0.3
    
    def check_firewall_configuration(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica configuração de firewall"""
        components = analysis_data.get('components', [])
        
        # Verifica se há componentes de rede/firewall
        network_components = [c for c in components if any(keyword in c.get('type', '').lower() 
                            for keyword in ['network', 'firewall', 'gateway', 'router'])]
        
        if network_components:
            return 0.8
        else:
            return 0.3
    
    def check_network_segmentation(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica segmentação de rede"""
        components = analysis_data.get('components', [])
        
        # Verifica se há múltiplos componentes de rede
        network_components = [c for c in components if any(keyword in c.get('type', '').lower() 
                            for keyword in ['network', 'subnet', 'vlan', 'zone'])]
        
        if len(network_components) > 1:
            return 0.9
        elif len(network_components) == 1:
            return 0.6
        else:
            return 0.2
    
    def check_pan_encryption(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica criptografia de PAN (Primary Account Number)"""
        return self.check_encryption_at_rest(analysis_data, threats_data, vulnerabilities_data)
    
    def check_key_management(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica gestão de chaves"""
        components = analysis_data.get('components', [])
        
        # Verifica se há componentes de segurança/criptografia
        security_components = [c for c in components if any(keyword in c.get('type', '').lower() 
                            for keyword in ['security', 'crypto', 'key', 'certificate'])]
        
        if security_components:
            return 0.8
        else:
            return 0.3
    
    def check_security_policy(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica política de segurança"""
        # Assumindo que se há análise de ameaças, há alguma política
        threats = threats_data.get('threats', [])
        return 0.8 if threats else 0.2
    
    def check_risk_assessment(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica avaliação de riscos"""
        threats = threats_data.get('threats', [])
        vulnerabilities = vulnerabilities_data.get('vulnerabilities', [])
        
        if threats and vulnerabilities:
            return 0.9
        elif threats or vulnerabilities:
            return 0.6
        else:
            return 0.2
    
    def check_incident_response(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica plano de resposta a incidentes"""
        # Assumindo que se há análise de ameaças, há algum plano
        threats = threats_data.get('threats', [])
        return 0.7 if threats else 0.2
    
    def check_asset_inventory(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica inventário de ativos"""
        components = analysis_data.get('components', [])
        return min(1.0, len(components) / 5.0)  # Normaliza baseado no número de componentes
    
    def check_continuous_monitoring(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica monitoramento contínuo"""
        components = analysis_data.get('components', [])
        
        # Verifica se há componentes de monitoramento
        monitoring_components = [c for c in components if any(keyword in c.get('type', '').lower() 
                                for keyword in ['monitor', 'log', 'alert', 'sensor'])]
        
        if monitoring_components:
            return 0.9
        else:
            return 0.3
    
    def check_response_planning(self, analysis_data, threats_data, vulnerabilities_data):
        """Verifica planejamento de resposta"""
        return self.check_incident_response(analysis_data, threats_data, vulnerabilities_data)
    
    def check_generic(self, analysis_data, threats_data, vulnerabilities_data):
        """Check genérico para verificações não implementadas"""
        return 0.5  # Score neutro
    
    def get_compliance_status(self, score: float) -> str:
        """Retorna status de compliance baseado no score"""
        if score >= 0.9:
            return "Compliant"
        elif score >= 0.7:
            return "Partially Compliant"
        elif score >= 0.5:
            return "Needs Improvement"
        else:
            return "Non-Compliant"
    
    def get_critical_requirements(self, compliance_scores: Dict[str, Any]) -> List[str]:
        """Retorna requisitos críticos não atendidos"""
        critical = []
        for req_id, req_data in compliance_scores.items():
            if req_data['score'] < 0.5 and req_data['weight'] >= 0.2:
                critical.append(req_id)
        return critical
    
    def get_compliant_requirements(self, compliance_scores: Dict[str, Any]) -> List[str]:
        """Retorna requisitos em conformidade"""
        compliant = []
        for req_id, req_data in compliance_scores.items():
            if req_data['score'] >= 0.8:
                compliant.append(req_id)
        return compliant
    
    def calculate_overall_compliance_score(self, results: Dict[str, Any]) -> float:
        """Calcula score geral de compliance"""
        if not results:
            return 0.0
        
        total_score = 0
        framework_count = 0
        
        for framework_result in results.values():
            total_score += framework_result.get('overall_score', 0)
            framework_count += 1
        
        return total_score / framework_count if framework_count > 0 else 0.0
    
    def identify_critical_gaps(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identifica lacunas críticas de compliance"""
        gaps = []
        
        for framework_name, framework_result in results.items():
            requirements = framework_result.get('requirements', {})
            for req_id, req_data in requirements.items():
                if req_data['score'] < 0.5:
                    gaps.append({
                        'framework': framework_name,
                        'requirement': req_id,
                        'title': req_data['title'],
                        'score': req_data['score'],
                        'status': req_data['status']
                    })
        
        return sorted(gaps, key=lambda x: x['score'])
    
    def generate_compliance_recommendations(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Gera recomendações de compliance"""
        recommendations = []
        
        for framework_name, framework_result in results.items():
            framework_score = framework_result.get('overall_score', 0)
            
            if framework_score < 0.7:
                recommendations.append({
                    'framework': framework_name,
                    'priority': 'High' if framework_score < 0.5 else 'Medium',
                    'recommendation': f"Implementar melhorias significativas para {framework_result.get('framework_name', framework_name)}",
                    'current_score': framework_score,
                    'target_score': 0.8
                })
        
        return recommendations
    
    def generate_compliance_report(self, results: Dict[str, Any]) -> str:
        """Gera relatório de compliance em HTML"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"compliance_report_{timestamp}.html"
        filepath = os.path.join(self.reports_folder, filename)
        
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>🛡️ Relatório de Compliance - FIAP Threat Modeling AI</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .report-container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 15px;
                    padding: 30px;
                    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 40px;
                    padding-bottom: 20px;
                    border-bottom: 3px solid #667eea;
                }}
                .framework-section {{
                    margin-bottom: 40px;
                    padding: 20px;
                    border: 1px solid #ddd;
                    border-radius: 10px;
                }}
                .requirement-item {{
                    margin: 15px 0;
                    padding: 15px;
                    background: #f8f9fa;
                    border-radius: 8px;
                }}
                .score-badge {{
                    display: inline-block;
                    padding: 5px 15px;
                    border-radius: 20px;
                    color: white;
                    font-weight: bold;
                }}
                .score-excellent {{ background: #27ae60; }}
                .score-good {{ background: #f39c12; }}
                .score-fair {{ background: #e67e22; }}
                .score-poor {{ background: #e74c3c; }}
            </style>
        </head>
        <body>
            <div class="report-container">
                <div class="header">
                    <h1>🛡️ Relatório de Compliance</h1>
                    <p>FIAP Threat Modeling AI - Análise de Conformidade Regulatória</p>
                    <p>Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
                </div>
                
                {self.generate_framework_sections(results)}
                
                <div class="framework-section">
                    <h2>📊 Resumo Executivo</h2>
                    <p><strong>Score Geral de Compliance:</strong> {self.calculate_overall_compliance_score(results):.1%}</p>
                    <p><strong>Frameworks Analisados:</strong> {len(results)}</p>
                    <p><strong>Lacunas Críticas Identificadas:</strong> {len(self.identify_critical_gaps(results))}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return filepath
    
    def generate_framework_sections(self, results: Dict[str, Any]) -> str:
        """Gera seções HTML para cada framework"""
        sections = []
        
        for framework_name, framework_result in results.items():
            score = framework_result.get('overall_score', 0)
            status = framework_result.get('compliance_status', 'Unknown')
            
            score_class = 'score-excellent' if score >= 0.9 else 'score-good' if score >= 0.7 else 'score-fair' if score >= 0.5 else 'score-poor'
            
            section = f"""
            <div class="framework-section">
                <h2>{framework_result.get('framework_name', framework_name.upper())}</h2>
                <p>{framework_result.get('framework_description', '')}</p>
                <p><strong>Score:</strong> <span class="score-badge {score_class}">{score:.1%}</span></p>
                <p><strong>Status:</strong> {status}</p>
                
                <h3>Requisitos:</h3>
                {self.generate_requirements_html(framework_result.get('requirements', {}))}
            </div>
            """
            sections.append(section)
        
        return '\n'.join(sections)
    
    def generate_requirements_html(self, requirements: Dict[str, Any]) -> str:
        """Gera HTML para requisitos"""
        items = []
        
        for req_id, req_data in requirements.items():
            score = req_data.get('score', 0)
            score_class = 'score-excellent' if score >= 0.9 else 'score-good' if score >= 0.7 else 'score-fair' if score >= 0.5 else 'score-poor'
            
            item = f"""
            <div class="requirement-item">
                <h4>{req_data.get('title', req_id)}</h4>
                <p>{req_data.get('description', '')}</p>
                <p><strong>Score:</strong> <span class="score-badge {score_class}">{score:.1%}</span></p>
                <p><strong>Status:</strong> {req_data.get('status', 'Unknown')}</p>
            </div>
            """
            items.append(item)
        
        return '\n'.join(items)
