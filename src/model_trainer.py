import os
import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as transforms
from torchvision.models import resnet50, efficientnet_b0
import cv2
import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any, Tuple
import joblib

class ArchitectureDataset(Dataset):
    """Dataset customizado para imagens de arquitetura"""
    
    def __init__(self, data, transform=None):
        self.data = data
        self.transform = transform
        self.component_types = [
            "user", "client", "web_server", "api_server", "database", 
            "load_balancer", "firewall", "cdn", "cache", "message_queue",
            "microservice", "container", "kubernetes", "cloud_service",
            "mobile_app", "desktop_app", "browser", "gateway"
        ]
        self.type_to_idx = {t: i for i, t in enumerate(self.component_types)}
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        image_path = item['image_path']
        
        # Carrega imagem
        image = Image.open(image_path).convert('RGB')
        
        # Processa anotações para criar máscara de componentes
        mask = self.create_component_mask(image.size, item['annotations'])
        
        if self.transform:
            image = self.transform(image)
        
        return image, mask
    
    def create_component_mask(self, image_size, annotations):
        """Cria máscara de componentes para detecção"""
        mask = np.zeros((len(self.component_types), image_size[1], image_size[0]), dtype=np.float32)
        
        for annotation in annotations:
            component_type = annotation.get('type', 'unknown')
            if component_type in self.type_to_idx:
                type_idx = self.type_to_idx[component_type]
                bbox = annotation.get('bbox', {})
                
                if bbox:
                    x, y, w, h = bbox['x'], bbox['y'], bbox['width'], bbox['height']
                    # Normaliza coordenadas
                    x_norm = x / image_size[0]
                    y_norm = y / image_size[1]
                    w_norm = w / image_size[0]
                    h_norm = h / image_size[1]
                    
                    # Cria máscara binária para este tipo de componente
                    mask[type_idx, int(y_norm * image_size[1]):int((y_norm + h_norm) * image_size[1]),
                         int(x_norm * image_size[0]):int((x_norm + w_norm) * image_size[0])] = 1.0
        
        return torch.FloatTensor(mask)

class ComponentDetectionModel(nn.Module):
    """Modelo para detecção de componentes de arquitetura"""
    
    def __init__(self, num_classes=18, pretrained=True):
        super(ComponentDetectionModel, self).__init__()
        
        # Usa ResNet50 como backbone
        self.backbone = resnet50(pretrained=pretrained)
        
        # Remove a última camada de classificação
        self.backbone = nn.Sequential(*list(self.backbone.children())[:-2])
        
        # Adiciona camadas para detecção de componentes
        self.conv1 = nn.Conv2d(2048, 512, 3, padding=1)
        self.conv2 = nn.Conv2d(512, 256, 3, padding=1)
        self.conv3 = nn.Conv2d(256, num_classes, 1)
        
        self.relu = nn.ReLU(inplace=True)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        # Extrai features
        features = self.backbone(x)
        
        # Aplica convoluções para detecção
        x = self.relu(self.conv1(features))
        x = self.relu(self.conv2(x))
        x = self.conv3(x)
        
        # Aplica sigmoid para probabilidades
        x = self.sigmoid(x)
        
        return x

class ModelTrainer:
    """Classe para treinamento do modelo de detecção de componentes"""
    
    def __init__(self, models_folder="models"):
        self.models_folder = models_folder
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        os.makedirs(models_folder, exist_ok=True)
        
        # Transformações para as imagens
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        self.component_types = [
            "user", "client", "web_server", "api_server", "database", 
            "load_balancer", "firewall", "cdn", "cache", "message_queue",
            "microservice", "container", "kubernetes", "cloud_service",
            "mobile_app", "desktop_app", "browser", "gateway"
        ]
    
    def prepare_dataset(self, dataset_path: str) -> Tuple[DataLoader, DataLoader]:
        """Prepara dataset para treinamento"""
        
        # Carrega dados
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        images_data = data['images']
        
        # Divide em treino e validação
        train_data, val_data = train_test_split(images_data, test_size=0.2, random_state=42)
        
        # Cria datasets
        train_dataset = ArchitectureDataset(train_data, transform=self.transform)
        val_dataset = ArchitectureDataset(val_data, transform=self.transform)
        
        # Cria data loaders
        train_loader = DataLoader(train_dataset, batch_size=8, shuffle=True, num_workers=2)
        val_loader = DataLoader(val_dataset, batch_size=8, shuffle=False, num_workers=2)
        
        return train_loader, val_loader
    
    def train_model(self, dataset_path: str, epochs: int = 50, learning_rate: float = 0.001) -> Dict[str, Any]:
        """Treina o modelo de detecção de componentes"""
        
        print("Preparando dataset...")
        train_loader, val_loader = self.prepare_dataset(dataset_path)
        
        print("Inicializando modelo...")
        model = ComponentDetectionModel(num_classes=len(self.component_types))
        model = model.to(self.device)
        
        # Define loss e optimizer
        criterion = nn.BCELoss()
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=20, gamma=0.1)
        
        # Listas para armazenar métricas
        train_losses = []
        val_losses = []
        train_accuracies = []
        val_accuracies = []
        
        print(f"Iniciando treinamento por {epochs} épocas...")
        
        for epoch in range(epochs):
            # Treino
            model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0
            
            for batch_idx, (images, masks) in enumerate(train_loader):
                images, masks = images.to(self.device), masks.to(self.device)
                
                optimizer.zero_grad()
                outputs = model(images)
                loss = criterion(outputs, masks)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                
                # Calcula acurácia
                predicted = (outputs > 0.5).float()
                train_correct += (predicted == masks).sum().item()
                train_total += masks.numel()
            
            # Validação
            model.eval()
            val_loss = 0.0
            val_correct = 0
            val_total = 0
            
            with torch.no_grad():
                for images, masks in val_loader:
                    images, masks = images.to(self.device), masks.to(self.device)
                    outputs = model(images)
                    loss = criterion(outputs, masks)
                    
                    val_loss += loss.item()
                    
                    predicted = (outputs > 0.5).float()
                    val_correct += (predicted == masks).sum().item()
                    val_total += masks.numel()
            
            # Calcula métricas
            avg_train_loss = train_loss / len(train_loader)
            avg_val_loss = val_loss / len(val_loader)
            train_acc = 100. * train_correct / train_total
            val_acc = 100. * val_correct / val_total
            
            train_losses.append(avg_train_loss)
            val_losses.append(avg_val_loss)
            train_accuracies.append(train_acc)
            val_accuracies.append(val_acc)
            
            print(f"Época {epoch+1}/{epochs}:")
            print(f"  Train Loss: {avg_train_loss:.4f}, Train Acc: {train_acc:.2f}%")
            print(f"  Val Loss: {avg_val_loss:.4f}, Val Acc: {val_acc:.2f}%")
            
            scheduler.step()
        
        # Salva modelo
        model_path = os.path.join(self.models_folder, "component_detection_model.pth")
        torch.save({
            'model_state_dict': model.state_dict(),
            'component_types': self.component_types,
            'epoch': epochs,
            'train_losses': train_losses,
            'val_losses': val_losses,
            'train_accuracies': train_accuracies,
            'val_accuracies': val_accuracies
        }, model_path)
        
        # Gera gráficos de treinamento
        self.plot_training_history(train_losses, val_losses, train_accuracies, val_accuracies)
        
        return {
            'model_path': model_path,
            'final_train_loss': avg_train_loss,
            'final_val_loss': avg_val_loss,
            'final_train_acc': train_acc,
            'final_val_acc': val_acc,
            'epochs': epochs
        }
    
    def plot_training_history(self, train_losses, val_losses, train_accs, val_accs):
        """Gera gráficos do histórico de treinamento"""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
        
        # Gráfico de loss
        ax1.plot(train_losses, label='Train Loss', color='blue')
        ax1.plot(val_losses, label='Validation Loss', color='red')
        ax1.set_title('Training and Validation Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Gráfico de acurácia
        ax2.plot(train_accs, label='Train Accuracy', color='blue')
        ax2.plot(val_accs, label='Validation Accuracy', color='red')
        ax2.set_title('Training and Validation Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy (%)')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plot_path = os.path.join(self.models_folder, "training_history.png")
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Gráficos de treinamento salvos em: {plot_path}")
    
    def evaluate_model(self, model_path: str, test_loader: DataLoader) -> Dict[str, Any]:
        """Avalia o modelo treinado"""
        
        # Carrega modelo
        checkpoint = torch.load(model_path, map_location=self.device)
        model = ComponentDetectionModel(num_classes=len(self.component_types))
        model.load_state_dict(checkpoint['model_state_dict'])
        model = model.to(self.device)
        model.eval()
        
        all_predictions = []
        all_targets = []
        
        with torch.no_grad():
            for images, masks in test_loader:
                images, masks = images.to(self.device), masks.to(self.device)
                outputs = model(images)
                predictions = (outputs > 0.5).float()
                
                all_predictions.append(predictions.cpu().numpy())
                all_targets.append(masks.cpu().numpy())
        
        # Concatena todas as predições
        all_predictions = np.concatenate(all_predictions, axis=0)
        all_targets = np.concatenate(all_targets, axis=0)
        
        # Calcula métricas por classe
        results = {}
        for i, component_type in enumerate(self.component_types):
            pred_class = all_predictions[:, i].flatten()
            target_class = all_targets[:, i].flatten()
            
            # Calcula métricas básicas
            tp = np.sum((pred_class == 1) & (target_class == 1))
            fp = np.sum((pred_class == 1) & (target_class == 0))
            fn = np.sum((pred_class == 0) & (target_class == 1))
            tn = np.sum((pred_class == 0) & (target_class == 0))
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            results[component_type] = {
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'true_positives': int(tp),
                'false_positives': int(fp),
                'false_negatives': int(fn),
                'true_negatives': int(tn)
            }
        
        return results
    
    def predict_components(self, image_path: str, model_path: str) -> Dict[str, Any]:
        """Prediz componentes em uma nova imagem"""
        
        # Carrega modelo
        checkpoint = torch.load(model_path, map_location=self.device)
        model = ComponentDetectionModel(num_classes=len(self.component_types))
        model.load_state_dict(checkpoint['model_state_dict'])
        model = model.to(self.device)
        model.eval()
        
        # Carrega e processa imagem
        image = Image.open(image_path).convert('RGB')
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        # Faz predição
        with torch.no_grad():
            outputs = model(input_tensor)
            predictions = (outputs > 0.5).float()
        
        # Processa resultados
        detected_components = []
        for i, component_type in enumerate(self.component_types):
            if predictions[0, i].item() > 0.5:
                detected_components.append({
                    'type': component_type,
                    'confidence': predictions[0, i].item()
                })
        
        return {
            'image_path': image_path,
            'detected_components': detected_components,
            'total_components': len(detected_components)
        }
