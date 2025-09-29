#!/usr/bin/env python3
"""
Analisador de Funcionalidade do Sistema
Usa Claude AI para analisar e descrever o que o sistema do diagrama faz
"""

import base64
import json
import os
from typing import Dict, Any, List, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

from config import Config

class SystemAnalyzer:
    """Analisador de funcionalidade do sistema usando Claude AI"""
    
    def __init__(self):
        self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
    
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
    
    def analyze_system_functionality(self, image_path: str, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analisa a funcionalidade do sistema baseado no diagrama e componentes"""
        
        # Codifica imagem
        image_data, media_type = self.encode_image(image_path)
        
        # Prepara dados dos componentes para análise
        components_text = self._format_components_for_analysis(components)
        
        prompt = f"""
        Analise este diagrama de arquitetura de sistema e forneça uma descrição detalhada e abrangente do que o sistema realmente faz:

        **COMPONENTES IDENTIFICADOS:**
        {components_text}

        **ANÁLISE DETALHADA REQUERIDA:**

        Forneça uma descrição completa e detalhada que explique:

        1. **O QUE O SISTEMA FAZ (Propósito Real):**
           - Descreva em detalhes qual é a funcionalidade principal do sistema
           - Que tipo de aplicação/serviço é e para que serve
           - Que problema de negócio ele resolve
           - Qual o valor que ele entrega aos usuários

        2. **COMO O SISTEMA FUNCIONA (Arquitetura e Fluxo):**
           - Explique o tipo de arquitetura (monolítica, microserviços, etc.)
           - Descreva como os dados e requisições fluem pelo sistema
           - Identifique os padrões arquiteturais utilizados
           - Explique a responsabilidade de cada componente principal

        3. **DOMÍNIO DE NEGÓCIO E CONTEXTO:**
           - Em que área/indústria o sistema atua
           - Que tipo de usuários finais utiliza o sistema
           - Qual o contexto de uso e cenários típicos
           - Que tipo de dados/operações o sistema processa

        4. **FUNCIONALIDADES PRINCIPAIS:**
           - Liste as principais funcionalidades que o sistema oferece
           - Explique os processos de negócio que ele automatiza
           - Descreva as capacidades técnicas principais

        **INSTRUÇÕES:**
        - Seja detalhado e específico sobre o que o sistema realmente faz
        - Use linguagem clara mas técnica quando necessário
        - Foque no valor de negócio e funcionalidade real
        - Evite generalizações vagas
        - Explique o contexto e propósito de forma abrangente

        Retorne em formato JSON com uma única seção principal:
        - system_description: Uma descrição completa e detalhada do sistema, incluindo propósito, funcionalidades, arquitetura, domínio de negócio e como ele funciona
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
                return self._generate_fallback_analysis(components)
                
        except Exception as e:
            print(f"Erro na análise de funcionalidade: {str(e)}")
            return self._generate_fallback_analysis(components)
    
    def _format_components_for_analysis(self, components: List[Dict[str, Any]]) -> str:
        """Formata componentes para análise do Claude"""
        if not components:
            return "Nenhum componente identificado"
        
        formatted = []
        for i, component in enumerate(components, 1):
            comp_info = f"{i}. {component.get('name', 'Componente Desconhecido')}"
            comp_info += f" ({component.get('type', 'tipo não identificado')})"
            if 'description' in component:
                comp_info += f" - {component['description']}"
            formatted.append(comp_info)
        
        return "\n".join(formatted)
    
    def _generate_fallback_analysis(self, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Gera análise de fallback baseada nos componentes"""
        
        # Análise básica baseada nos tipos de componentes
        component_types = [comp.get('type', '').lower() for comp in components]
        component_names = [comp.get('name', '') for comp in components]
        
        # Determinar tipo de sistema baseado nos componentes
        if any('database' in t or 'db' in t for t in component_types):
            if any('web' in t or 'api' in t for t in component_types):
                system_description = "Sistema web com persistência de dados que permite gerenciamento e consulta de informações através de interface web e APIs. O sistema processa requisições de usuários, consulta dados armazenados e retorna respostas formatadas."
            else:
                system_description = "Sistema de gerenciamento de dados focado no armazenamento, processamento e análise de informações. Fornece capacidades de persistência e consulta de dados para aplicações e usuários."
        elif any('api' in t or 'gateway' in t for t in component_types):
            system_description = "Sistema de APIs e integração que atua como intermediário entre diferentes serviços e aplicações. Gerencia autenticação, roteamento de requisições e orquestração de serviços, permitindo comunicação padronizada entre sistemas heterogêneos."
        elif any('user' in t or 'client' in t for t in component_types):
            system_description = "Sistema cliente-servidor que fornece interface para usuários finais acessarem funcionalidades e dados. Processa interações do usuário, valida entradas e retorna respostas apropriadas através de interface gráfica ou web."
        else:
            system_description = "Sistema de processamento e análise que executa operações computacionais sobre dados de entrada. Transforma, analisa e processa informações para gerar resultados úteis para usuários ou outros sistemas."
        
        return {
            "system_description": system_description
        }
    
    def generate_system_summary(self, functionality_analysis: Dict[str, Any]) -> str:
        """Gera resumo executivo da funcionalidade do sistema"""
        
        summary_parts = []
        
        # Propósito do sistema
        if 'system_purpose' in functionality_analysis:
            summary_parts.append(f"**Propósito:** {functionality_analysis['system_purpose']}")
        
        # Tipo de arquitetura
        if 'architecture_type' in functionality_analysis:
            summary_parts.append(f"**Arquitetura:** {functionality_analysis['architecture_type']}")
        
        # Domínio de negócio
        if 'business_domain' in functionality_analysis:
            summary_parts.append(f"**Domínio:** {functionality_analysis['business_domain']}")
        
        # Fluxo de dados
        if 'data_flow' in functionality_analysis:
            summary_parts.append(f"**Fluxo:** {functionality_analysis['data_flow']}")
        
        # Valor de negócio
        if 'business_value' in functionality_analysis:
            summary_parts.append(f"**Valor:** {functionality_analysis['business_value']}")
        
        return "\n\n".join(summary_parts)
    
    def generate_detailed_analysis(self, functionality_analysis: Dict[str, Any]) -> str:
        """Gera análise detalhada da funcionalidade"""
        
        analysis_parts = []
        
        # Seção 1: Visão Geral
        analysis_parts.append("## 📋 VISÃO GERAL DO SISTEMA")
        analysis_parts.append("")
        
        if 'system_purpose' in functionality_analysis:
            analysis_parts.append(f"**Propósito Principal:** {functionality_analysis['system_purpose']}")
        
        if 'architecture_type' in functionality_analysis:
            analysis_parts.append(f"**Tipo de Arquitetura:** {functionality_analysis['architecture_type']}")
        
        if 'business_domain' in functionality_analysis:
            analysis_parts.append(f"**Domínio de Negócio:** {functionality_analysis['business_domain']}")
        
        analysis_parts.append("")
        
        # Seção 2: Fluxo de Dados
        if 'data_flow' in functionality_analysis:
            analysis_parts.append("## 🔄 FLUXO DE DADOS")
            analysis_parts.append("")
            analysis_parts.append(functionality_analysis['data_flow'])
            analysis_parts.append("")
        
        # Seção 3: Funções dos Componentes
        if 'component_functions' in functionality_analysis:
            analysis_parts.append("## ⚙️ FUNÇÕES DOS COMPONENTES")
            analysis_parts.append("")
            
            for component, function in functionality_analysis['component_functions'].items():
                analysis_parts.append(f"**{component}:** {function}")
            
            analysis_parts.append("")
        
        # Seção 4: Processos Principais
        if 'key_processes' in functionality_analysis:
            analysis_parts.append("## 🔧 PROCESSOS PRINCIPAIS")
            analysis_parts.append("")
            
            for i, process in enumerate(functionality_analysis['key_processes'], 1):
                analysis_parts.append(f"{i}. {process}")
            
            analysis_parts.append("")
        
        # Seção 5: Usuários
        if 'user_types' in functionality_analysis:
            analysis_parts.append("## 👥 TIPOS DE USUÁRIOS")
            analysis_parts.append("")
            
            for user_type in functionality_analysis['user_types']:
                analysis_parts.append(f"• {user_type}")
            
            analysis_parts.append("")
        
        # Seção 6: Valor de Negócio
        if 'business_value' in functionality_analysis:
            analysis_parts.append("## 💼 VALOR DE NEGÓCIO")
            analysis_parts.append("")
            analysis_parts.append(functionality_analysis['business_value'])
            analysis_parts.append("")
        
        return "\n".join(analysis_parts)

def main():
    """Teste do analisador de funcionalidade"""
    analyzer = SystemAnalyzer()
    
    # Dados de exemplo
    components = [
        {"name": "Usuário Web", "type": "user", "description": "Interface web para usuários finais"},
        {"name": "API Gateway", "type": "api", "description": "Gateway de APIs e roteamento"},
        {"name": "Servidor de Aplicação", "type": "web_server", "description": "Servidor principal da aplicação"},
        {"name": "Banco de Dados", "type": "database", "description": "Armazenamento persistente de dados"}
    ]
    
    print("🧠 TESTE DO ANALISADOR DE FUNCIONALIDADE")
    print("=" * 50)
    
    # Simular análise (sem imagem real)
    functionality_analysis = analyzer._generate_fallback_analysis(components)
    
    print("📊 Análise de Funcionalidade:")
    print(json.dumps(functionality_analysis, indent=2, ensure_ascii=False))
    
    print("\n📝 Resumo Executivo:")
    summary = analyzer.generate_system_summary(functionality_analysis)
    print(summary)
    
    print("\n📋 Análise Detalhada:")
    detailed = analyzer.generate_detailed_analysis(functionality_analysis)
    print(detailed)

if __name__ == "__main__":
    main()
