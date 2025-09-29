#!/usr/bin/env python3
"""
FIAP Threat Modeling AI - Sistema Principal
Sistema de análise automática de ameaças usando IA e metodologia STRIDE
"""

import os
import sys
import argparse
from typing import Dict, Any

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.image_analyzer import ImageAnalyzer
from src.stride_analyzer import STRIDEAnalyzer
from src.vulnerability_analyzer import VulnerabilityAnalyzer
from src.report_generator import ReportGenerator
from src.dataset_manager import DatasetManager
from src.model_trainer import ModelTrainer
from config import Config

def check_environment():
    """Verifica se o ambiente está configurado corretamente"""
    print("🔍 Verificando ambiente...")
    
    # Verifica API key do Claude
    if not Config.ANTHROPIC_API_KEY:
        print("❌ ANTHROPIC_API_KEY não configurada!")
        print("   Configure a variável de ambiente ou crie um arquivo .env")
        return False
    
    # Verifica diretórios
    required_dirs = [Config.UPLOAD_FOLDER, Config.DATASET_FOLDER, Config.MODELS_FOLDER, Config.REPORTS_FOLDER]
    for directory in required_dirs:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ Ambiente configurado corretamente!")
    return True

def analyze_single_image(image_path: str) -> Dict[str, Any]:
    """Analisa uma única imagem de arquitetura"""
    print(f"📊 Analisando imagem: {image_path}")
    
    # Inicializa analisadores
    image_analyzer = ImageAnalyzer()
    stride_analyzer = STRIDEAnalyzer()
    vulnerability_analyzer = VulnerabilityAnalyzer()
    report_generator = ReportGenerator()
    
    try:
        # 1. Análise da arquitetura
        print("  🔍 Identificando componentes da arquitetura...")
        analysis_result = image_analyzer.analyze_architecture(image_path)
        
        if 'error' in analysis_result:
            return {'error': analysis_result['error']}
        
        print(f"  ✅ Encontrados {len(analysis_result.get('components', []))} componentes")
        
        # 2. Análise de ameaças STRIDE
        print("  🛡️ Analisando ameaças usando metodologia STRIDE...")
        threats_result = stride_analyzer.analyze_threats(analysis_result)
        
        if 'error' in threats_result:
            return {'error': threats_result['error']}
        
        print(f"  ✅ Identificadas {len(threats_result.get('threats', []))} ameaças")
        
        # 3. Busca de vulnerabilidades
        print("  🔍 Buscando vulnerabilidades específicas...")
        vulnerabilities_data = {}
        for threat in threats_result.get('threats', []):
            component_type = threat.get('component', 'unknown')
            threat_category = threat.get('category', 'unknown')
            
            vuln_result = vulnerability_analyzer.find_vulnerabilities(component_type, threat_category)
            if 'vulnerabilities' in vuln_result:
                vulnerabilities_data[threat.get('id', 'unknown')] = vuln_result
        
        # 4. Geração de contramedidas
        print("  🛠️ Gerando contramedidas...")
        for threat in threats_result.get('threats', []):
            countermeasures = vulnerability_analyzer.generate_countermeasures(threat)
            threat['countermeasures'] = countermeasures.get('countermeasures', [])
        
        # 5. Geração de relatório
        print("  📄 Gerando relatório...")
        report_path = report_generator.generate_html_report(
            analysis_result, threats_result, vulnerabilities_data
        )
        
        print(f"  ✅ Relatório gerado: {report_path}")
        
        return {
            'success': True,
            'analysis': analysis_result,
            'threats': threats_result,
            'vulnerabilities': vulnerabilities_data,
            'report_path': report_path
        }
        
    except Exception as e:
        return {'error': f'Erro na análise: {str(e)}'}

def train_model(dataset_path: str, epochs: int = 50):
    """Treina o modelo de detecção de componentes"""
    print(f"🤖 Treinando modelo com dataset: {dataset_path}")
    
    if not os.path.exists(dataset_path):
        print(f"❌ Dataset não encontrado: {dataset_path}")
        return False
    
    try:
        trainer = ModelTrainer()
        results = trainer.train_model(dataset_path, epochs=epochs)
        
        print("✅ Treinamento concluído!")
        print(f"  📁 Modelo salvo em: {results['model_path']}")
        print(f"  📊 Acurácia final: {results['final_val_acc']:.2f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no treinamento: {str(e)}")
        return False

def create_sample_dataset():
    """Cria um dataset de exemplo para demonstração"""
    print("📚 Criando dataset de exemplo...")
    
    dataset_manager = DatasetManager()
    
    # Cria algumas imagens de exemplo (seria necessário ter imagens reais)
    sample_annotations = [
        {
            "components": [
                {
                    "type": "user",
                    "name": "Usuário",
                    "description": "Usuário final do sistema",
                    "bbox": {"x": 50, "y": 50, "width": 100, "height": 50}
                },
                {
                    "type": "web_server",
                    "name": "Servidor Web",
                    "description": "Servidor web principal",
                    "bbox": {"x": 200, "y": 100, "width": 150, "height": 80}
                },
                {
                    "type": "database",
                    "name": "Banco de Dados",
                    "description": "Banco de dados principal",
                    "bbox": {"x": 400, "y": 100, "width": 120, "height": 80}
                }
            ]
        }
    ]
    
    # Salva dataset de exemplo
    sample_dataset_path = os.path.join(Config.DATASET_FOLDER, "sample_dataset.json")
    
    sample_data = {
        "version": "1.0",
        "created_at": "2024-01-01T00:00:00",
        "total_images": 1,
        "component_types": dataset_manager.component_types,
        "images": [
            {
                "image_path": "sample_architecture.png",
                "annotations": sample_annotations[0]["components"],
                "filename": "sample_architecture.png"
            }
        ]
    }
    
    with open(sample_dataset_path, 'w', encoding='utf-8') as f:
        import json
        json.dump(sample_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Dataset de exemplo criado: {sample_dataset_path}")
    return sample_dataset_path

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description='FIAP Threat Modeling AI')
    parser.add_argument('--mode', choices=['web', 'analyze', 'train', 'dataset'], 
                       default='web', help='Modo de execução')
    parser.add_argument('--image', type=str, help='Caminho da imagem para análise')
    parser.add_argument('--dataset', type=str, help='Caminho do dataset para treinamento')
    parser.add_argument('--epochs', type=int, default=50, help='Número de épocas para treinamento')
    parser.add_argument('--create-sample', action='store_true', help='Cria dataset de exemplo')
    
    args = parser.parse_args()
    
    print("🛡️ FIAP Threat Modeling AI")
    print("=" * 50)
    
    # Verifica ambiente
    if not check_environment():
        sys.exit(1)
    
    if args.mode == 'web':
        print("🌐 Iniciando servidor web...")
        from app import app
        app.run(debug=Config.FLASK_DEBUG, host='0.0.0.0', port=5000)
    
    elif args.mode == 'analyze':
        if not args.image:
            print("❌ Caminho da imagem é obrigatório para análise")
            sys.exit(1)
        
        if not os.path.exists(args.image):
            print(f"❌ Imagem não encontrada: {args.image}")
            sys.exit(1)
        
        result = analyze_single_image(args.image)
        
        if 'error' in result:
            print(f"❌ Erro: {result['error']}")
            sys.exit(1)
        
        print("✅ Análise concluída com sucesso!")
        print(f"📄 Relatório: {result['report_path']}")
    
    elif args.mode == 'train':
        if args.create_sample:
            dataset_path = create_sample_dataset()
        else:
            dataset_path = args.dataset or os.path.join(Config.DATASET_FOLDER, "dataset.json")
        
        if not os.path.exists(dataset_path):
            print(f"❌ Dataset não encontrado: {dataset_path}")
            print("Use --create-sample para criar um dataset de exemplo")
            sys.exit(1)
        
        success = train_model(dataset_path, args.epochs)
        if not success:
            sys.exit(1)
    
    elif args.mode == 'dataset':
        print("📚 Gerenciando dataset...")
        dataset_manager = DatasetManager()
        
        if args.create_sample:
            create_sample_dataset()
        else:
            stats = dataset_manager.get_dataset_statistics()
            print(f"📊 Estatísticas do dataset:")
            print(f"  Total de imagens: {stats['total_images']}")
            print(f"  Total de anotações: {stats['total_annotations']}")
            print(f"  Média de anotações por imagem: {stats['average_annotations_per_image']:.2f}")
            print(f"  Tipos de componentes:")
            for component_type, count in stats['component_type_counts'].items():
                print(f"    {component_type}: {count}")

if __name__ == "__main__":
    main()
