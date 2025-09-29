import os
import json
import shutil
from typing import Dict, List, Any, Tuple
from datetime import datetime
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

class DatasetManager:
    """Classe para gerenciamento de dataset de imagens de arquitetura"""
    
    def __init__(self):
        self.dataset_folder = "dataset"
        self.annotations_folder = os.path.join(self.dataset_folder, "annotations")
        self.images_folder = os.path.join(self.dataset_folder, "images")
        self.raw_folder = os.path.join(self.dataset_folder, "raw")
        
        # Cria diretórios necessários
        os.makedirs(self.dataset_folder, exist_ok=True)
        os.makedirs(self.annotations_folder, exist_ok=True)
        os.makedirs(self.images_folder, exist_ok=True)
        os.makedirs(self.raw_folder, exist_ok=True)
        
        # Tipos de componentes de arquitetura
        self.component_types = [
            "user", "client", "web_server", "api_server", "database", 
            "load_balancer", "firewall", "cdn", "cache", "message_queue",
            "microservice", "container", "kubernetes", "cloud_service",
            "mobile_app", "desktop_app", "browser", "gateway"
        ]
    
    def add_image_to_dataset(self, image_path: str, annotations: Dict[str, Any]) -> str:
        """Adiciona imagem ao dataset com anotações"""
        try:
            # Gera nome único para a imagem
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"arch_{timestamp}_{os.path.basename(image_path)}"
            
            # Copia imagem para o dataset
            dataset_image_path = os.path.join(self.images_folder, filename)
            shutil.copy2(image_path, dataset_image_path)
            
            # Salva anotações
            annotation_data = {
                "image_path": dataset_image_path,
                "filename": filename,
                "annotations": annotations,
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            }
            
            annotation_file = os.path.join(self.annotations_folder, f"{filename}.json")
            with open(annotation_file, 'w', encoding='utf-8') as f:
                json.dump(annotation_data, f, indent=2, ensure_ascii=False)
            
            return dataset_image_path
            
        except Exception as e:
            raise Exception(f"Erro ao adicionar imagem ao dataset: {str(e)}")
    
    def create_annotation_interface(self, image_path: str) -> str:
        """Cria interface de anotação para uma imagem"""
        html_template = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Anotação de Arquitetura - {os.path.basename(image_path)}</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .image-container {{
                    position: relative;
                    display: inline-block;
                    border: 2px solid #ddd;
                    margin: 20px 0;
                }}
                .annotation-canvas {{
                    cursor: crosshair;
                }}
                .controls {{
                    margin: 20px 0;
                    padding: 20px;
                    background: #f9f9f9;
                    border-radius: 5px;
                }}
                .component-type {{
                    margin: 10px 0;
                }}
                .component-type label {{
                    display: inline-block;
                    width: 150px;
                    font-weight: bold;
                }}
                .component-type select {{
                    padding: 5px;
                    width: 200px;
                }}
                .btn {{
                    background: #007bff;
                    color: white;
                    padding: 10px 20px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    margin: 5px;
                }}
                .btn:hover {{
                    background: #0056b3;
                }}
                .btn-success {{
                    background: #28a745;
                }}
                .btn-danger {{
                    background: #dc3545;
                }}
                .annotations-list {{
                    margin-top: 20px;
                }}
                .annotation-item {{
                    background: #e9ecef;
                    padding: 10px;
                    margin: 5px 0;
                    border-radius: 5px;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Anotação de Componentes de Arquitetura</h1>
                <p>Imagem: {os.path.basename(image_path)}</p>
                
                <div class="controls">
                    <h3>Controles de Anotação</h3>
                    <div class="component-type">
                        <label>Tipo de Componente:</label>
                        <select id="componentType">
                            <option value="">Selecione um tipo</option>
                            <option value="user">Usuário</option>
                            <option value="client">Cliente</option>
                            <option value="web_server">Servidor Web</option>
                            <option value="api_server">Servidor API</option>
                            <option value="database">Banco de Dados</option>
                            <option value="load_balancer">Load Balancer</option>
                            <option value="firewall">Firewall</option>
                            <option value="cdn">CDN</option>
                            <option value="cache">Cache</option>
                            <option value="message_queue">Message Queue</option>
                            <option value="microservice">Microserviço</option>
                            <option value="container">Container</option>
                            <option value="kubernetes">Kubernetes</option>
                            <option value="cloud_service">Serviço Cloud</option>
                            <option value="mobile_app">App Mobile</option>
                            <option value="desktop_app">App Desktop</option>
                            <option value="browser">Navegador</option>
                            <option value="gateway">Gateway</option>
                        </select>
                    </div>
                    <div class="component-type">
                        <label>Nome do Componente:</label>
                        <input type="text" id="componentName" placeholder="Ex: API Gateway">
                    </div>
                    <div class="component-type">
                        <label>Descrição:</label>
                        <input type="text" id="componentDescription" placeholder="Descrição do componente">
                    </div>
                    <button class="btn" onclick="startAnnotation()">Iniciar Anotação</button>
                    <button class="btn btn-success" onclick="saveAnnotations()">Salvar Anotações</button>
                    <button class="btn btn-danger" onclick="clearAnnotations()">Limpar</button>
                </div>
                
                <div class="image-container">
                    <img id="architectureImage" src="file://{image_path}" style="max-width: 100%; height: auto;">
                    <canvas id="annotationCanvas" class="annotation-canvas"></canvas>
                </div>
                
                <div class="annotations-list">
                    <h3>Anotações Realizadas</h3>
                    <div id="annotationsList"></div>
                </div>
            </div>

            <script>
                let annotations = [];
                let isAnnotating = false;
                let currentAnnotation = null;
                let canvas, ctx, img;
                
                window.onload = function() {{
                    img = document.getElementById('architectureImage');
                    canvas = document.getElementById('annotationCanvas');
                    ctx = canvas.getContext('2d');
                    
                    img.onload = function() {{
                        canvas.width = img.offsetWidth;
                        canvas.height = img.offsetHeight;
                        canvas.style.position = 'absolute';
                        canvas.style.top = '0';
                        canvas.style.left = '0';
                    }};
                }};
                
                function startAnnotation() {{
                    const componentType = document.getElementById('componentType').value;
                    const componentName = document.getElementById('componentName').value;
                    const componentDescription = document.getElementById('componentDescription').value;
                    
                    if (!componentType || !componentName) {{
                        alert('Por favor, preencha o tipo e nome do componente.');
                        return;
                    }}
                    
                    isAnnotating = true;
                    currentAnnotation = {{
                        type: componentType,
                        name: componentName,
                        description: componentDescription,
                        bbox: null
                    }};
                    
                    canvas.style.cursor = 'crosshair';
                }}
                
                canvas.addEventListener('mousedown', function(e) {{
                    if (!isAnnotating) return;
                    
                    const rect = canvas.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;
                    
                    currentAnnotation.bbox = {{ x: x, y: y, width: 0, height: 0 }};
                }});
                
                canvas.addEventListener('mousemove', function(e) {{
                    if (!isAnnotating || !currentAnnotation || !currentAnnotation.bbox) return;
                    
                    const rect = canvas.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;
                    
                    currentAnnotation.bbox.width = x - currentAnnotation.bbox.x;
                    currentAnnotation.bbox.height = y - currentAnnotation.bbox.y;
                    
                    drawAnnotations();
                }});
                
                canvas.addEventListener('mouseup', function(e) {{
                    if (!isAnnotating || !currentAnnotation || !currentAnnotation.bbox) return;
                    
                    isAnnotating = false;
                    canvas.style.cursor = 'default';
                    
                    if (Math.abs(currentAnnotation.bbox.width) > 10 && Math.abs(currentAnnotation.bbox.height) > 10) {{
                        annotations.push({{...currentAnnotation}});
                        updateAnnotationsList();
                        drawAnnotations();
                    }}
                    
                    currentAnnotation = null;
                }});
                
                function drawAnnotations() {{
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    
                    // Desenha anotações salvas
                    annotations.forEach((annotation, index) => {{
                        const bbox = annotation.bbox;
                        ctx.strokeStyle = getColorByType(annotation.type);
                        ctx.fillStyle = getColorByType(annotation.type) + '20';
                        ctx.lineWidth = 2;
                        
                        ctx.fillRect(bbox.x, bbox.y, bbox.width, bbox.height);
                        ctx.strokeRect(bbox.x, bbox.y, bbox.width, bbox.height);
                        
                        // Desenha label
                        ctx.fillStyle = getColorByType(annotation.type);
                        ctx.font = '12px Arial';
                        ctx.fillText(annotation.name, bbox.x, bbox.y - 5);
                    }});
                    
                    // Desenha anotação atual
                    if (currentAnnotation && currentAnnotation.bbox) {{
                        const bbox = currentAnnotation.bbox;
                        ctx.strokeStyle = '#ff0000';
                        ctx.fillStyle = '#ff000020';
                        ctx.lineWidth = 2;
                        ctx.setLineDash([5, 5]);
                        
                        ctx.fillRect(bbox.x, bbox.y, bbox.width, bbox.height);
                        ctx.strokeRect(bbox.x, bbox.y, bbox.width, bbox.height);
                        
                        ctx.setLineDash([]);
                    }}
                }}
                
                function getColorByType(type) {{
                    const colors = {{
                        'user': '#ff6b6b',
                        'client': '#4ecdc4',
                        'web_server': '#45b7d1',
                        'api_server': '#96ceb4',
                        'database': '#feca57',
                        'load_balancer': '#ff9ff3',
                        'firewall': '#ff6348',
                        'cdn': '#54a0ff',
                        'cache': '#5f27cd',
                        'message_queue': '#00d2d3',
                        'microservice': '#ff9f43',
                        'container': '#10ac84',
                        'kubernetes': '#ee5a24',
                        'cloud_service': '#0984e3',
                        'mobile_app': '#6c5ce7',
                        'desktop_app': '#a29bfe',
                        'browser': '#fd79a8',
                        'gateway': '#fdcb6e'
                    }};
                    return colors[type] || '#95a5a6';
                }}
                
                function updateAnnotationsList() {{
                    const list = document.getElementById('annotationsList');
                    list.innerHTML = '';
                    
                    annotations.forEach((annotation, index) => {{
                        const item = document.createElement('div');
                        item.className = 'annotation-item';
                        item.innerHTML = `
                            <div>
                                <strong>${{annotation.name}}</strong> (${{annotation.type}})
                                <br><small>${{annotation.description}}</small>
                            </div>
                            <button class="btn btn-danger" onclick="removeAnnotation(${{index}})">Remover</button>
                        `;
                        list.appendChild(item);
                    }});
                }}
                
                function removeAnnotation(index) {{
                    annotations.splice(index, 1);
                    updateAnnotationsList();
                    drawAnnotations();
                }}
                
                function clearAnnotations() {{
                    annotations = [];
                    updateAnnotationsList();
                    drawAnnotations();
                }}
                
                function saveAnnotations() {{
                    const annotationData = {{
                        image_path: '{image_path}',
                        annotations: annotations,
                        created_at: new Date().toISOString()
                    }};
                    
                    // Aqui você pode implementar o salvamento via API
                    console.log('Anotações salvas:', annotationData);
                    alert('Anotações salvas com sucesso!');
                }}
            </script>
        </body>
        </html>
        """
        
        # Salva interface de anotação
        interface_path = os.path.join(self.dataset_folder, f"annotation_{os.path.basename(image_path)}.html")
        with open(interface_path, 'w', encoding='utf-8') as f:
            f.write(html_template)
        
        return interface_path
    
    def load_dataset(self) -> List[Dict[str, Any]]:
        """Carrega dataset completo"""
        dataset = []
        
        for annotation_file in os.listdir(self.annotations_folder):
            if annotation_file.endswith('.json'):
                with open(os.path.join(self.annotations_folder, annotation_file), 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    dataset.append(data)
        
        return dataset
    
    def export_dataset_for_training(self, output_path: str) -> str:
        """Exporta dataset no formato adequado para treinamento"""
        dataset = self.load_dataset()
        
        training_data = {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "total_images": len(dataset),
            "component_types": self.component_types,
            "images": []
        }
        
        for item in dataset:
            if os.path.exists(item['image_path']):
                training_data["images"].append({
                    "image_path": item['image_path'],
                    "annotations": item['annotations'],
                    "filename": item['filename']
                })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def get_dataset_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do dataset"""
        dataset = self.load_dataset()
        
        stats = {
            "total_images": len(dataset),
            "total_annotations": 0,
            "component_type_counts": {},
            "average_annotations_per_image": 0
        }
        
        for item in dataset:
            annotations = item.get('annotations', [])
            stats["total_annotations"] += len(annotations)
            
            for annotation in annotations:
                component_type = annotation.get('type', 'unknown')
                stats["component_type_counts"][component_type] = stats["component_type_counts"].get(component_type, 0) + 1
        
        if stats["total_images"] > 0:
            stats["average_annotations_per_image"] = stats["total_annotations"] / stats["total_images"]
        
        return stats
