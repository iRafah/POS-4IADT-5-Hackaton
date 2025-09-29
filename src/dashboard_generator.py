#!/usr/bin/env python3
"""
Dashboard Executivo + Analytics para FIAP Threat Modeling AI
Gera dashboards interativos com métricas de segurança, gráficos e KPIs
"""

import os
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

class DashboardGenerator:
    """Gerador de dashboards executivos e analytics"""
    
    def __init__(self):
        self.dashboards_folder = "dashboards"
        self.db_path = "analytics.db"
        os.makedirs(self.dashboards_folder, exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Inicializa banco de dados para analytics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de análises
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                filename TEXT,
                components_count INTEGER,
                threats_count INTEGER,
                vulnerabilities_count INTEGER,
                security_score INTEGER,
                critical_risks INTEGER,
                high_risks INTEGER,
                medium_risks INTEGER,
                low_risks INTEGER,
                architecture_type TEXT,
                analysis_duration REAL,
                user_id TEXT,
                project_id TEXT
            )
        ''')
        
        # Tabela de métricas de segurança
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS security_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER,
                metric_name TEXT,
                metric_value REAL,
                metric_category TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES analyses (id)
            )
        ''')
        
        # Tabela de tendências
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                total_analyses INTEGER,
                avg_security_score REAL,
                total_threats INTEGER,
                total_critical_risks INTEGER,
                total_high_risks INTEGER,
                total_medium_risks INTEGER,
                total_low_risks INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_analysis_data(self, analysis_data: Dict[str, Any], 
                          threats_data: Dict[str, Any], 
                          vulnerabilities_data: Dict[str, Any],
                          filename: str = None,
                          user_id: str = None,
                          project_id: str = None,
                          analysis_duration: float = None) -> int:
        """Salva dados de análise no banco de dados"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Extrai métricas
        components_count = len(analysis_data.get('components', []))
        threats = threats_data.get('threats', [])
        threats_count = len(threats)
        vulnerabilities = vulnerabilities_data.get('vulnerabilities', [])
        vulnerabilities_count = len(vulnerabilities)
        
        # Calcula score de segurança
        security_score = self.calculate_security_score(threats)
        
        # Conta riscos por nível
        critical_risks = sum(1 for t in threats if t.get('risk_level', '').lower() == 'critical')
        high_risks = sum(1 for t in threats if t.get('risk_level', '').lower() == 'high')
        medium_risks = sum(1 for t in threats if t.get('risk_level', '').lower() == 'medium')
        low_risks = sum(1 for t in threats if t.get('risk_level', '').lower() == 'low')
        
        # Insere análise
        cursor.execute('''
            INSERT INTO analyses (
                filename, components_count, threats_count, vulnerabilities_count,
                security_score, critical_risks, high_risks, medium_risks, low_risks,
                architecture_type, analysis_duration, user_id, project_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            filename, components_count, threats_count, vulnerabilities_count,
            security_score, critical_risks, high_risks, medium_risks, low_risks,
            analysis_data.get('architecture_type', 'Unknown'), analysis_duration, user_id, project_id
        ))
        
        analysis_id = cursor.lastrowid
        
        # Salva métricas detalhadas
        self.save_detailed_metrics(cursor, analysis_id, analysis_data, threats_data, vulnerabilities_data)
        
        conn.commit()
        conn.close()
        
        return analysis_id
    
    def save_detailed_metrics(self, cursor, analysis_id: int, 
                             analysis_data: Dict[str, Any], 
                             threats_data: Dict[str, Any], 
                             vulnerabilities_data: Dict[str, Any]):
        """Salva métricas detalhadas de segurança"""
        
        # Métricas de componentes
        components = analysis_data.get('components', [])
        component_types = {}
        for comp in components:
            comp_type = comp.get('type', 'unknown')
            component_types[comp_type] = component_types.get(comp_type, 0) + 1
        
        for comp_type, count in component_types.items():
            cursor.execute('''
                INSERT INTO security_metrics (analysis_id, metric_name, metric_value, metric_category)
                VALUES (?, ?, ?, ?)
            ''', (analysis_id, f'component_{comp_type}', count, 'components'))
        
        # Métricas de ameaças por categoria STRIDE
        threats = threats_data.get('threats', [])
        stride_categories = {}
        for threat in threats:
            category = threat.get('category', 'Unknown')
            stride_categories[category] = stride_categories.get(category, 0) + 1
        
        for category, count in stride_categories.items():
            cursor.execute('''
                INSERT INTO security_metrics (analysis_id, metric_name, metric_value, metric_category)
                VALUES (?, ?, ?, ?)
            ''', (analysis_id, f'threat_{category}', count, 'threats'))
        
        # Métricas de vulnerabilidades
        vulnerabilities = vulnerabilities_data.get('vulnerabilities', [])
        vuln_severities = {}
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'Unknown')
            vuln_severities[severity] = vuln_severities.get(severity, 0) + 1
        
        for severity, count in vuln_severities.items():
            cursor.execute('''
                INSERT INTO security_metrics (analysis_id, metric_name, metric_value, metric_category)
                VALUES (?, ?, ?, ?)
            ''', (analysis_id, f'vuln_{severity}', count, 'vulnerabilities'))
    
    def generate_executive_dashboard(self, project_id: str = None, 
                                   start_date: str = None, 
                                   end_date: str = None) -> str:
        """Gera dashboard executivo completo"""
        
        # Busca dados
        data = self.get_analytics_data(project_id, start_date, end_date)
        
        # Cria dashboard HTML
        dashboard_html = self.create_dashboard_html(data)
        
        # Salva dashboard
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"executive_dashboard_{timestamp}.html"
        filepath = os.path.join(self.dashboards_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(dashboard_html)
        
        return filepath
    
    def get_analytics_data(self, project_id: str = None, 
                          start_date: str = None, 
                          end_date: str = None) -> Dict[str, Any]:
        """Busca dados para analytics"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Query base
        query = "SELECT * FROM analyses WHERE 1=1"
        params = []
        
        if project_id:
            query += " AND project_id = ?"
            params.append(project_id)
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)
        
        query += " ORDER BY timestamp DESC"
        
        cursor.execute(query, params)
        analyses = cursor.fetchall()
        
        # Calcula métricas
        total_analyses = len(analyses)
        avg_security_score = sum(a[6] for a in analyses) / total_analyses if total_analyses > 0 else 0
        total_threats = sum(a[3] for a in analyses)
        total_critical = sum(a[7] for a in analyses)
        total_high = sum(a[8] for a in analyses)
        total_medium = sum(a[9] for a in analyses)
        total_low = sum(a[10] for a in analyses)
        
        # Tendências dos últimos 30 dias
        thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT DATE(timestamp) as date, COUNT(*) as count, AVG(security_score) as avg_score
            FROM analyses 
            WHERE timestamp >= ? 
            GROUP BY DATE(timestamp) 
            ORDER BY date
        ''', (thirty_days_ago,))
        trends = cursor.fetchall()
        
        # Top arquiteturas
        cursor.execute('''
            SELECT architecture_type, COUNT(*) as count
            FROM analyses 
            GROUP BY architecture_type 
            ORDER BY count DESC 
            LIMIT 10
        ''')
        top_architectures = cursor.fetchall()
        
        # Distribuição de riscos
        risk_distribution = {
            'Critical': total_critical,
            'High': total_high,
            'Medium': total_medium,
            'Low': total_low
        }
        
        conn.close()
        
        return {
            'total_analyses': total_analyses,
            'avg_security_score': round(avg_security_score, 2),
            'total_threats': total_threats,
            'risk_distribution': risk_distribution,
            'trends': trends,
            'top_architectures': top_architectures,
            'analyses': analyses
        }
    
    def create_dashboard_html(self, data: Dict[str, Any]) -> str:
        """Cria HTML do dashboard executivo"""
        
        # Gera gráficos
        trends_chart = self.create_trends_chart(data['trends'])
        risk_chart = self.create_risk_distribution_chart(data['risk_distribution'])
        architecture_chart = self.create_architecture_chart(data['top_architectures'])
        security_score_gauge = self.create_security_score_gauge(data['avg_security_score'])
        
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>🛡️ FIAP Threat Modeling AI - Dashboard Executivo</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .dashboard-container {{
                    max-width: 1400px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 15px;
                    padding: 30px;
                    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 40px;
                    padding-bottom: 20px;
                    border-bottom: 3px solid #667eea;
                }}
                .header h1 {{
                    color: #2c3e50;
                    margin: 0;
                    font-size: 2.5em;
                }}
                .header p {{
                    color: #7f8c8d;
                    margin: 10px 0 0 0;
                    font-size: 1.2em;
                }}
                .metrics-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 20px;
                    margin-bottom: 40px;
                }}
                .metric-card {{
                    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                    padding: 25px;
                    border-radius: 10px;
                    text-align: center;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    transition: transform 0.3s ease;
                }}
                .metric-card:hover {{
                    transform: translateY(-5px);
                }}
                .metric-value {{
                    font-size: 3em;
                    font-weight: bold;
                    color: #2c3e50;
                    margin: 0;
                }}
                .metric-label {{
                    font-size: 1.1em;
                    color: #7f8c8d;
                    margin: 10px 0 0 0;
                }}
                .charts-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                    gap: 30px;
                    margin-bottom: 40px;
                }}
                .chart-container {{
                    background: white;
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                }}
                .chart-title {{
                    font-size: 1.3em;
                    font-weight: bold;
                    color: #2c3e50;
                    margin-bottom: 20px;
                    text-align: center;
                }}
                .recent-analyses {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 10px;
                    margin-top: 30px;
                }}
                .analysis-item {{
                    background: white;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 8px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                .analysis-info h4 {{
                    margin: 0;
                    color: #2c3e50;
                }}
                .analysis-info p {{
                    margin: 5px 0 0 0;
                    color: #7f8c8d;
                }}
                .score-badge {{
                    padding: 8px 15px;
                    border-radius: 20px;
                    font-weight: bold;
                    color: white;
                }}
                .score-excellent {{ background: #27ae60; }}
                .score-good {{ background: #f39c12; }}
                .score-fair {{ background: #e67e22; }}
                .score-poor {{ background: #e74c3c; }}
            </style>
        </head>
        <body>
            <div class="dashboard-container">
                <div class="header">
                    <h1>🛡️ Dashboard Executivo</h1>
                    <p>FIAP Threat Modeling AI - Analytics e Métricas de Segurança</p>
                </div>
                
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-value">{data['total_analyses']}</div>
                        <div class="metric-label">Total de Análises</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{data['avg_security_score']}</div>
                        <div class="metric-label">Score Médio de Segurança</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{data['total_threats']}</div>
                        <div class="metric-label">Total de Ameaças</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{data['risk_distribution']['Critical']}</div>
                        <div class="metric-label">Riscos Críticos</div>
                    </div>
                </div>
                
                <div class="charts-grid">
                    <div class="chart-container">
                        <div class="chart-title">📈 Tendências de Segurança (30 dias)</div>
                        <div id="trends-chart"></div>
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">🛡️ Distribuição de Riscos</div>
                        <div id="risk-chart"></div>
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">🏗️ Tipos de Arquitetura</div>
                        <div id="architecture-chart"></div>
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">📊 Score de Segurança Atual</div>
                        <div id="security-gauge"></div>
                    </div>
                </div>
                
                <div class="recent-analyses">
                    <h3>📋 Análises Recentes</h3>
                    {self.create_recent_analyses_html(data['analyses'][:10])}
                </div>
            </div>
            
            <script>
                // Gráfico de tendências
                {trends_chart}
                
                // Gráfico de distribuição de riscos
                {risk_chart}
                
                // Gráfico de arquiteturas
                {architecture_chart}
                
                // Gauge de score de segurança
                {security_score_gauge}
            </script>
        </body>
        </html>
        """
        
        return html
    
    def create_trends_chart(self, trends_data):
        """Cria gráfico de tendências"""
        if not trends_data:
            return "document.getElementById('trends-chart').innerHTML = '<p>Nenhum dado disponível</p>';"
        
        dates = [row[0] for row in trends_data]
        counts = [row[1] for row in trends_data]
        scores = [row[2] for row in trends_data]
        
        return f"""
        var trendsData = {{
            x: {dates},
            y: {counts},
            type: 'scatter',
            mode: 'lines+markers',
            name: 'Análises por Dia',
            line: {{color: '#667eea', width: 3}},
            marker: {{size: 8}}
        }};
        
        var trendsLayout = {{
            title: 'Análises Realizadas',
            xaxis: {{title: 'Data'}},
            yaxis: {{title: 'Número de Análises'}},
            showlegend: false
        }};
        
        Plotly.newPlot('trends-chart', [trendsData], trendsLayout);
        """
    
    def create_risk_distribution_chart(self, risk_data):
        """Cria gráfico de distribuição de riscos"""
        labels = list(risk_data.keys())
        values = list(risk_data.values())
        colors = ['#e74c3c', '#e67e22', '#f39c12', '#27ae60']
        
        return f"""
        var riskData = {{
            labels: {labels},
            values: {values},
            type: 'pie',
            marker: {{
                colors: {colors}
            }}
        }};
        
        var riskLayout = {{
            title: 'Distribuição de Riscos',
            showlegend: true
        }};
        
        Plotly.newPlot('risk-chart', [riskData], riskLayout);
        """
    
    def create_architecture_chart(self, arch_data):
        """Cria gráfico de tipos de arquitetura"""
        if not arch_data:
            return "document.getElementById('architecture-chart').innerHTML = '<p>Nenhum dado disponível</p>';"
        
        labels = [row[0] for row in arch_data]
        values = [row[1] for row in arch_data]
        
        return f"""
        var archData = {{
            x: {values},
            y: {labels},
            type: 'bar',
            orientation: 'h',
            marker: {{color: '#667eea'}}
        }};
        
        var archLayout = {{
            title: 'Tipos de Arquitetura Analisados',
            xaxis: {{title: 'Número de Análises'}},
            yaxis: {{title: 'Tipo de Arquitetura'}}
        }};
        
        Plotly.newPlot('architecture-chart', [archData], archLayout);
        """
    
    def create_security_score_gauge(self, score):
        """Cria gauge de score de segurança"""
        return f"""
        var gaugeData = [{{
            domain: {{ x: [0, 1], y: [0, 1] }},
            value: {score},
            title: {{ text: "Score de Segurança" }},
            type: "indicator",
            mode: "gauge+number+delta",
            delta: {{ reference: 80 }},
            gauge: {{
                axis: {{ range: [null, 100] }},
                bar: {{ color: "darkblue" }},
                steps: [
                    {{ range: [0, 50], color: "lightgray" }},
                    {{ range: [50, 80], color: "yellow" }},
                    {{ range: [80, 100], color: "green" }}
                ],
                threshold: {{
                    line: {{ color: "red", width: 4 }},
                    thickness: 0.75,
                    value: 70
                }}
            }}
        }}];
        
        var gaugeLayout = {{
            width: 400,
            height: 300,
            margin: {{ t: 0, b: 0, l: 0, r: 0 }}
        }};
        
        Plotly.newPlot('security-gauge', gaugeData, gaugeLayout);
        """
    
    def create_recent_analyses_html(self, analyses):
        """Cria HTML das análises recentes"""
        if not analyses:
            return "<p>Nenhuma análise encontrada.</p>"
        
        html = ""
        for analysis in analyses:
            score = analysis[6]
            score_class = "score-excellent" if score >= 90 else "score-good" if score >= 75 else "score-fair" if score >= 50 else "score-poor"
            
            html += f"""
            <div class="analysis-item">
                <div class="analysis-info">
                    <h4>{analysis[2] or 'Análise sem nome'}</h4>
                    <p>Componentes: {analysis[3]} | Ameaças: {analysis[4]} | Vulnerabilidades: {analysis[5]}</p>
                    <p>Data: {analysis[1]}</p>
                </div>
                <div class="score-badge {score_class}">
                    {score}
                </div>
            </div>
            """
        
        return html
    
    def calculate_security_score(self, threats):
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
    
    def generate_comparative_report(self, project_ids: List[str]) -> str:
        """Gera relatório comparativo entre projetos"""
        # Implementação futura
        pass
    
    def generate_trend_analysis(self, days: int = 30) -> Dict[str, Any]:
        """Gera análise de tendências"""
        # Implementação futura
        pass
