#!/usr/bin/env python3
"""
Script para criar um dataset de treinamento maior
"""

import json
import os
from datetime import datetime

def create_training_dataset():
    """Cria um dataset de treinamento com múltiplas imagens simuladas"""
    
    # Cria diretórios
    os.makedirs("dataset/images", exist_ok=True)
    os.makedirs("dataset/annotations", exist_ok=True)
    
    # Dataset de treinamento com múltiplas imagens simuladas
    training_data = {
        "version": "1.0",
        "created_at": datetime.now().isoformat(),
        "total_images": 20,
        "component_types": [
            "user", "client", "web_server", "api_server", "database", 
            "load_balancer", "firewall", "cdn", "cache", "message_queue",
            "microservice", "container", "kubernetes", "cloud_service",
            "mobile_app", "desktop_app", "browser", "gateway"
        ],
        "images": []
    }
    
    # Cria 20 imagens simuladas com diferentes arquiteturas
    architectures = [
        {
            "name": "microservices_architecture",
            "components": [
                {"type": "user", "name": "User", "bbox": {"x": 50, "y": 50, "width": 80, "height": 40}},
                {"type": "api_gateway", "name": "API Gateway", "bbox": {"x": 200, "y": 50, "width": 100, "height": 60}},
                {"type": "microservice", "name": "User Service", "bbox": {"x": 350, "y": 30, "width": 90, "height": 50}},
                {"type": "microservice", "name": "Order Service", "bbox": {"x": 350, "y": 100, "width": 90, "height": 50}},
                {"type": "database", "name": "PostgreSQL", "bbox": {"x": 500, "y": 50, "width": 80, "height": 60}},
                {"type": "cache", "name": "Redis", "bbox": {"x": 500, "y": 130, "width": 80, "height": 40}}
            ]
        },
        {
            "name": "monolithic_architecture",
            "components": [
                {"type": "user", "name": "User", "bbox": {"x": 50, "y": 50, "width": 80, "height": 40}},
                {"type": "web_server", "name": "Web Server", "bbox": {"x": 200, "y": 50, "width": 120, "height": 80}},
                {"type": "database", "name": "MySQL", "bbox": {"x": 400, "y": 50, "width": 80, "height": 60}},
                {"type": "load_balancer", "name": "Load Balancer", "bbox": {"x": 150, "y": 20, "width": 100, "height": 30}}
            ]
        },
        {
            "name": "serverless_architecture",
            "components": [
                {"type": "user", "name": "User", "bbox": {"x": 50, "y": 50, "width": 80, "height": 40}},
                {"type": "cloud_service", "name": "Lambda Function", "bbox": {"x": 200, "y": 50, "width": 100, "height": 60}},
                {"type": "database", "name": "DynamoDB", "bbox": {"x": 350, "y": 50, "width": 80, "height": 60}},
                {"type": "cdn", "name": "CloudFront", "bbox": {"x": 200, "y": 130, "width": 100, "height": 40}}
            ]
        },
        {
            "name": "container_architecture",
            "components": [
                {"type": "user", "name": "User", "bbox": {"x": 50, "y": 50, "width": 80, "height": 40}},
                {"type": "kubernetes", "name": "K8s Cluster", "bbox": {"x": 200, "y": 30, "width": 150, "height": 100}},
                {"type": "container", "name": "App Container", "bbox": {"x": 220, "y": 50, "width": 60, "height": 40}},
                {"type": "container", "name": "DB Container", "bbox": {"x": 300, "y": 50, "width": 60, "height": 40}},
                {"type": "database", "name": "PostgreSQL", "bbox": {"x": 400, "y": 50, "width": 80, "height": 60}}
            ]
        },
        {
            "name": "mobile_backend",
            "components": [
                {"type": "mobile_app", "name": "Mobile App", "bbox": {"x": 50, "y": 50, "width": 80, "height": 40}},
                {"type": "api_server", "name": "REST API", "bbox": {"x": 200, "y": 50, "width": 100, "height": 60}},
                {"type": "auth_service", "name": "Auth Service", "bbox": {"x": 350, "y": 30, "width": 90, "height": 50}},
                {"type": "database", "name": "MongoDB", "bbox": {"x": 350, "y": 100, "width": 80, "height": 60}},
                {"type": "cache", "name": "Redis", "bbox": {"x": 500, "y": 50, "width": 80, "height": 40}}
            ]
        }
    ]
    
    # Cria 20 imagens baseadas nas arquiteturas
    for i in range(20):
        arch_idx = i % len(architectures)
        architecture = architectures[arch_idx]
        
        image_data = {
            "image_path": f"dataset/images/arch_{i+1:02d}.png",
            "annotations": architecture["components"],
            "filename": f"arch_{i+1:02d}.png"
        }
        
        training_data["images"].append(image_data)
    
    # Salva o dataset
    dataset_path = "dataset/training_dataset.json"
    with open(dataset_path, 'w', encoding='utf-8') as f:
        json.dump(training_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Dataset de treinamento criado: {dataset_path}")
    print(f"📊 Total de imagens: {len(training_data['images'])}")
    print(f"🏗️ Tipos de arquitetura: {len(architectures)}")
    
    return dataset_path

if __name__ == "__main__":
    create_training_dataset()
