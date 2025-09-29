from typing import Dict, List, Any
import anthropic
from config import Config

class STRIDEAnalyzer:
    """Classe para análise de ameaças usando metodologia STRIDE"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.model = Config.CLAUDE_MODEL
        
        # Definições da metodologia STRIDE
        self.stride_categories = {
            "S": "Spoofing - Falsificação de identidade",
            "T": "Tampering - Modificação de dados",
            "R": "Repudiation - Negação de ação",
            "I": "Information Disclosure - Divulgação de informações",
            "D": "Denial of Service - Negação de serviço",
            "E": "Elevation of Privilege - Elevação de privilégios"
        }
    
    def analyze_threats(self, architecture_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa ameaças baseado na arquitetura identificada"""
        
        prompt = f"""
        Analise a seguinte arquitetura de software e identifique ameaças usando a metodologia STRIDE:
        
        ARQUITETURA:
        {architecture_data}
        
        Para cada componente identificado, analise as seguintes categorias de ameaças:
        
        S - SPOOFING (Falsificação de identidade):
        - Autenticação inadequada
        - Impersonação de usuários ou serviços
        - Certificados inválidos
        
        T - TAMPERING (Modificação de dados):
        - Integridade de dados comprometida
        - Modificação não autorizada
        - Injeção de código malicioso
        
        R - REPUDIATION (Negação de ação):
        - Falta de logs de auditoria
        - Ausência de assinatura digital
        - Logs insuficientes para rastreamento
        
        I - INFORMATION DISCLOSURE (Divulgação de informações):
        - Exposição de dados sensíveis
        - Vazamento de informações
        - Configurações inseguras
        
        D - DENIAL OF SERVICE (Negação de serviço):
        - Sobrecarga de recursos
        - Ataques de inundação
        - Falhas de disponibilidade
        
        E - ELEVATION OF PRIVILEGE (Elevação de privilégios):
        - Escalação de privilégios
        - Bypass de controles de acesso
        - Execução com privilégios elevados
        
        Retorne a análise em formato JSON estruturado:
        {{
            "threats": [
                {{
                    "id": "threat_id",
                    "category": "S|T|R|I|D|E",
                    "component": "nome_do_componente",
                    "title": "título_da_ameaça",
                    "description": "descrição_detalhada",
                    "likelihood": "Low|Medium|High|Critical",
                    "impact": "Low|Medium|High|Critical",
                    "risk_level": "Low|Medium|High|Critical",
                    "attack_vectors": ["vetores_de_ataque"],
                    "affected_data": ["dados_afetados"],
                    "prerequisites": ["pré_condições"]
                }}
            ],
            "summary": {{
                "total_threats": 0,
                "critical_risks": 0,
                "high_risks": 0,
                "medium_risks": 0,
                "low_risks": 0
            }}
        }}
        """
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=Config.MAX_TOKENS,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            return self._parse_threat_analysis(response.content[0].text)
            
        except Exception as e:
            return {
                "error": f"Erro na análise de ameaças: {str(e)}",
                "threats": [],
                "summary": {"total_threats": 0, "critical_risks": 0, "high_risks": 0, "medium_risks": 0, "low_risks": 0}
            }
    
    def _parse_threat_analysis(self, response_text: str) -> Dict[str, Any]:
        """Processa resposta da análise de ameaças"""
        import json
        import re
        
        # Tenta extrair JSON da resposta
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group())
                # Calcula estatísticas se não estiverem presentes
                if "summary" not in result:
                    result["summary"] = self._calculate_summary(result.get("threats", []))
                return result
            except json.JSONDecodeError:
                pass
        
        # Se não conseguir extrair JSON, retorna estrutura básica
        return {
            "threats": [],
            "summary": {"total_threats": 0, "critical_risks": 0, "high_risks": 0, "medium_risks": 0, "low_risks": 0},
            "raw_response": response_text
        }
    
    def _calculate_summary(self, threats: List[Dict]) -> Dict[str, int]:
        """Calcula resumo das ameaças identificadas"""
        summary = {
            "total_threats": len(threats),
            "critical_risks": 0,
            "high_risks": 0,
            "medium_risks": 0,
            "low_risks": 0
        }
        
        for threat in threats:
            risk_level = threat.get("risk_level", "Low").lower()
            if risk_level == "critical":
                summary["critical_risks"] += 1
            elif risk_level == "high":
                summary["high_risks"] += 1
            elif risk_level == "medium":
                summary["medium_risks"] += 1
            else:
                summary["low_risks"] += 1
        
        return summary
