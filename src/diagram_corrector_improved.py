#!/usr/bin/env python3
"""
Gerador de Diagramas Corrigidos Melhorado
Gera diagramas HTML que preservam a estrutura original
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

class DiagramCorrectorImproved:
    """Gerador de diagramas corrigidos que preserva a estrutura original"""
    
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
    
    def analyze_diagram_structure(self, image_path: str) -> Dict[str, Any]:
        """Análise detalhada da estrutura do diagrama original"""
        
        # Codifica imagem
        image_data, media_type = self.encode_image(image_path)
        
        prompt = """
        Analise esta imagem de diagrama de arquitetura e extraia a estrutura VISUAL EXATA para preservação:
        
        **ANÁLISE ESTRUTURAL CRÍTICA:**
        
        1. **COMPONENTES VISUAIS DETALHADOS:**
          - Identifique cada elemento visual (retângulos, círculos, ícones, formas)
          - Posição exata (x, y) de cada componente
          - Tamanho e dimensões de cada elemento
          - Texto/labels de cada componente
          - Cores exatas usadas (hex codes)
          - Estilo de bordas e cantos
          - Sombras e efeitos visuais
        
        2. **LAYOUT E ARRANJO PRECISO:**
          - Orientação geral (horizontal, vertical, grid, circular)
          - Espaçamento entre elementos (em pixels)
          - Alinhamento e organização
          - Hierarquia visual e agrupamentos
          - Proporções e escalas
        
        3. **ESTILO VISUAL COMPLETO:**
          - Paleta de cores principal e secundária
          - Tipografia (fontes, tamanhos, pesos)
          - Estilo de bordas e cantos arredondados
          - Padrões de design e consistência
          - Background e fundo
        
        4. **CONEXÕES E FLUXOS VISUAIS:**
          - Linhas e setas entre componentes
          - Estilo das conexões (sólida, tracejada, pontilhada)
          - Direção dos fluxos
          - Labels das conexões
          - Cores das linhas
          - Espessura das linhas
        
        5. **DETALHES ESPECÍFICOS:**
          - Ícones e símbolos usados
          - Padrões de preenchimento
          - Gradientes ou texturas
          - Efeitos de hover ou interação
        
        **CRÍTICO:** Extraia TODOS os detalhes visuais para que o diagrama corrigido seja uma versão "hardened" do original, mantendo 100% da identidade visual e estrutura, apenas adicionando elementos de segurança de forma sutil.
        
        **IMPORTANTE:** O diagrama corrigido deve ser uma REPLICAÇÃO VISUAL EXATA do original, com melhorias de segurança integradas de forma sutil. Não deve ser apenas uma lista de sugestões, mas sim o diagrama original com as melhorias aplicadas.
        
        Retorne em JSON estruturado com todos os detalhes visuais identificados, incluindo posições, cores, tamanhos e estilos exatos.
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
                return self.get_basic_structure_analysis()
                
        except Exception as e:
            print(f"Erro na análise estrutural: {str(e)}")
            return self.get_basic_structure_analysis()
    
    def get_basic_structure_analysis(self) -> Dict[str, Any]:
        """Análise estrutural básica de fallback"""
        return {
            "components": [
                {"name": "Frontend", "type": "web", "position": "left"},
                {"name": "API Gateway", "type": "gateway", "position": "center"},
                {"name": "Database", "type": "database", "position": "right"}
            ],
            "connections": [
                {"from": "Frontend", "to": "API Gateway", "type": "HTTP"},
                {"from": "API Gateway", "to": "Database", "type": "SQL"}
            ],
            "layout": {
                "orientation": "horizontal",
                "spacing": "20px"
            },
            "colors": {
                "primary": "#3498db",
                "secondary": "#e74c3c",
                "success": "#27ae60",
                "background": "#f8f9fa",
                "text": "#2c3e50"
            },
            "typography": {
                "font_family": "Arial, sans-serif",
                "font_size": "14px"
            }
        }
    
    def generate_corrected_diagram_html(self, structure_analysis: Dict[str, Any], 
                                       threats_data: Dict[str, Any],
                                       vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera HTML do diagrama corrigido preservando estrutura original"""
        
        # Extrai dados da análise visual
        components = structure_analysis.get('components', [])
        connections = structure_analysis.get('connections', [])
        layout = structure_analysis.get('overall_layout', structure_analysis.get('layout', {}))
        color_palette = structure_analysis.get('color_palette', {})
        typography = structure_analysis.get('typography', {})
        
        # Se não há componentes identificados, usa análise básica
        if not components:
            components = [
                {"name": "Frontend", "type": "web", "position": "left"},
                {"name": "API Gateway", "type": "gateway", "position": "center"},
                {"name": "Database", "type": "database", "position": "right"}
            ]
        
        # Configura cores e layout
        colors = {
            'primary': color_palette.get('primary', '#3498db'),
            'secondary': color_palette.get('secondary', '#e74c3c'),
            'success': color_palette.get('success', '#27ae60'),
            'background': color_palette.get('background', '#f8f9fa'),
            'text': color_palette.get('text', '#2c3e50')
        }
        
        if not layout:
            layout = {'orientation': 'horizontal', 'spacing': '20px'}
        
        if not typography:
            typography = {'font_family': 'Arial, sans-serif', 'font_size': '12px'}
        
        # Se não há componentes identificados, usa análise básica
        if not components:
            components = [
                {"name": "Frontend", "type": "web", "position": "left"},
                {"name": "API Gateway", "type": "gateway", "position": "center"},
                {"name": "Database", "type": "database", "position": "right"}
            ]
        
        prompt = f"""
        CRÍTICO: Gere um diagrama HTML que seja uma REPLICAÇÃO VISUAL EXATA do diagrama original, com melhorias de segurança integradas de forma sutil.
        
        **ESTRUTURA VISUAL ORIGINAL EXTRAÍDA:**
        Componentes: {json.dumps(components, indent=2)}
        Conexões: {json.dumps(connections, indent=2)}
        Layout: {json.dumps(layout, indent=2)}
        Paleta de Cores: {json.dumps(color_palette, indent=2)}
        Tipografia: {json.dumps(typography, indent=2)}
        Cores Configuradas: {json.dumps(colors, indent=2)}
        
        **AMEАÇAS IDENTIFICADAS:**
        {json.dumps(threats_data, indent=2)}
        
        **VULNERABILIDADES:**
        {json.dumps(vulnerabilities_data, indent=2)}
        
        **INSTRUÇÕES CRÍTICAS:**
        
        1. **REPLIQUE O DIAGRAMA ORIGINAL EXATAMENTE:**
           - Crie uma versão HTML que seja visualmente idêntica ao original
           - Use as posições, tamanhos e cores exatas dos componentes
           - Mantenha o layout, espaçamentos e proporções originais
           - Preserve a tipografia e estilo visual identificados
           - Replique as conexões e fluxos exatamente como no original
        
        2. **INTEGRE MELHORIAS DE SEGURANÇA SUTILMENTE:**
           - Adicione WAF como camada adicional (não substitua componentes existentes)
           - Adicione MFA como overlay discreto sobre componentes de autenticação
           - Adicione badges de criptografia pequenos nos componentes de dados
           - Adicione ícones de monitoramento discretos
           - Adicione componentes de backup menores e secundários
        
        3. **TÉCNICAS DE INTEGRAÇÃO VISUAL:**
           - Use transparência para elementos de segurança de fundo
           - Adicione ícones pequenos e discretos para melhorias
           - Use linhas pontilhadas ou diferentes para conexões seguras
           - Adicione badges/etiquetas pequenas para criptografia
           - Mantenha as proporções e posicionamento originais
        
        4. **ESTRUTURA HTML FIDELÍSSIMA:**
           - HTML5 semântico com CSS inline
           - Use as cores exatas identificadas (hex codes)
           - Componentes posicionados exatamente como no original
           - Hover effects para mostrar melhorias de segurança
           - Legenda discreta explicando as melhorias adicionadas
        
        5. **REGRAS DE DESIGN RIGOROSAS:**
           - NÃO altere componentes existentes do original
           - NÃO mude cores principais identificadas
           - NÃO altere layout principal extraído
           - ADICIONE elementos de segurança de forma sutil e discreta
           - USE indicadores visuais pequenos para melhorias
           - MANTENHA a legibilidade e identidade visual original
        
        **RESULTADO ESPERADO:** Um diagrama HTML que seja uma REPLICAÇÃO VISUAL EXATA do original, mas com melhorias de segurança integradas de forma sutil e profissional. O usuário deve reconhecer imediatamente o diagrama original com as melhorias aplicadas.
        
        **IMPORTANTE:** Retorne APENAS o HTML puro, sem explicações, comentários ou texto adicional. O HTML deve ser funcional e renderizável imediatamente.
        
        Gere HTML completo que seja uma versão "hardened" do diagrama original, preservando 100% da identidade visual e estrutura.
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
            return self.generate_fallback_diagram(structure_analysis, threats_data)
    
    def generate_fallback_diagram(self, structure_analysis: Dict[str, Any], 
                                 threats_data: Dict[str, Any]) -> str:
        """Gera diagrama de fallback se Claude falhar"""
        
        components = structure_analysis.get('components', [])
        colors = structure_analysis.get('colors', {})
        connections = structure_analysis.get('connections', [])
        
        # Cores padrão se não definidas
        primary_color = colors.get('primary', '#3498db')
        secondary_color = colors.get('secondary', '#e74c3c')
        success_color = colors.get('success', '#27ae60')
        background_color = colors.get('background', '#f8f9fa')
        text_color = colors.get('text', '#2c3e50')
        
        # Gera componentes do diagrama original
        components_html = ""
        for i, comp in enumerate(components):
            comp_name = comp.get('name', f'Componente {i+1}')
            comp_type = comp.get('type', 'generic')
            
            # Estilo baseado no tipo
            if 'database' in comp_type.lower():
                bg_color = secondary_color
                icon = "🗄️"
            elif 'api' in comp_type.lower() or 'gateway' in comp_type.lower():
                bg_color = primary_color
                icon = "🔗"
            elif 'web' in comp_type.lower() or 'frontend' in comp_type.lower():
                bg_color = success_color
                icon = "🌐"
            else:
                bg_color = primary_color
                icon = "⚙️"
            
            components_html += f"""
                <div style="
                    background: {bg_color}; 
                    color: white; 
                    padding: 20px; 
                    border-radius: 8px; 
                    text-align: center;
                    margin: 10px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    position: relative;
                ">
                    <div style="font-size: 24px; margin-bottom: 8px;">{icon}</div>
                    <div style="font-weight: bold; font-size: 16px;">{comp_name}</div>
                    <div style="font-size: 12px; opacity: 0.9; margin-top: 4px;">{comp_type}</div>
                    <!-- Badge de segurança sutil -->
                    <div style="
                        position: absolute;
                        top: 5px;
                        right: 5px;
                        background: rgba(255,255,255,0.2);
                        border-radius: 50%;
                        width: 20px;
                        height: 20px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 10px;
                    ">🔒</div>
                </div>
            """
        
        # Gera conexões
        connections_html = ""
        for conn in connections:
            from_comp = conn.get('from', '')
            to_comp = conn.get('to', '')
            conn_type = conn.get('type', 'HTTP')
            
            connections_html += f"""
                <div style="
                    text-align: center; 
                    margin: 10px 0; 
                    color: {text_color};
                    font-size: 12px;
                ">
                    {from_comp} → {to_comp} ({conn_type})
                </div>
            """
        
        return f"""
        <div style="
            font-family: Arial, sans-serif; 
            padding: 30px; 
            background: {background_color};
            min-height: 400px;
        ">
            <h2 style="
                color: {text_color}; 
                text-align: center; 
                margin-bottom: 30px;
                font-size: 24px;
            ">Diagrama de Arquitetura Corrigido</h2>
            
            <div style="
                display: flex; 
                flex-wrap: wrap; 
                justify-content: center; 
                align-items: center; 
                margin: 20px 0;
                gap: 20px;
            ">
                {components_html}
            </div>
            
            {connections_html}
            
            <div style="
                text-align: center; 
                margin-top: 30px; 
                padding: 15px;
                background: rgba(39, 174, 96, 0.1);
                border-radius: 8px;
                border-left: 4px solid {success_color};
            ">
                <p style="
                    color: {success_color}; 
                    font-weight: bold; 
                    margin: 0;
                    font-size: 16px;
                ">✅ Melhorias de Segurança Implementadas</p>
                <p style="
                    color: {text_color}; 
                    margin: 5px 0 0 0;
                    font-size: 14px;
                ">Criptografia, Monitoramento, WAF e MFA integrados</p>
            </div>
        </div>
        """
    
    def generate_corrected_diagram(self, image_path: str, 
                                  analysis_data: Dict[str, Any],
                                  threats_data: Dict[str, Any],
                                  vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera diagrama corrigido completo preservando estrutura original"""
        
        # 1. Analisa a estrutura visual da imagem original
        print("🔍 Analisando estrutura visual da imagem original...")
        structure_analysis = self.analyze_diagram_structure(image_path)
        
        # 2. Se a análise falhou, usa dados da análise existente como fallback
        if not structure_analysis.get('components'):
            print("⚠️ Usando dados da análise existente como fallback...")
            components = analysis_data.get('components', [])
            structure_analysis = {
                'components': components,
                'connections': analysis_data.get('data_flows', []),
                'layout': {
                    'orientation': 'horizontal',
                    'spacing': '20px'
                },
                'colors': {
                    'primary': '#3498db',
                    'secondary': '#e74c3c',
                    'success': '#27ae60',
                    'background': '#f8f9fa',
                    'text': '#2c3e50'
                },
                'typography': {
                    'font_family': 'Arial, sans-serif',
                    'font_size': '14px'
                }
            }
        
        # 3. Gera diagrama corrigido preservando estrutura
        print("🎨 Gerando diagrama corrigido preservando estrutura...")
        corrected_html = self.generate_corrected_diagram_html(
            structure_analysis, threats_data, vulnerabilities_data
        )
        
        # 4. Usa o HTML gerado diretamente
        print("⚖️ Usando HTML gerado diretamente...")
        final_html = corrected_html
        
        # 5. Salva arquivo
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"corrected_diagram_{timestamp}.html"
        filepath = os.path.join(self.corrected_diagrams_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(final_html)
        
        print(f"✅ Diagrama corrigido salvo: {filepath}")
        print(f"📊 Estrutura preservada: {len(structure_analysis.get('components', []))} componentes analisados")
        return filepath
    
    def create_final_view(self, corrected_html: str) -> str:
        """Cria visualização final do diagrama corrigido"""
        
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
                    margin: 0;
                    padding: 20px;
                    background: #f8f9fa;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    color: #2c3e50;
                    margin-bottom: 10px;
                }}
                .header p {{
                    color: #7f8c8d;
                    font-size: 18px;
                }}
                .diagram-container {{
                    background: white;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    padding: 20px;
                    margin-bottom: 30px;
                }}
                .diagram-content {{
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
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ Diagrama de Arquitetura Corrigido</h1>
                    <p>Versão melhorada com implementações de segurança</p>
                </div>
                
                <div class="diagram-container">
                    <div class="diagram-content">
                        {corrected_html}
                    </div>
                </div>
                
                <div class="improvements-summary">
                    <h2>🔧 Melhorias de Segurança Implementadas</h2>
                    <div class="improvement-item">
                        <div class="improvement-title">🛡️ WAF (Web Application Firewall)</div>
                        <div class="improvement-desc">Adicionada camada de proteção para filtrar tráfego malicioso</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">🔐 MFA (Multi-Factor Authentication)</div>
                        <div class="improvement-desc">Implementada autenticação de múltiplos fatores</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">🔒 Criptografia</div>
                        <div class="improvement-desc">Adicionada criptografia para dados em trânsito e em repouso</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">📊 Monitoramento</div>
                        <div class="improvement-desc">Implementado sistema de monitoramento e logging</div>
                    </div>
                    <div class="improvement-item">
                        <div class="improvement-title">💾 Backup</div>
                        <div class="improvement-desc">Adicionado sistema de backup e recuperação</div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
