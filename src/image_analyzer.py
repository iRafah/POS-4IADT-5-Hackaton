import base64
import io
from typing import Dict, List, Any
from PIL import Image
import anthropic
from dotenv import load_dotenv
import os

# Carregar variáveis de ambiente
load_dotenv()

from config import Config
from .system_analyzer import SystemAnalyzer

class ImageAnalyzer:
    """Classe para análise de imagens de arquitetura de software usando Claude API"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.system_analyzer = SystemAnalyzer()
        self.model = Config.CLAUDE_MODEL
        
    def encode_image(self, image_path: str) -> tuple[str, str]:
        """Codifica imagem em base64 para envio à API e retorna o tipo de mídia"""
        import mimetypes
        
        # Detecta o tipo de mídia
        mime_type, _ = mimetypes.guess_type(image_path)
        if mime_type is None:
            mime_type = 'image/jpeg'  # fallback
        
        with open(image_path, "rb") as image_file:
            encoded_data = base64.b64encode(image_file.read()).decode('utf-8')
            return encoded_data, mime_type
    
    def resize_image(self, image_path: str) -> str:
        """Redimensiona imagem se necessário"""
        with Image.open(image_path) as img:
            if img.width > Config.MAX_IMAGE_SIZE or img.height > Config.MAX_IMAGE_SIZE:
                img.thumbnail((Config.MAX_IMAGE_SIZE, Config.MAX_IMAGE_SIZE), Image.Resampling.LANCZOS)
                # Salva imagem redimensionada
                resized_path = image_path.replace('.', '_resized.')
                img.save(resized_path)
                return resized_path
        return image_path
    
    def analyze_architecture(self, image_path: str) -> Dict[str, Any]:
        """Analisa diagrama de arquitetura e identifica componentes"""
        
        # Redimensiona imagem se necessário
        processed_image_path = self.resize_image(image_path)
        
        # Codifica imagem
        image_data, media_type = self.encode_image(processed_image_path)
        
        # Prompt para análise de arquitetura
        prompt = """
        Analise esta imagem de diagrama de arquitetura de software e identifique:
        
        1. COMPONENTES PRINCIPAIS:
        - Usuários/Clientes
        - Servidores (Web, API, Database, etc.)
        - Bancos de dados
        - APIs e serviços
        - Load balancers
        - Firewalls
        - CDNs
        - Outros componentes de infraestrutura
        
        2. CONEXÕES E FLUXOS:
        - Como os componentes se comunicam
        - Protocolos utilizados (HTTP, HTTPS, TCP, etc.)
        - Direção dos fluxos de dados
        
        3. PONTOS DE ENTRADA:
        - Interfaces públicas
        - APIs expostas
        - Portas de acesso
        
        Retorne a resposta em formato JSON estruturado com:
        {
            "components": [
                {
                    "type": "tipo_do_componente",
                    "name": "nome_identificado",
                    "description": "descrição_detalhada",
                    "position": {"x": 0, "y": 0},
                    "connections": ["lista_de_conexões"]
                }
            ],
            "data_flows": [
                {
                    "from": "componente_origem",
                    "to": "componente_destino",
                    "protocol": "protocolo_usado",
                    "data_type": "tipo_de_dados"
                }
            ],
            "entry_points": ["lista_de_pontos_de_entrada"],
            "architecture_type": "tipo_de_arquitetura_identificada"
        }
        """
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=Config.MAX_TOKENS,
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
            
            # Processa resposta
            analysis_result = self._parse_response(response.content[0].text)
            analysis_result['image_path'] = image_path
            
            return analysis_result
            
        except Exception as e:
            return {
                "error": f"Erro na análise da imagem: {str(e)}",
                "image_path": image_path
            }
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Processa resposta da API e extrai JSON"""
        import json
        import re
        
        # Tenta extrair JSON da resposta
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                analysis_result = json.loads(json_match.group())
                
                # Adicionar análise de funcionalidade do sistema
                print("🧠 Analisando funcionalidade do sistema...")
                try:
                    functionality_analysis = self.system_analyzer.analyze_system_functionality(processed_image_path, analysis_result.get('components', []))
                    analysis_result['functionality_analysis'] = functionality_analysis
                except Exception as e:
                    print(f"⚠️ Erro na análise de funcionalidade: {e}")
                    analysis_result['functionality_analysis'] = self.system_analyzer._generate_fallback_analysis(analysis_result.get('components', []))
                
                return analysis_result
            except json.JSONDecodeError:
                pass
        
        # Se não conseguir extrair JSON, retorna estrutura básica
        basic_result = {
            "components": [],
            "data_flows": [],
            "entry_points": [],
            "architecture_type": "unknown",
            "raw_response": response_text
        }
        
        # Adicionar análise de funcionalidade mesmo para resultado básico
        try:
            functionality_analysis = self.system_analyzer.analyze_system_functionality(processed_image_path, [])
            basic_result['functionality_analysis'] = functionality_analysis
        except Exception as e:
            print(f"⚠️ Erro na análise de funcionalidade: {e}")
            basic_result['functionality_analysis'] = self.system_analyzer._generate_fallback_analysis([])
        
        return basic_result
