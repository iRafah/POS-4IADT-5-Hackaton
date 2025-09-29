#!/usr/bin/env python3
"""
Sistema de Integração CI/CD para FIAP Threat Modeling AI
Permite análise automática de diagramas de arquitetura em pipelines
"""

import os
import sys
import json
import requests
import argparse
from datetime import datetime
from typing import Dict, List, Any, Optional

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.image_analyzer import ImageAnalyzer
from src.stride_analyzer import STRIDEAnalyzer
from src.vulnerability_analyzer import VulnerabilityAnalyzer
from src.report_generator import ReportGenerator
from src.pdf_generator import PDFReportGenerator
from config import Config

class CICDIntegration:
    """Classe para integração com sistemas de CI/CD"""
    
    def __init__(self):
        self.image_analyzer = ImageAnalyzer()
        self.stride_analyzer = STRIDEAnalyzer()
        self.vulnerability_analyzer = VulnerabilityAnalyzer()
        self.report_generator = ReportGenerator()
        self.pdf_generator = PDFReportGenerator()
        
        # Configurações de CI/CD
        self.webhook_url = os.getenv('WEBHOOK_URL', '')
        self.slack_webhook = os.getenv('SLACK_WEBHOOK', '')
        self.teams_webhook = os.getenv('TEAMS_WEBHOOK', '')
        self.github_token = os.getenv('GITHUB_TOKEN', '')
        
        # Thresholds de segurança
        self.critical_threshold = int(os.getenv('CRITICAL_THRESHOLD', '0'))
        self.high_threshold = int(os.getenv('HIGH_THRESHOLD', '5'))
        self.security_score_threshold = int(os.getenv('SECURITY_SCORE_THRESHOLD', '70'))
    
    def analyze_from_github(self, repo: str, path: str, branch: str = 'main') -> Dict[str, Any]:
        """Analisa diagramas de arquitetura de um repositório GitHub"""
        
        print(f"🔍 Analisando repositório: {repo}")
        print(f"📁 Caminho: {path}")
        print(f"🌿 Branch: {branch}")
        
        # Busca arquivos de imagem no repositório
        image_files = self.find_image_files_in_repo(repo, path, branch)
        
        if not image_files:
            return {
                'success': False,
                'error': 'Nenhum arquivo de imagem encontrado no repositório',
                'images_analyzed': 0
            }
        
        print(f"📸 Encontrados {len(image_files)} arquivos de imagem")
        
        # Analisa cada imagem
        results = []
        total_threats = 0
        total_critical = 0
        total_high = 0
        min_security_score = 100
        
        for image_file in image_files:
            print(f"🔍 Analisando: {image_file['name']}")
            
            try:
                # Download da imagem
                image_path = self.download_github_file(repo, image_file['path'], branch)
                
                # Análise completa
                analysis_result = self.analyze_image_complete(image_path)
                
                if analysis_result['success']:
                    results.append(analysis_result)
                    total_threats += len(analysis_result.get('threats', {}).get('threats', []))
                    
                    # Conta riscos por nível
                    threats = analysis_result.get('threats', {}).get('threats', [])
                    for threat in threats:
                        risk_level = threat.get('risk_level', 'low').lower()
                        if risk_level == 'critical':
                            total_critical += 1
                        elif risk_level == 'high':
                            total_high += 1
                    
                    # Calcula score de segurança
                    security_score = self.calculate_security_score(threats)
                    min_security_score = min(min_security_score, security_score)
                
                # Remove arquivo temporário
                if os.path.exists(image_path):
                    os.remove(image_path)
                    
            except Exception as e:
                print(f"❌ Erro ao analisar {image_file['name']}: {str(e)}")
                results.append({
                    'success': False,
                    'file': image_file['name'],
                    'error': str(e)
                })
        
        # Verifica se falhou nos thresholds
        failed_thresholds = []
        if total_critical > self.critical_threshold:
            failed_thresholds.append(f"Riscos críticos: {total_critical} > {self.critical_threshold}")
        
        if total_high > self.high_threshold:
            failed_thresholds.append(f"Riscos altos: {total_high} > {self.high_threshold}")
        
        if min_security_score < self.security_score_threshold:
            failed_thresholds.append(f"Score de segurança: {min_security_score} < {self.security_score_threshold}")
        
        # Resultado final
        result = {
            'success': len(failed_thresholds) == 0,
            'images_analyzed': len([r for r in results if r.get('success', False)]),
            'total_threats': total_threats,
            'critical_risks': total_critical,
            'high_risks': total_high,
            'min_security_score': min_security_score,
            'failed_thresholds': failed_thresholds,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
        
        # Envia notificações
        self.send_notifications(result)
        
        return result
    
    def analyze_from_directory(self, directory: str) -> Dict[str, Any]:
        """Analisa todos os diagramas de arquitetura em um diretório"""
        
        print(f"🔍 Analisando diretório: {directory}")
        
        # Busca arquivos de imagem
        image_files = []
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    image_files.append(os.path.join(root, file))
        
        if not image_files:
            return {
                'success': False,
                'error': 'Nenhum arquivo de imagem encontrado no diretório',
                'images_analyzed': 0
            }
        
        print(f"📸 Encontrados {len(image_files)} arquivos de imagem")
        
        # Analisa cada imagem
        results = []
        total_threats = 0
        total_critical = 0
        total_high = 0
        min_security_score = 100
        
        for image_path in image_files:
            print(f"🔍 Analisando: {os.path.basename(image_path)}")
            
            try:
                analysis_result = self.analyze_image_complete(image_path)
                
                if analysis_result['success']:
                    results.append(analysis_result)
                    total_threats += len(analysis_result.get('threats', {}).get('threats', []))
                    
                    # Conta riscos por nível
                    threats = analysis_result.get('threats', {}).get('threats', [])
                    for threat in threats:
                        risk_level = threat.get('risk_level', 'low').lower()
                        if risk_level == 'critical':
                            total_critical += 1
                        elif risk_level == 'high':
                            total_high += 1
                    
                    # Calcula score de segurança
                    security_score = self.calculate_security_score(threats)
                    min_security_score = min(min_security_score, security_score)
                
            except Exception as e:
                print(f"❌ Erro ao analisar {os.path.basename(image_path)}: {str(e)}")
                results.append({
                    'success': False,
                    'file': os.path.basename(image_path),
                    'error': str(e)
                })
        
        # Verifica se falhou nos thresholds
        failed_thresholds = []
        if total_critical > self.critical_threshold:
            failed_thresholds.append(f"Riscos críticos: {total_critical} > {self.critical_threshold}")
        
        if total_high > self.high_threshold:
            failed_thresholds.append(f"Riscos altos: {total_high} > {self.high_threshold}")
        
        if min_security_score < self.security_score_threshold:
            failed_thresholds.append(f"Score de segurança: {min_security_score} < {self.security_score_threshold}")
        
        # Resultado final
        result = {
            'success': len(failed_thresholds) == 0,
            'images_analyzed': len([r for r in results if r.get('success', False)]),
            'total_threats': total_threats,
            'critical_risks': total_critical,
            'high_risks': total_high,
            'min_security_score': min_security_score,
            'failed_thresholds': failed_thresholds,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
        
        # Envia notificações
        self.send_notifications(result)
        
        return result
    
    def analyze_image_complete(self, image_path: str) -> Dict[str, Any]:
        """Análise completa de uma imagem"""
        
        try:
            # 1. Análise da arquitetura
            analysis_result = self.image_analyzer.analyze_architecture(image_path)
            
            if 'error' in analysis_result:
                return {'success': False, 'error': analysis_result['error']}
            
            # 2. Análise de ameaças
            threats_result = self.stride_analyzer.analyze_threats(analysis_result)
            
            if 'error' in threats_result:
                return {'success': False, 'error': threats_result['error']}
            
            # 3. Busca de vulnerabilidades
            vulnerabilities_data = {}
            for threat in threats_result.get('threats', []):
                component_type = threat.get('component', 'unknown')
                threat_category = threat.get('category', 'unknown')
                
                vuln_result = self.vulnerability_analyzer.find_vulnerabilities(component_type, threat_category)
                if 'vulnerabilities' in vuln_result:
                    vulnerabilities_data[threat.get('id', 'unknown')] = vuln_result
            
            # 4. Geração de contramedidas
            for threat in threats_result.get('threats', []):
                countermeasures = self.vulnerability_analyzer.generate_countermeasures(threat)
                threat['countermeasures'] = countermeasures.get('countermeasures', [])
            
            return {
                'success': True,
                'file': os.path.basename(image_path),
                'analysis': analysis_result,
                'threats': threats_result,
                'vulnerabilities': vulnerabilities_data
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def find_image_files_in_repo(self, repo: str, path: str, branch: str) -> List[Dict[str, str]]:
        """Busca arquivos de imagem em um repositório GitHub"""
        
        if not self.github_token:
            print("⚠️ GITHUB_TOKEN não configurado")
            return []
        
        # Converte repo para formato GitHub API
        if not repo.startswith('https://github.com/'):
            repo = f"https://github.com/{repo}"
        
        # Extrai owner e repo name
        parts = repo.replace('https://github.com/', '').split('/')
        if len(parts) != 2:
            print("❌ Formato de repositório inválido")
            return []
        
        owner, repo_name = parts
        
        # Busca arquivos na API do GitHub
        url = f"https://api.github.com/repos/{owner}/{repo_name}/contents/{path}"
        headers = {
            'Authorization': f'token {self.github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            files = response.json()
            image_files = []
            
            for file in files:
                if file['type'] == 'file' and file['name'].lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    image_files.append({
                        'name': file['name'],
                        'path': file['path'],
                        'download_url': file['download_url']
                    })
            
            return image_files
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro ao buscar arquivos: {str(e)}")
            return []
    
    def download_github_file(self, repo: str, file_path: str, branch: str) -> str:
        """Download de arquivo do GitHub"""
        
        # Converte repo para formato GitHub API
        if not repo.startswith('https://github.com/'):
            repo = f"https://github.com/{repo}"
        
        parts = repo.replace('https://github.com/', '').split('/')
        owner, repo_name = parts
        
        # URL de download
        download_url = f"https://raw.githubusercontent.com/{owner}/{repo_name}/{branch}/{file_path}"
        
        # Download do arquivo
        response = requests.get(download_url)
        response.raise_for_status()
        
        # Salva arquivo temporário
        temp_path = f"/tmp/{os.path.basename(file_path)}"
        with open(temp_path, 'wb') as f:
            f.write(response.content)
        
        return temp_path
    
    def calculate_security_score(self, threats: List[Dict]) -> int:
        """Calcula score de segurança baseado nas ameaças"""
        if not threats:
            return 100
        
        score = 100
        for threat in threats:
            risk_level = (threat.get('risk_level', 'low')).lower()
            if risk_level == 'critical':
                score -= 25
            elif risk_level == 'high':
                score -= 15
            elif risk_level == 'medium':
                score -= 8
            elif risk_level == 'low':
                score -= 3
        
        return max(0, score)
    
    def send_notifications(self, result: Dict[str, Any]) -> None:
        """Envia notificações para webhooks configurados"""
        
        # Slack
        if self.slack_webhook:
            self.send_slack_notification(result)
        
        # Microsoft Teams
        if self.teams_webhook:
            self.send_teams_notification(result)
        
        # Webhook genérico
        if self.webhook_url:
            self.send_webhook_notification(result)
    
    def send_slack_notification(self, result: Dict[str, Any]) -> None:
        """Envia notificação para Slack"""
        
        status = "✅ PASSOU" if result['success'] else "❌ FALHOU"
        color = "good" if result['success'] else "danger"
        
        message = {
            "text": f"🛡️ Análise de Segurança - {status}",
            "attachments": [
                {
                    "color": color,
                    "fields": [
                        {
                            "title": "Imagens Analisadas",
                            "value": str(result['images_analyzed']),
                            "short": True
                        },
                        {
                            "title": "Total de Ameaças",
                            "value": str(result['total_threats']),
                            "short": True
                        },
                        {
                            "title": "Riscos Críticos",
                            "value": str(result['critical_risks']),
                            "short": True
                        },
                        {
                            "title": "Riscos Altos",
                            "value": str(result['high_risks']),
                            "short": True
                        },
                        {
                            "title": "Score de Segurança",
                            "value": f"{result['min_security_score']}/100",
                            "short": True
                        }
                    ]
                }
            ]
        }
        
        if result['failed_thresholds']:
            message["attachments"][0]["fields"].append({
                "title": "Thresholds Falhados",
                "value": "\n".join(result['failed_thresholds']),
                "short": False
            })
        
        try:
            response = requests.post(self.slack_webhook, json=message)
            response.raise_for_status()
            print("📤 Notificação enviada para Slack")
        except Exception as e:
            print(f"❌ Erro ao enviar notificação para Slack: {str(e)}")
    
    def send_teams_notification(self, result: Dict[str, Any]) -> None:
        """Envia notificação para Microsoft Teams"""
        
        status = "✅ PASSOU" if result['success'] else "❌ FALHOU"
        color = "00ff00" if result['success'] else "ff0000"
        
        message = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": color,
            "summary": f"Análise de Segurança - {status}",
            "sections": [
                {
                    "activityTitle": f"🛡️ Análise de Segurança - {status}",
                    "activitySubtitle": f"Timestamp: {result['timestamp']}",
                    "facts": [
                        {"name": "Imagens Analisadas", "value": str(result['images_analyzed'])},
                        {"name": "Total de Ameaças", "value": str(result['total_threats'])},
                        {"name": "Riscos Críticos", "value": str(result['critical_risks'])},
                        {"name": "Riscos Altos", "value": str(result['high_risks'])},
                        {"name": "Score de Segurança", "value": f"{result['min_security_score']}/100"}
                    ]
                }
            ]
        }
        
        if result['failed_thresholds']:
            message["sections"][0]["facts"].append({
                "name": "Thresholds Falhados",
                "value": "\n".join(result['failed_thresholds'])
            })
        
        try:
            response = requests.post(self.teams_webhook, json=message)
            response.raise_for_status()
            print("📤 Notificação enviada para Teams")
        except Exception as e:
            print(f"❌ Erro ao enviar notificação para Teams: {str(e)}")
    
    def send_webhook_notification(self, result: Dict[str, Any]) -> None:
        """Envia notificação para webhook genérico"""
        
        try:
            response = requests.post(self.webhook_url, json=result)
            response.raise_for_status()
            print("📤 Notificação enviada para webhook")
        except Exception as e:
            print(f"❌ Erro ao enviar notificação para webhook: {str(e)}")

def main():
    """Função principal para execução via linha de comando"""
    
    parser = argparse.ArgumentParser(description='FIAP Threat Modeling AI - CI/CD Integration')
    parser.add_argument('--mode', choices=['github', 'directory'], required=True,
                       help='Modo de execução: github ou directory')
    parser.add_argument('--repo', type=str, help='Repositório GitHub (formato: owner/repo)')
    parser.add_argument('--path', type=str, default='', help='Caminho no repositório')
    parser.add_argument('--branch', type=str, default='main', help='Branch do repositório')
    parser.add_argument('--directory', type=str, help='Diretório local para análise')
    parser.add_argument('--output', type=str, help='Arquivo de saída JSON')
    
    args = parser.parse_args()
    
    # Inicializa integração CI/CD
    ci_cd = CICDIntegration()
    
    # Executa análise baseada no modo
    if args.mode == 'github':
        if not args.repo:
            print("❌ --repo é obrigatório para modo github")
            sys.exit(1)
        
        result = ci_cd.analyze_from_github(args.repo, args.path, args.branch)
    
    elif args.mode == 'directory':
        if not args.directory:
            print("❌ --directory é obrigatório para modo directory")
            sys.exit(1)
        
        result = ci_cd.analyze_from_directory(args.directory)
    
    # Salva resultado
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"📄 Resultado salvo em: {args.output}")
    
    # Exibe resumo
    print("\n" + "="*50)
    print("📊 RESUMO DA ANÁLISE")
    print("="*50)
    print(f"✅ Sucesso: {result['success']}")
    print(f"📸 Imagens analisadas: {result['images_analyzed']}")
    print(f"🛡️ Total de ameaças: {result['total_threats']}")
    print(f"🔴 Riscos críticos: {result['critical_risks']}")
    print(f"🟠 Riscos altos: {result['high_risks']}")
    print(f"📊 Score de segurança: {result['min_security_score']}/100")
    
    if result['failed_thresholds']:
        print("\n❌ THRESHOLDS FALHADOS:")
        for threshold in result['failed_thresholds']:
            print(f"   • {threshold}")
    
    # Exit code baseado no sucesso
    sys.exit(0 if result['success'] else 1)

if __name__ == "__main__":
    main()
