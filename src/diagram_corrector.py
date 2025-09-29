#!/usr/bin/env python3
"""
Gerador de Diagramas Corrigidos usando Claude AI
Gera diagramas HTML/CSS corrigidos baseados na análise de segurança
"""

import os
import base64
import json
from typing import Dict, List, Any, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

from config import Config

class DiagramCorrector:
    """Gerador de diagramas corrigidos usando Claude AI"""
    
    def __init__(self):
        self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.corrected_diagrams_folder = "corrected_diagrams"
        os.makedirs(self.corrected_diagrams_folder, exist_ok=True)
    
    def encode_image(self, image_path: str) -> tuple[str, str]:
        """Codifica imagem em base64 para envio à API"""
        import mimetypes
        
        # Detecta o tipo de mídia
        mime_type, _ = mimetypes.guess_type(image_path)
        if mime_type is None:
            mime_type = 'image/jpeg'  # fallback
        
        with open(image_path, "rb") as image_file:
            encoded_data = base64.b64encode(image_file.read()).decode('utf-8')
            return encoded_data, mime_type
    
    def analyze_diagram_identity(self, image_path: str) -> Dict[str, Any]:
        """Análise detalhada da identidade visual do diagrama"""
        
        # Codifica imagem
        image_data, media_type = self.encode_image(image_path)
        
        prompt = """
        Analise esta imagem de diagrama de arquitetura e extraia TODOS os detalhes visuais para preservação exata:
        
        **IDENTIDADE VISUAL COMPLETA:**
        
        1. **CORES PRECISAS:**
           - Cores principais (hex codes exatos)
           - Cores secundárias
           - Cores de fundo
           - Cores de texto
           - Gradientes e transparências
        
        2. **TIPOGRAFIA:**
           - Família de fontes
           - Tamanhos de texto
           - Pesos (bold, normal, light)
           - Cores de texto
           - Alinhamento
        
        3. **LAYOUT E ESTRUTURA:**
           - Orientação geral (horizontal/vertical)
           - Sistema de grid
           - Espaçamentos entre elementos
           - Margens e padding
           - Proporções e dimensões
        
        4. **COMPONENTES VISUAIS:**
           - Estilo de retângulos/caixas
           - Bordas (espessura, estilo, cor)
           - Cantos (arredondados, quadrados)
           - Sombras e efeitos
           - Ícones e símbolos usados
        
        5. **CONEXÕES E LINHAS:**
           - Estilo de linhas (sólida, tracejada, pontilhada)
           - Espessura das linhas
           - Cores das conexões
           - Estilo de setas
           - Direção dos fluxos
        
        6. **BACKGROUND E AMBIENTE:**
           - Cor de fundo
           - Gradientes
           - Texturas
           - Bordas do container
        
        7. **HIERARQUIA VISUAL:**
           - Agrupamentos
           - Níveis de importância
           - Destaques e ênfases
           - Organização espacial
        
        **IMPORTANTE:** Seja extremamente específico. Cada detalhe visual deve ser capturado para reprodução exata.
        
        Retorne em JSON com estrutura detalhada para cada categoria.
        """
        
        try:
            response = self.client.messages.create(
                model=Config.CLAUDE_MODEL,
                max_tokens=6000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_data
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            # Extrai JSON da resposta
            content = response.content[0].text
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = content[json_start:json_end]
                return json.loads(json_str)
            else:
                # Fallback com análise básica
                return self.get_basic_visual_analysis()
                
        except Exception as e:
            print(f"Erro na análise de identidade: {str(e)}")
            return self.get_basic_visual_analysis()
    
    def get_basic_visual_analysis(self) -> Dict[str, Any]:
        """Análise visual básica de fallback"""
        return {
            "colors": {
                "primary": "#3498db",
                "secondary": "#e74c3c", 
                "success": "#27ae60",
                "background": "#f8f9fa",
                "text": "#2c3e50"
            },
            "typography": {
                "font_family": "Arial, sans-serif",
                "font_size": "14px",
                "font_weight": "normal"
            },
            "layout": {
                "orientation": "horizontal",
                "spacing": "20px",
                "padding": "15px"
            },
            "components": {
                "border_radius": "8px",
                "border_width": "2px",
                "box_shadow": "0 2px 4px rgba(0,0,0,0.1)"
            },
            "connections": {
                "line_style": "solid",
                "line_width": "2px",
                "line_color": "#2c3e50"
            }
        }
    
    def analyze_diagram_style(self, image_path: str) -> Dict[str, Any]:
        """Analisa o estilo e layout do diagrama original"""
        
        # Codifica imagem
        image_data, media_type = self.encode_image(image_path)
        
        prompt = """
        Analise esta imagem de diagrama de arquitetura e identifique EXATAMENTE:
        
        1. **IDENTIDADE VISUAL (CRÍTICO - PRESERVAR):**
           - Cores EXATAS usadas (hex codes)
           - Estilo de ícones (AWS, Azure, genérico, etc.)
           - Formato dos retângulos/caixas (bordas, cantos, sombras)
           - Padrão de layout (grid, hierárquico, fluxo)
           - Tipografia (fontes, tamanhos, pesos)
           - Espaçamentos e proporções
           - Estilo de conexões (linhas, setas, estilos)
           - Background e gradientes
        
        2. **COMPONENTES DETALHADOS:**
           - Nome exato de cada componente
           - Posição precisa (coordenadas relativas)
           - Tamanho e forma de cada elemento
           - Texto e labels exatos
           - Hierarquia visual (agrupamentos, níveis)
           - Conexões entre componentes (direção, estilo)
        
        3. **PROBLEMAS DE SEGURANÇA:**
           - Conexões diretas inseguras
           - Falta de autenticação/autorização
           - Ausência de criptografia
           - Falta de monitoramento
           - Ausência de controles de acesso
        
        4. **MELHORIAS ESPECÍFICAS:**
           - Onde adicionar cada controle de segurança
           - Como integrar sem quebrar o layout
           - Componentes de rede a implementar
           - Serviços de monitoramento
           - Políticas de backup
        
        IMPORTANTE: Preserve 100% da identidade visual original. 
        As correções devem ser integradas de forma que pareçam parte do design original.
        
        Retorne em formato JSON estruturado com detalhes precisos.
        """
        
        try:
            response = self.client.messages.create(
                model=Config.CLAUDE_MODEL,
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_data
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            # Extrai JSON da resposta
            content = response.content[0].text
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = content[json_start:json_end]
                return json.loads(json_str)
            else:
                # Fallback se não conseguir extrair JSON
                return {
                    "style": {"colors": ["#3498db", "#e74c3c", "#2ecc71"], "layout": "horizontal"},
                    "components": [],
                    "security_issues": ["Falta de autenticação", "Sem criptografia"],
                    "improvements": ["Adicionar WAF", "Implementar SSL/TLS"]
                }
                
        except Exception as e:
            print(f"Erro na análise do diagrama: {str(e)}")
            return {
                "style": {"colors": ["#3498db", "#e74c3c", "#2ecc71"], "layout": "horizontal"},
                "components": [],
                "security_issues": ["Erro na análise"],
                "improvements": ["Verificar configuração"]
            }
    
    def generate_corrected_diagram_html(self, original_analysis: Dict[str, Any], 
                                       threats_data: Dict[str, Any],
                                       vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera HTML do diagrama corrigido usando Claude"""
        
        # Extrai identidade visual
        visual_identity = original_analysis.get('visual_identity', {})
        colors = visual_identity.get('colors', {})
        typography = visual_identity.get('typography', {})
        layout = visual_identity.get('layout', {})
        components = visual_identity.get('components', {})
        connections = visual_identity.get('connections', {})
        
        prompt = f"""
        CRÍTICO: Gere um diagrama HTML que seja uma versão melhorada de segurança do diagrama original, preservando 100% da estrutura e identidade visual.
        
        **IDENTIDADE VISUAL EXTRAÍDA:**
        Cores: {json.dumps(colors, indent=2)}
        Tipografia: {json.dumps(typography, indent=2)}
        Layout: {json.dumps(layout, indent=2)}
        Componentes: {json.dumps(components, indent=2)}
        Conexões: {json.dumps(connections, indent=2)}
        
        **AMEАÇAS IDENTIFICADAS:**
        {json.dumps(threats_data, indent=2)}
        
        **VULNERABILIDADES:**
        {json.dumps(vulnerabilities_data, indent=2)}
        
        **INSTRUÇÕES CRÍTICAS:**
        
        1. **PRESERVE A ESTRUTURA ORIGINAL:**
           - Mantenha todos os componentes originais
           - Preserve posicionamento e layout
           - Use as mesmas cores e estilos
           - Mantenha proporções e espaçamentos
        
        2. **ADICIONE MELHORIAS DE SEGURANÇA:**
           - WAF como camada adicional (não substitua)
           - MFA como overlay sutil
           - Criptografia como badges pequenos
           - Monitoramento como serviços de fundo
           - Backup como componentes secundários
        
        3. **TÉCNICAS DE INTEGRAÇÃO:**
           - Use transparência para elementos de fundo
           - Adicione ícones pequenos para melhorias
           - Use linhas pontilhadas para conexões seguras
           - Adicione badges/etiquetas para criptografia
           - Mantenha proporções originais
        
        4. **ESTRUTURA HTML:**
           - HTML5 semântico com CSS inline
           - Use as cores exatas identificadas
           - Componentes posicionados com flexbox/grid
           - Hover effects para mostrar melhorias
           - Legenda explicando apenas as mudanças
        
        5. **REGRAS DE DESIGN:**
           - NÃO altere componentes existentes
           - NÃO mude cores principais
           - NÃO altere layout principal
           - ADICIONE elementos de forma sutil
           - USE indicadores visuais para melhorias
           - MANTENHA a legibilidade original
        
        Gere HTML completo que pareça uma versão "hardened" do diagrama original, preservando 100% da identidade visual e estrutura.
        """
        
        try:
            response = self.client.messages.create(
                model=Config.CLAUDE_MODEL,
                max_tokens=8000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            return response.content[0].text
            
        except Exception as e:
            print(f"Erro na geração do diagrama: {str(e)}")
            return self.generate_fallback_diagram(original_analysis, threats_data)
    
    def generate_fallback_diagram(self, original_analysis: Dict[str, Any], 
                                 threats_data: Dict[str, Any]) -> str:
        """Gera diagrama de fallback se Claude falhar"""
        
        return f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Diagrama Corrigido - FIAP Threat Modeling AI</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 20px;
                    background: #f8f9fa;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    padding: 20px;
                }}
                .title {{
                    text-align: center;
                    color: #2c3e50;
                    margin-bottom: 30px;
                }}
                .diagram {{
                    border: 2px solid #3498db;
                    border-radius: 10px;
                    padding: 20px;
                    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                    min-height: 400px;
                }}
                .security-component {{
                    background: #e74c3c;
                    color: white;
                    padding: 10px;
                    margin: 5px;
                    border-radius: 5px;
                    display: inline-block;
                }}
                .improvement {{
                    background: #27ae60;
                    color: white;
                    padding: 10px;
                    margin: 5px;
                    border-radius: 5px;
                    display: inline-block;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="title">🔒 Diagrama Corrigido - Implementação de Segurança</div>
                <div class="diagram">
                    <h3>Componentes de Segurança Adicionados:</h3>
                    <div class="security-component">🛡️ WAF - Web Application Firewall</div>
                    <div class="security-component">🔐 MFA - Multi-Factor Authentication</div>
                    <div class="security-component">🔒 SSL/TLS Encryption</div>
                    <div class="security-component">📊 SIEM - Security Monitoring</div>
                    <div class="security-component">💾 Backup & Disaster Recovery</div>
                    <div class="security-component">🌐 Network Segmentation</div>
                    
                    <h3>Melhorias Implementadas:</h3>
                    <div class="improvement">✅ Proteção contra DDoS</div>
                    <div class="improvement">✅ Criptografia end-to-end</div>
                    <div class="improvement">✅ Monitoramento 24/7</div>
                    <div class="improvement">✅ Controle de acesso granular</div>
                    <div class="improvement">✅ Auditoria completa</div>
                    <div class="improvement">✅ Backup automatizado</div>
                </div>
            </div>
        </body>
        </html>
        """
    
    def create_comparison_view(self, original_image_path: str, 
                              corrected_html: str) -> str:
        """Cria visualização do diagrama corrigido com melhorias de segurança"""
        
        return f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Comparação de Diagramas - FIAP Threat Modeling AI</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background: #f8f9fa;
                }}
                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                    padding: 20px;
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .comparison-grid {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                .diagram-panel {{
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    overflow: hidden;
                }}
                .panel-header {{
                    padding: 15px 20px;
                    font-weight: bold;
                    font-size: 18px;
                    text-align: center;
                }}
                .original-header {{
                    background: #e74c3c;
                    color: white;
                }}
                .corrected-header {{
                    background: #27ae60;
                    color: white;
                }}
                .panel-content {{
                    padding: 20px;
                }}
                .original-image {{
                    width: 100%;
                    max-width: 100%;
                    height: auto;
                    border: 2px solid #e74c3c;
                    border-radius: 8px;
                }}
                .corrected-diagram {{
                    width: 100%;
                    min-height: 400px;
                }}
                .improvements-summary {{
                    background: white;
                    border-radius: 10px;
                    padding: 20px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }}
                .improvement-item {{
                    background: #e8f5e8;
                    border-left: 4px solid #27ae60;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 5px;
                }}
                .improvement-title {{
                    font-weight: bold;
                    color: #2e7d32;
                    margin-bottom: 5px;
                }}
                .improvement-desc {{
                    color: #555;
                    font-size: 14px;
                }}
                @media (max-width: 768px) {{
                    .comparison-grid {{
                        grid-template-columns: 1fr;
                    }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ Comparação de Diagramas de Arquitetura</h1>
                    <p>Análise de Segurança e Implementação de Melhorias</p>
                </div>
                
                <div class="comparison-grid">
                    <div class="diagram-panel">
                        <div class="panel-header original-header">
                            🔴 Diagrama Original
                        </div>
                        <div class="panel-content">
                            <img src="{original_image_src}" alt="Diagrama Original" class="original-image">
                        </div>
                    </div>
                    
                    <div class="diagram-panel">
                        <div class="panel-header corrected-header">
                            ✅ Diagrama Corrigido
                        </div>
                        <div class="panel-content">
                            <div class="corrected-diagram">
                                {corrected_html}
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="improvements-summary">
                    <h2>🔧 Melhorias Implementadas</h2>
                    <div class="improvement-item">
                        <div class="improvement-title">🛡️ Proteção de Rede</div>
                        <div class="improvement-desc">Adicionado WAF, firewall e proteção DDoS</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">🔐 Autenticação e Autorização</div>
                        <div class="improvement-desc">Implementado MFA e controle de acesso granular</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">🔒 Criptografia</div>
                        <div class="improvement-desc">SSL/TLS end-to-end e criptografia de dados em repouso</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">📊 Monitoramento</div>
                        <div class="improvement-desc">SIEM, logs centralizados e alertas em tempo real</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">💾 Backup e Recuperação</div>
                        <div class="improvement-desc">Backup automatizado e plano de disaster recovery</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">🌐 Segmentação de Rede</div>
                        <div class="improvement-desc">Isolamento de componentes e controle de tráfego</div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
    
    def generate_corrected_diagram(self, image_path: str, 
                                  analysis_data: Dict[str, Any],
                                  threats_data: Dict[str, Any],
                                  vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera diagrama corrigido completo preservando identidade visual"""
        
        # 1. Análise detalhada da identidade visual
        print("🔍 Analisando identidade visual do diagrama original...")
        visual_identity = self.analyze_diagram_identity(image_path)
        
        # 2. Análise de estilo e problemas
        print("🔍 Analisando problemas de segurança...")
        style_analysis = self.analyze_diagram_style(image_path)
        
        # 3. Combina análises
        combined_analysis = {
            "visual_identity": visual_identity,
            "style_analysis": style_analysis,
            "original_components": analysis_data.get("components", []),
            "architecture_type": analysis_data.get("architecture_type", "Unknown")
        }
        
        # 4. Gera diagrama corrigido preservando identidade
        print("🎨 Gerando diagrama corrigido preservando identidade visual...")
        corrected_html = self.generate_corrected_diagram_html(
            combined_analysis, threats_data, vulnerabilities_data
        )
        
        # 5. Cria visualização de comparação
        print("⚖️ Criando comparação visual...")
        comparison_html = self.create_comparison_view(image_path, corrected_html)
        
        # 6. Salva arquivo
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"corrected_diagram_{timestamp}.html"
        filepath = os.path.join(self.corrected_diagrams_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(comparison_html)
        
        print(f"✅ Diagrama corrigido salvo: {filepath}")
        print(f"📊 Identidade visual preservada: {len(visual_identity)} elementos analisados")
        return filepath
