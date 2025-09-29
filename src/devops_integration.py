#!/usr/bin/env python3
"""
Integração DevOps Avançada para FIAP Threat Modeling AI
Integração com Jenkins, GitLab CI, Terraform, Kubernetes, Docker
"""

import os
import json
import yaml
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional
import subprocess
import tempfile

class DevOpsIntegration:
    """Integração avançada com ferramentas DevOps"""
    
    def __init__(self):
        self.integrations_folder = "devops_integrations"
        os.makedirs(self.integrations_folder, exist_ok=True)
    
    def integrate_jenkins(self, jenkins_url: str, job_name: str, 
                         analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Integração com Jenkins"""
        
        # Cria pipeline Jenkins para análise de segurança
        pipeline_script = self.generate_jenkins_pipeline(analysis_data)
        
        # Configura webhook para notificações
        webhook_config = {
            'url': f"{jenkins_url}/job/{job_name}/build",
            'triggers': ['git_push', 'schedule'],
            'notifications': ['slack', 'email']
        }
        
        return {
            'pipeline_script': pipeline_script,
            'webhook_config': webhook_config,
            'status': 'configured'
        }
    
    def integrate_gitlab_ci(self, project_id: str, 
                           analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Integração com GitLab CI/CD"""
        
        # Gera .gitlab-ci.yml para análise de segurança
        gitlab_ci_config = self.generate_gitlab_ci_config(analysis_data)
        
        # Configura variáveis de ambiente
        env_vars = {
            'THREAT_MODELING_API_URL': 'http://localhost:5000',
            'SECURITY_THRESHOLD': '70',
            'SLACK_WEBHOOK_URL': os.getenv('SLACK_WEBHOOK_URL', '')
        }
        
        return {
            'gitlab_ci_config': gitlab_ci_config,
            'environment_variables': env_vars,
            'status': 'configured'
        }
    
    def analyze_terraform_security(self, terraform_files: List[str]) -> Dict[str, Any]:
        """Analisa segurança de arquivos Terraform"""
        
        security_issues = []
        
        for tf_file in terraform_files:
            with open(tf_file, 'r') as f:
                content = f.read()
            
            # Verifica configurações de segurança
            issues = self.check_terraform_security(content, tf_file)
            security_issues.extend(issues)
        
        return {
            'total_files': len(terraform_files),
            'security_issues': security_issues,
            'critical_issues': [i for i in security_issues if i['severity'] == 'critical'],
            'high_issues': [i for i in security_issues if i['severity'] == 'high']
        }
    
    def analyze_kubernetes_security(self, k8s_manifests: List[str]) -> Dict[str, Any]:
        """Analisa segurança de manifestos Kubernetes"""
        
        security_issues = []
        
        for manifest in k8s_manifests:
            with open(manifest, 'r') as f:
                content = f.read()
            
            # Verifica configurações de segurança do K8s
            issues = self.check_kubernetes_security(content, manifest)
            security_issues.extend(issues)
        
        return {
            'total_manifests': len(k8s_manifests),
            'security_issues': security_issues,
            'critical_issues': [i for i in security_issues if i['severity'] == 'critical']
        }
    
    def analyze_docker_security(self, dockerfile_path: str) -> Dict[str, Any]:
        """Analisa segurança de Dockerfile"""
        
        with open(dockerfile_path, 'r') as f:
            content = f.read()
        
        security_issues = self.check_dockerfile_security(content)
        
        return {
            'dockerfile_path': dockerfile_path,
            'security_issues': security_issues,
            'recommendations': self.generate_docker_recommendations(security_issues)
        }
    
    def generate_jenkins_pipeline(self, analysis_data: Dict[str, Any]) -> str:
        """Gera pipeline Jenkins para análise de segurança"""
        
        return f"""
pipeline {{
    agent any
    
    environment {{
        THREAT_MODELING_API = 'http://localhost:5000'
        SECURITY_THRESHOLD = '70'
    }}
    
    stages {{
        stage('Checkout') {{
            steps {{
                checkout scm
            }}
        }}
        
        stage('Security Analysis') {{
            steps {{
                script {{
                    // Executa análise de threat modeling
                    sh '''
                        python3 ci_cd_integration.py --mode directory --directory ./architecture-diagrams
                    '''
                }}
            }}
        }}
        
        stage('Compliance Check') {{
            steps {{
                script {{
                    // Verifica compliance com LGPD, PCI DSS
                    sh '''
                        python3 -c "
                        from src.compliance_analyzer import ComplianceAnalyzer
                        analyzer = ComplianceAnalyzer()
                        result = analyzer.analyze_compliance(analysis_data, threats_data, vulnerabilities_data)
                        print(f'Compliance Score: {{result[\"overall_score\"]:.1%}}')
                        "
                    '''
                }}
            }}
        }}
        
        stage('Security Gate') {{
            steps {{
                script {{
                    // Falha se score de segurança for baixo
                    def securityScore = sh(
                        script: 'python3 -c "from src.dashboard_generator import DashboardGenerator; d = DashboardGenerator(); print(d.calculate_security_score(threats))"',
                        returnStdout: true
                    ).trim() as Integer
                    
                    if (securityScore < Integer.parseInt(env.SECURITY_THRESHOLD)) {{
                        error "Security score {{securityScore}} is below threshold {{env.SECURITY_THRESHOLD}}"
                    }}
                }}
            }}
        }}
    }}
    
    post {{
        always {{
            // Envia notificação
            slackSend (
                channel: '#security',
                message: "Security analysis completed for ${{env.JOB_NAME}} - Build #${{env.BUILD_NUMBER}}"
            )
        }}
        failure {{
            // Notifica falha
            slackSend (
                channel: '#security-alerts',
                message: "Security analysis FAILED for ${{env.JOB_NAME}} - Build #${{env.BUILD_NUMBER}}"
            )
        }}
    }}
}}
"""
    
    def generate_gitlab_ci_config(self, analysis_data: Dict[str, Any]) -> str:
        """Gera configuração GitLab CI/CD"""
        
        return f"""
stages:
  - security-analysis
  - compliance-check
  - security-gate

variables:
  THREAT_MODELING_API: "http://localhost:5000"
  SECURITY_THRESHOLD: "70"

security-analysis:
  stage: security-analysis
  image: python:3.9
  script:
    - pip install -r requirements.txt
    - python3 ci_cd_integration.py --mode directory --directory ./architecture-diagrams
  artifacts:
    reports:
      junit: security-report.xml
    paths:
      - security-reports/
  only:
    - main
    - develop

compliance-check:
  stage: compliance-check
  image: python:3.9
  script:
    - python3 -c "
      from src.compliance_analyzer import ComplianceAnalyzer
      analyzer = ComplianceAnalyzer()
      result = analyzer.analyze_compliance(analysis_data, threats_data, vulnerabilities_data)
      print(f'Compliance Score: {{result[\"overall_score\"]:.1%}}')
      "
  dependencies:
    - security-analysis

security-gate:
  stage: security-gate
  image: python:3.9
  script:
    - |
      SECURITY_SCORE=$(python3 -c "
      from src.dashboard_generator import DashboardGenerator
      d = DashboardGenerator()
      print(d.calculate_security_score(threats))
      ")
      if [ $SECURITY_SCORE -lt $SECURITY_THRESHOLD ]; then
        echo "Security score $SECURITY_SCORE is below threshold $SECURITY_THRESHOLD"
        exit 1
      fi
  dependencies:
    - compliance-check

notify-security-team:
  stage: security-gate
  script:
    - echo "Security analysis completed successfully"
  when: on_success
  only:
    - main
"""
    
    def check_terraform_security(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """Verifica configurações de segurança no Terraform"""
        
        issues = []
        
        # Verifica se há recursos sem tags de segurança
        if 'resource "' in content and 'tags' not in content:
            issues.append({
                'file': filename,
                'line': 1,
                'severity': 'medium',
                'rule': 'missing_security_tags',
                'message': 'Resource missing security tags',
                'recommendation': 'Add security tags to all resources'
            })
        
        # Verifica se há recursos públicos sem restrições
        if 'aws_s3_bucket' in content and 'public_access_block' not in content:
            issues.append({
                'file': filename,
                'line': 1,
                'severity': 'high',
                'rule': 'public_s3_bucket',
                'message': 'S3 bucket without public access block',
                'recommendation': 'Enable public access block for S3 buckets'
            })
        
        # Verifica se há recursos sem criptografia
        if 'aws_db_instance' in content and 'storage_encrypted' not in content:
            issues.append({
                'file': filename,
                'line': 1,
                'severity': 'high',
                'rule': 'unencrypted_database',
                'message': 'Database instance without encryption',
                'recommendation': 'Enable storage encryption for database instances'
            })
        
        return issues
    
    def check_kubernetes_security(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """Verifica configurações de segurança no Kubernetes"""
        
        issues = []
        
        try:
            manifest = yaml.safe_load(content)
        except yaml.YAMLError:
            return issues
        
        # Verifica se há containers rodando como root
        if 'spec' in manifest and 'containers' in manifest['spec']:
            for container in manifest['spec']['containers']:
                if 'securityContext' not in container:
                    issues.append({
                        'file': filename,
                        'line': 1,
                        'severity': 'medium',
                        'rule': 'missing_security_context',
                        'message': 'Container missing security context',
                        'recommendation': 'Add security context to container'
                    })
        
        # Verifica se há recursos sem limites de recursos
        if 'spec' in manifest and 'containers' in manifest['spec']:
            for container in manifest['spec']['containers']:
                if 'resources' not in container:
                    issues.append({
                        'file': filename,
                        'line': 1,
                        'severity': 'medium',
                        'rule': 'missing_resource_limits',
                        'message': 'Container missing resource limits',
                        'recommendation': 'Add resource limits to container'
                    })
        
        return issues
    
    def check_dockerfile_security(self, content: str) -> List[Dict[str, Any]]:
        """Verifica configurações de segurança no Dockerfile"""
        
        issues = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            
            # Verifica se está rodando como root
            if line.startswith('USER root') or (line.startswith('RUN') and 'sudo' in line):
                issues.append({
                    'line': i,
                    'severity': 'medium',
                    'rule': 'running_as_root',
                    'message': 'Running as root user',
                    'recommendation': 'Use non-root user in container'
                })
            
            # Verifica se há comandos inseguros
            if line.startswith('RUN') and any(cmd in line for cmd in ['wget', 'curl', 'apt-get update']):
                issues.append({
                    'line': i,
                    'severity': 'low',
                    'rule': 'insecure_commands',
                    'message': 'Using potentially insecure commands',
                    'recommendation': 'Use specific versions and verify checksums'
                })
            
            # Verifica se há exposição de portas desnecessárias
            if line.startswith('EXPOSE') and '80' in line:
                issues.append({
                    'line': i,
                    'severity': 'low',
                    'rule': 'exposed_port',
                    'message': 'Exposing port 80',
                    'recommendation': 'Consider using HTTPS (port 443)'
                })
        
        return issues
    
    def generate_docker_recommendations(self, issues: List[Dict[str, Any]]) -> List[str]:
        """Gera recomendações para Dockerfile"""
        
        recommendations = [
            "Use multi-stage builds to reduce image size",
            "Use specific base image tags instead of 'latest'",
            "Run as non-root user",
            "Use .dockerignore to exclude unnecessary files",
            "Minimize the number of layers",
            "Use health checks",
            "Don't store secrets in the image"
        ]
        
        return recommendations
    
    def create_security_pipeline(self, project_type: str, 
                               analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria pipeline de segurança personalizado"""
        
        pipelines = {
            'web_app': self.create_web_app_pipeline(analysis_data),
            'microservices': self.create_microservices_pipeline(analysis_data),
            'data_pipeline': self.create_data_pipeline(analysis_data),
            'mobile_app': self.create_mobile_app_pipeline(analysis_data)
        }
        
        return pipelines.get(project_type, {})
    
    def create_web_app_pipeline(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria pipeline para aplicação web"""
        
        return {
            'jenkins': self.generate_jenkins_pipeline(analysis_data),
            'gitlab_ci': self.generate_gitlab_ci_config(analysis_data),
            'github_actions': self.generate_github_actions(analysis_data),
            'azure_devops': self.generate_azure_devops_pipeline(analysis_data)
        }
    
    def create_microservices_pipeline(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria pipeline para microserviços"""
        
        # Pipeline específico para microserviços
        return {
            'jenkins': self.generate_jenkins_pipeline(analysis_data),
            'gitlab_ci': self.generate_gitlab_ci_config(analysis_data),
            'kubernetes_security': self.analyze_kubernetes_security([]),
            'docker_security': self.analyze_docker_security('Dockerfile')
        }
    
    def create_data_pipeline(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria pipeline para pipeline de dados"""
        
        return {
            'jenkins': self.generate_jenkins_pipeline(analysis_data),
            'gitlab_ci': self.generate_gitlab_ci_config(analysis_data),
            'data_security_checks': self.generate_data_security_checks()
        }
    
    def create_mobile_app_pipeline(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria pipeline para aplicativo mobile"""
        
        return {
            'jenkins': self.generate_jenkins_pipeline(analysis_data),
            'gitlab_ci': self.generate_gitlab_ci_config(analysis_data),
            'mobile_security_checks': self.generate_mobile_security_checks()
        }
    
    def generate_github_actions(self, analysis_data: Dict[str, Any]) -> str:
        """Gera workflow GitHub Actions"""
        
        return f"""
name: Security Analysis

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  security-analysis:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run security analysis
      run: |
        python3 ci_cd_integration.py --mode directory --directory ./architecture-diagrams
    
    - name: Run compliance check
      run: |
        python3 -c "
        from src.compliance_analyzer import ComplianceAnalyzer
        analyzer = ComplianceAnalyzer()
        result = analyzer.analyze_compliance(analysis_data, threats_data, vulnerabilities_data)
        print(f'Compliance Score: {{result[\"overall_score\"]:.1%}}')
        "
    
    - name: Security gate
      run: |
        SECURITY_SCORE=$(python3 -c "
        from src.dashboard_generator import DashboardGenerator
        d = DashboardGenerator()
        print(d.calculate_security_score(threats))
        ")
        if [ $SECURITY_SCORE -lt 70 ]; then
          echo "Security score $SECURITY_SCORE is below threshold 70"
          exit 1
        fi
    
    - name: Upload security report
      uses: actions/upload-artifact@v2
      with:
        name: security-report
        path: security-reports/
"""
    
    def generate_azure_devops_pipeline(self, analysis_data: Dict[str, Any]) -> str:
        """Gera pipeline Azure DevOps"""
        
        return f"""
trigger:
- main
- develop

pool:
  vmImage: 'ubuntu-latest'

stages:
- stage: SecurityAnalysis
  displayName: 'Security Analysis'
  jobs:
  - job: SecurityJob
    displayName: 'Run Security Analysis'
    steps:
    - task: UsePythonVersion@0
      inputs:
        versionSpec: '3.9'
      displayName: 'Use Python 3.9'
    
    - script: |
        pip install -r requirements.txt
      displayName: 'Install dependencies'
    
    - script: |
        python3 ci_cd_integration.py --mode directory --directory ./architecture-diagrams
      displayName: 'Run security analysis'
    
    - script: |
        python3 -c "
        from src.compliance_analyzer import ComplianceAnalyzer
        analyzer = ComplianceAnalyzer()
        result = analyzer.analyze_compliance(analysis_data, threats_data, vulnerabilities_data)
        print(f'Compliance Score: {{result[\"overall_score\"]:.1%}}')
        "
      displayName: 'Run compliance check'
    
    - script: |
        SECURITY_SCORE=$(python3 -c "
        from src.dashboard_generator import DashboardGenerator
        d = DashboardGenerator()
        print(d.calculate_security_score(threats))
        ")
        if [ $SECURITY_SCORE -lt 70 ]; then
          echo "Security score $SECURITY_SCORE is below threshold 70"
          exit 1
        fi
      displayName: 'Security gate'
"""
    
    def generate_data_security_checks(self) -> List[Dict[str, Any]]:
        """Gera verificações de segurança para pipeline de dados"""
        
        return [
            {
                'check': 'data_encryption',
                'description': 'Verify data encryption in transit and at rest',
                'severity': 'high'
            },
            {
                'check': 'access_controls',
                'description': 'Verify proper access controls for data',
                'severity': 'high'
            },
            {
                'check': 'data_classification',
                'description': 'Verify data classification and handling',
                'severity': 'medium'
            },
            {
                'check': 'audit_logging',
                'description': 'Verify audit logging for data access',
                'severity': 'medium'
            }
        ]
    
    def generate_mobile_security_checks(self) -> List[Dict[str, Any]]:
        """Gera verificações de segurança para aplicativo mobile"""
        
        return [
            {
                'check': 'certificate_pinning',
                'description': 'Verify certificate pinning implementation',
                'severity': 'high'
            },
            {
                'check': 'secure_storage',
                'description': 'Verify secure storage of sensitive data',
                'severity': 'high'
            },
            {
                'check': 'code_obfuscation',
                'description': 'Verify code obfuscation',
                'severity': 'medium'
            },
            {
                'check': 'runtime_protection',
                'description': 'Verify runtime protection mechanisms',
                'severity': 'medium'
            }
        ]
