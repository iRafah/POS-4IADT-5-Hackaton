import json
import os
from datetime import datetime
from typing import Dict, List, Any
from jinja2 import Template

class ReportGenerator:
    """Classe para geração de relatórios de modelagem de ameaças"""
    
    def __init__(self):
        self.reports_folder = "reports"
        os.makedirs(self.reports_folder, exist_ok=True)
    
    def generate_html_report(self, analysis_data: Dict[str, Any], 
                           threats_data: Dict[str, Any], 
                           vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera relatório HTML completo"""
        
        # Template HTML para o relatório
        html_template = """
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Relatório de Modelagem de Ameaças - STRIDE</title>
            <style>
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    margin: 0;
                    padding: 20px;
                    background-color: #f5f5f5;
                }
                .container {
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 0 20px rgba(0,0,0,0.1);
                }
                .header {
                    text-align: center;
                    border-bottom: 3px solid #2c3e50;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }
                .header h1 {
                    color: #2c3e50;
                    margin: 0;
                    font-size: 2.5em;
                }
                .header p {
                    color: #7f8c8d;
                    margin: 10px 0 0 0;
                    font-size: 1.1em;
                }
                .section {
                    margin-bottom: 40px;
                }
                .section h2 {
                    color: #34495e;
                    border-left: 4px solid #3498db;
                    padding-left: 15px;
                    margin-bottom: 20px;
                }
                .section h3 {
                    color: #2c3e50;
                    margin-top: 25px;
                    margin-bottom: 15px;
                }
                .component-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }
                .component-card {
                    border: 1px solid #ddd;
                    border-radius: 8px;
                    padding: 20px;
                    background: #f9f9f9;
                    transition: transform 0.2s;
                }
                .component-card:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                }
                .threat-table {
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }
                .threat-table th,
                .threat-table td {
                    border: 1px solid #ddd;
                    padding: 12px;
                    text-align: left;
                }
                .threat-table th {
                    background-color: #34495e;
                    color: white;
                    font-weight: bold;
                }
                .threat-table tr:nth-child(even) {
                    background-color: #f2f2f2;
                }
                .risk-critical { background-color: #e74c3c !important; color: white; }
                .risk-high { background-color: #f39c12 !important; color: white; }
                .risk-medium { background-color: #f1c40f !important; color: black; }
                .risk-low { background-color: #27ae60 !important; color: white; }
                .summary-stats {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    margin: 20px 0;
                }
                .stat-card {
                    text-align: center;
                    padding: 20px;
                    border-radius: 8px;
                    color: white;
                    font-weight: bold;
                }
                .stat-critical { background-color: #e74c3c; }
                .stat-high { background-color: #f39c12; }
                .stat-medium { background-color: #f1c40f; color: black; }
                .stat-low { background-color: #27ae60; }
                .countermeasure-list {
                    background: #ecf0f1;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 10px 0;
                }
                .countermeasure-list h4 {
                    margin-top: 0;
                    color: #2c3e50;
                }
                .functionality-analysis {
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 20px 0;
                }
                .functionality-item {
                    margin-bottom: 25px;
                    padding: 15px;
                    background: white;
                    border-radius: 6px;
                    border-left: 4px solid #3498db;
                }
                .functionality-item h3 {
                    margin-top: 0;
                    color: #2c3e50;
                    font-size: 1.1em;
                }
                .functionality-item p {
                    margin: 8px 0;
                    color: #555;
                }
                .system-description {
                    background: #ffffff;
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid #e1e8ed;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .system-description p {
                    font-size: 1.1em;
                    line-height: 1.6;
                    color: #2c3e50;
                    margin: 0;
                    text-align: justify;
                }
                .diagrams-section {
                    margin: 30px 0;
                }
                .diagram-container {
                    margin: 20px 0;
                    padding: 20px;
                    border: 1px solid #ddd;
                    border-radius: 8px;
                    background: #f9f9f9;
                }
                .diagram-title {
                    font-size: 1.3em;
                    font-weight: bold;
                    color: #2c3e50;
                    margin-bottom: 15px;
                    text-align: center;
                }
                .diagram-comparison {
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 20px;
                    margin: 20px 0;
                }
                .diagram-original, .diagram-corrected {
                    text-align: center;
                }
                .diagram-original h4, .diagram-corrected h4 {
                    color: #34495e;
                    margin-bottom: 10px;
                }
                .diagram-image {
                    max-width: 100%;
                    height: auto;
                    border: 1px solid #ccc;
                    border-radius: 5px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .diagram-html {
                    width: 100%;
                    height: 400px;
                    border: 1px solid #ccc;
                    border-radius: 5px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .diagram-single {
                    text-align: center;
                    margin: 20px 0;
                }
                .diagram-single h4 {
                    color: #34495e;
                    margin-bottom: 10px;
                }
                .functionality-item ul {
                    margin: 8px 0;
                    padding-left: 20px;
                }
                .functionality-item li {
                    margin: 5px 0;
                    color: #555;
                }
                .footer {
                    text-align: center;
                    margin-top: 40px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    color: #7f8c8d;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Relatório de Modelagem de Ameaças</h1>
                    <p>Análise STRIDE - {{ report_date }}</p>
                </div>

                <div class="section">
                    <h2>1. Resumo Executivo</h2>
                    <div class="summary-stats">
                        <div class="stat-card stat-critical">
                            <h3>{{ summary.critical_risks }}</h3>
                            <p>Riscos Críticos</p>
                        </div>
                        <div class="stat-card stat-high">
                            <h3>{{ summary.high_risks }}</h3>
                            <p>Riscos Altos</p>
                        </div>
                        <div class="stat-card stat-medium">
                            <h3>{{ summary.medium_risks }}</h3>
                            <p>Riscos Médios</p>
                        </div>
                        <div class="stat-card stat-low">
                            <h3>{{ summary.low_risks }}</h3>
                            <p>Riscos Baixos</p>
                        </div>
                    </div>
                    <p><strong>Total de Ameaças Identificadas:</strong> {{ summary.total_threats }}</p>
                </div>

                <div class="section">
                    <h2>2. Arquitetura Analisada</h2>
                    <h3>Componentes Identificados</h3>
                    <div class="component-grid">
                        {% for component in components %}
                        <div class="component-card">
                            <h4>{{ component.name }}</h4>
                            <p><strong>Tipo:</strong> {{ component.type }}</p>
                            <p><strong>Descrição:</strong> {{ component.description }}</p>
                            {% if component.connections %}
                            <p><strong>Conexões:</strong> {{ component.connections | join(', ') }}</p>
                            {% endif %}
                        </div>
                        {% endfor %}
                    </div>
                </div>

                {% if functionality_analysis %}
                <div class="section">
                    <h2>🧠 Funcionalidade do Sistema</h2>
                    <div class="functionality-analysis">
                        {% if functionality_analysis.system_description %}
                        <div class="functionality-item">
                            <h3>📋 Descrição Detalhada do Sistema</h3>
                            <div class="system-description">
                                <p>{{ functionality_analysis.system_description }}</p>
                            </div>
                        </div>
                        {% else %}
                        <!-- Fallback para formato antigo -->
                        <div class="functionality-item">
                            <h3>🎯 Propósito do Sistema</h3>
                            <p>{{ functionality_analysis.system_purpose or 'Não identificado' }}</p>
                        </div>
                        
                        <div class="functionality-item">
                            <h3>🏗️ Tipo de Arquitetura</h3>
                            <p>{{ functionality_analysis.architecture_type or 'Não identificado' }}</p>
                        </div>
                        
                        <div class="functionality-item">
                            <h3>💼 Domínio de Negócio</h3>
                            <p>{{ functionality_analysis.business_domain or 'Não identificado' }}</p>
                        </div>
                        
                        <div class="functionality-item">
                            <h3>🔄 Fluxo de Dados</h3>
                            <p>{{ functionality_analysis.data_flow or 'Não identificado' }}</p>
                        </div>
                        
                        {% if functionality_analysis.component_functions %}
                        <div class="functionality-item">
                            <h3>⚙️ Funções dos Componentes</h3>
                            <ul>
                                {% for component, function in functionality_analysis.component_functions.items() %}
                                <li><strong>{{ component }}:</strong> {{ function }}</li>
                                {% endfor %}
                            </ul>
                        </div>
                        {% endif %}
                        
                        {% if functionality_analysis.key_processes %}
                        <div class="functionality-item">
                            <h3>🔧 Processos Principais</h3>
                            <ul>
                                {% for process in functionality_analysis.key_processes %}
                                <li>{{ process }}</li>
                                {% endfor %}
                            </ul>
                        </div>
                        {% endif %}
                        
                        {% if functionality_analysis.user_types %}
                        <div class="functionality-item">
                            <h3>👥 Tipos de Usuários</h3>
                            <ul>
                                {% for user_type in functionality_analysis.user_types %}
                                <li>{{ user_type }}</li>
                                {% endfor %}
                            </ul>
                        </div>
                        {% endif %}
                        
                        <div class="functionality-item">
                            <h3>💡 Valor de Negócio</h3>
                            <p>{{ functionality_analysis.business_value or 'Não identificado' }}</p>
                        </div>
                        {% endif %}
                    </div>
                </div>
                {% endif %}

                {% if diagrams %}
                <div class="section">
                    <h2>📊 Diagramas de Arquitetura</h2>
                    <div class="diagrams-section">
                        {% for diagram in diagrams %}
                        <div class="diagram-container">
                            <div class="diagram-title">Diagrama {{ loop.index }}</div>
                            
                            {% if diagram.original_s3_url and diagram.corrected_s3_url %}
                            <!-- Comparação Original vs Corrigido -->
                            <div class="diagram-comparison">
                                <div class="diagram-original">
                                    <h4>🔍 Diagrama Original</h4>
                                    <img src="{{ diagram.original_s3_url }}" alt="Diagrama Original" class="diagram-image">
                                </div>
                                <div class="diagram-corrected">
                                    <h4>✅ Diagrama Corrigido</h4>
                                    <iframe src="{{ diagram.corrected_s3_url }}" class="diagram-html"></iframe>
                                </div>
                            </div>
                            {% elif diagram.original_path %}
                            <!-- Apenas Original -->
                            <div class="diagram-single">
                                <h4>🔍 Diagrama Original</h4>
                                {% if diagram.original_s3_url %}
                                    <img src="{{ diagram.original_s3_url }}" alt="Diagrama Original" class="diagram-image">
                                {% elif diagram.original_path.endswith('.html') %}
                                    <iframe src="{{ diagram.original_path }}" class="diagram-html"></iframe>
                                {% else %}
                                    <img src="{{ diagram.original_path }}" alt="Diagrama Original" class="diagram-image">
                                {% endif %}
                            </div>
                            {% elif diagram.corrected_path %}
                            <!-- Apenas Corrigido -->
                            <div class="diagram-single">
                                <h4>✅ Diagrama Corrigido</h4>
                                {% if diagram.corrected_s3_url %}
                                    <iframe src="{{ diagram.corrected_s3_url }}" class="diagram-html"></iframe>
                                {% elif diagram.corrected_path.endswith('.html') %}
                                    <iframe src="{{ diagram.corrected_path }}" class="diagram-html"></iframe>
                                {% else %}
                                    <img src="{{ diagram.corrected_path }}" alt="Diagrama Corrigido" class="diagram-image">
                                {% endif %}
                            </div>
                            {% endif %}
                            
                            {% if diagram.analysis %}
                            <div style="margin-top: 15px; padding: 10px; background: #e8f4f8; border-radius: 5px;">
                                <strong>Análise:</strong> {{ diagram.analysis }}
                            </div>
                            {% endif %}
                        </div>
                        {% endfor %}
                    </div>
                </div>
                {% endif %}

                <div class="section">
                    <h2>3. Análise de Ameaças (STRIDE)</h2>
                    <table class="threat-table">
                        <thead>
                            <tr>
                                <th>Categoria</th>
                                <th>Componente</th>
                                <th>Ameaça</th>
                                <th>Descrição</th>
                                <th>Probabilidade</th>
                                <th>Impacto</th>
                                <th>Nível de Risco</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for threat in threats %}
                            <tr>
                                <td>{{ threat.category }}</td>
                                <td>{{ threat.component }}</td>
                                <td>{{ threat.title }}</td>
                                <td>{{ threat.description }}</td>
                                <td>{{ threat.likelihood }}</td>
                                <td>{{ threat.impact }}</td>
                                <td class="risk-{{ threat.risk_level.lower() }}">{{ threat.risk_level }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>

                <div class="section">
                    <h2>4. Vulnerabilidades e Contramedidas</h2>
                    {% for threat in threats %}
                    <div class="countermeasure-list">
                        <h4>{{ threat.title }} - {{ threat.component }}</h4>
                        <p><strong>Categoria STRIDE:</strong> {{ threat.category }}</p>
                        <p><strong>Nível de Risco:</strong> {{ threat.risk_level }}</p>
                        <p><strong>Descrição:</strong> {{ threat.description }}</p>
                        
                        {% if threat.countermeasures %}
                        <h5>Contramedidas Recomendadas:</h5>
                        <ul>
                            {% for countermeasure in threat.countermeasures %}
                            <li>
                                <strong>{{ countermeasure.name }}</strong> ({{ countermeasure.type }})
                                <br>{{ countermeasure.description }}
                                <br><em>Prioridade: {{ countermeasure.priority }}</em>
                            </li>
                            {% endfor %}
                        </ul>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>

                <div class="section">
                    <h2>5. Recomendações Gerais</h2>
                    <ul>
                        <li>Implementar autenticação multifator em todos os pontos de acesso</li>
                        <li>Configurar logs de auditoria abrangentes</li>
                        <li>Implementar monitoramento de segurança em tempo real</li>
                        <li>Realizar testes de penetração regulares</li>
                        <li>Manter todos os componentes atualizados</li>
                        <li>Implementar princípio do menor privilégio</li>
                        <li>Configurar backup e recuperação de desastres</li>
                    </ul>
                </div>

                <div class="footer">
                    <p>Relatório gerado automaticamente pelo Sistema de Modelagem de Ameaças IA</p>
                    <p>FIAP Software Security - {{ report_date }}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Prepara dados para o template
        template_data = {
            'report_date': datetime.now().strftime('%d/%m/%Y %H:%M'),
            'components': analysis_data.get('components', []),
            'threats': threats_data.get('threats', []),
            'summary': threats_data.get('summary', {}),
            'vulnerabilities': vulnerabilities_data.get('vulnerabilities', []),
            'functionality_analysis': analysis_data.get('functionality_analysis', {}),
            'diagrams': analysis_data.get('diagrams', [])
        }
        
        # Gera HTML
        template = Template(html_template)
        html_content = template.render(**template_data)
        
        # Salva arquivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"threat_modeling_report_{timestamp}.html"
        filepath = os.path.join(self.reports_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filepath
    
    def generate_json_report(self, analysis_data: Dict[str, Any], 
                           threats_data: Dict[str, Any], 
                           vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera relatório em formato JSON"""
        
        report_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'version': '1.0',
                'tool': 'FIAP Threat Modeling AI'
            },
            'architecture_analysis': analysis_data,
            'threat_analysis': threats_data,
            'vulnerability_analysis': vulnerabilities_data
        }
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"threat_modeling_report_{timestamp}.json"
        filepath = os.path.join(self.reports_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return filepath
