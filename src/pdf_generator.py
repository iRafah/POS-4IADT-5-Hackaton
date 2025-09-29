import os
from datetime import datetime
from typing import Dict, List, Any
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF

class PDFReportGenerator:
    """Classe para geração de relatórios em PDF"""
    
    def __init__(self):
        self.reports_folder = "reports"
        os.makedirs(self.reports_folder, exist_ok=True)
        
        # Estilos personalizados
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Configura estilos personalizados para o PDF"""
        
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkblue
        ))
        
        # Cabeçalho de seção
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkgreen
        ))
        
        # Texto de risco crítico
        self.styles.add(ParagraphStyle(
            name='CriticalRisk',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.red,
            backColor=colors.lightgrey
        ))
        
        # Texto de risco alto
        self.styles.add(ParagraphStyle(
            name='HighRisk',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.orange
        ))
        
        # Texto de risco médio
        self.styles.add(ParagraphStyle(
            name='MediumRisk',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.darkorange
        ))
        
        # Texto de risco baixo
        self.styles.add(ParagraphStyle(
            name='LowRisk',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.green
        ))
    
    def generate_pdf_report(self, analysis_data: Dict[str, Any], 
                           threats_data: Dict[str, Any], 
                           vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera relatório PDF completo"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"threat_modeling_report_{timestamp}.pdf"
        filepath = os.path.join(self.reports_folder, filename)
        
        # Cria documento PDF
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=72, leftMargin=72, 
                               topMargin=72, bottomMargin=18)
        
        # Lista de elementos do documento
        story = []
        
        # Cabeçalho
        story.append(self.create_header())
        story.append(Spacer(1, 20))
        
        # Resumo executivo
        story.append(self.create_executive_summary(threats_data))
        story.append(Spacer(1, 20))
        
        # Arquitetura analisada
        story.append(self.create_architecture_section(analysis_data))
        story.append(Spacer(1, 20))
        
        # Análise de ameaças
        story.append(self.create_threats_section(threats_data))
        story.append(Spacer(1, 20))
        
        # Vulnerabilidades
        story.append(self.create_vulnerabilities_section(vulnerabilities_data))
        story.append(Spacer(1, 20))
        
        # Contramedidas
        story.append(self.create_countermeasures_section(threats_data))
        story.append(Spacer(1, 20))
        
        # Recomendações
        story.append(self.create_recommendations_section())
        story.append(Spacer(1, 20))
        
        # Gráficos
        story.append(self.create_charts_section(threats_data))
        
        # Constrói o PDF
        try:
            doc.build(story)
        except Exception as e:
            # Se houver erro, tenta construir sem os gráficos
            print(f"⚠️ Erro na construção do PDF: {str(e)}")
            # Remove elementos problemáticos e reconstrói
            simple_story = []
            for element in story:
                if not isinstance(element, Drawing):
                    simple_story.append(element)
            doc.build(simple_story)
        
        return filepath
    
    def create_header(self) -> List:
        """Cria cabeçalho do relatório"""
        elements = []
        
        # Título principal
        elements.append(Paragraph("🛡️ FIAP Threat Modeling AI", self.styles['CustomTitle']))
        elements.append(Paragraph("Relatório de Modelagem de Ameaças", self.styles['CustomSubtitle']))
        elements.append(Paragraph(f"Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}", 
                                 self.styles['Normal']))
        elements.append(Spacer(1, 20))
        
        return elements
    
    def create_executive_summary(self, threats_data: Dict[str, Any]) -> List:
        """Cria resumo executivo"""
        elements = []
        
        elements.append(Paragraph("1. RESUMO EXECUTIVO", self.styles['CustomSubtitle']))
        
        summary = threats_data.get('summary', {})
        total_threats = summary.get('total_threats', 0)
        critical_risks = summary.get('critical_risks', 0)
        high_risks = summary.get('high_risks', 0)
        medium_risks = summary.get('medium_risks', 0)
        low_risks = summary.get('low_risks', 0)
        
        # Calcula score de segurança
        security_score = self.calculate_security_score(threats_data.get('threats', []))
        
        # Tabela de resumo
        summary_data = [
            ['Métrica', 'Valor'],
            ['Total de Ameaças', str(total_threats)],
            ['Riscos Críticos', str(critical_risks)],
            ['Riscos Altos', str(high_risks)],
            ['Riscos Médios', str(medium_risks)],
            ['Riscos Baixos', str(low_risks)],
            ['Score de Segurança', f"{security_score}/100"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 12))
        
        # Interpretação do score
        score_interpretation = self.get_score_interpretation(security_score)
        elements.append(Paragraph(f"<b>Interpretação do Score:</b> {score_interpretation}", 
                                 self.styles['Normal']))
        
        return elements
    
    def create_architecture_section(self, analysis_data: Dict[str, Any]) -> List:
        """Cria seção de arquitetura"""
        elements = []
        
        elements.append(Paragraph("2. ARQUITETURA ANALISADA", self.styles['CustomSubtitle']))
        
        components = analysis_data.get('components', [])
        if components:
            elements.append(Paragraph(f"<b>Total de Componentes:</b> {len(components)}", 
                                     self.styles['Normal']))
            elements.append(Paragraph(f"<b>Tipo de Arquitetura:</b> {analysis_data.get('architecture_type', 'N/A')}", 
                                     self.styles['Normal']))
            elements.append(Spacer(1, 12))
            
            # Tabela de componentes
            comp_data = [['Componente', 'Tipo', 'Descrição']]
            for comp in components[:10]:  # Limita a 10 componentes
                comp_data.append([
                    comp.get('name', 'N/A'),
                    comp.get('type', 'N/A'),
                    comp.get('description', 'N/A')[:50] + '...' if len(comp.get('description', '')) > 50 else comp.get('description', 'N/A')
                ])
            
            comp_table = Table(comp_data, colWidths=[1.5*inch, 1*inch, 2.5*inch])
            comp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8)
            ]))
            
            elements.append(comp_table)
        else:
            elements.append(Paragraph("Nenhum componente identificado.", self.styles['Normal']))
        
        return elements
    
    def create_threats_section(self, threats_data: Dict[str, Any]) -> List:
        """Cria seção de ameaças"""
        elements = []
        
        elements.append(Paragraph("3. ANÁLISE DE AMEAÇAS (STRIDE)", self.styles['CustomSubtitle']))
        
        threats = threats_data.get('threats', [])
        if threats:
            # Tabela de ameaças
            threat_data = [['Categoria', 'Componente', 'Ameaça', 'Risco', 'Descrição']]
            for threat in threats:
                risk_style = self.get_risk_style(threat.get('risk_level', 'low'))
                threat_data.append([
                    threat.get('category', 'N/A'),
                    threat.get('component', 'N/A'),
                    threat.get('title', 'N/A'),
                    threat.get('risk_level', 'N/A'),
                    threat.get('description', 'N/A')[:100] + '...' if len(threat.get('description', '')) > 100 else threat.get('description', 'N/A')
                ])
            
            threat_table = Table(threat_data, colWidths=[0.8*inch, 1*inch, 1.2*inch, 0.8*inch, 2.2*inch])
            threat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 7)
            ]))
            
            elements.append(threat_table)
        else:
            elements.append(Paragraph("Nenhuma ameaça identificada.", self.styles['Normal']))
        
        return elements
    
    def create_vulnerabilities_section(self, vulnerabilities_data: Dict[str, Any]) -> List:
        """Cria seção de vulnerabilidades"""
        elements = []
        
        elements.append(Paragraph("4. VULNERABILIDADES IDENTIFICADAS", self.styles['CustomSubtitle']))
        
        vulnerabilities = vulnerabilities_data.get('vulnerabilities', [])
        if vulnerabilities:
            vuln_data = [['Vulnerabilidade', 'Severidade', 'CVSS', 'Descrição']]
            for vuln in vulnerabilities:
                vuln_data.append([
                    vuln.get('name', 'N/A'),
                    vuln.get('severity', 'N/A'),
                    str(vuln.get('cvss_score', 'N/A')),
                    vuln.get('description', 'N/A')[:80] + '...' if len(vuln.get('description', '')) > 80 else vuln.get('description', 'N/A')
                ])
            
            vuln_table = Table(vuln_data, colWidths=[1.5*inch, 1*inch, 0.8*inch, 2.7*inch])
            vuln_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 7)
            ]))
            
            elements.append(vuln_table)
        else:
            elements.append(Paragraph("Nenhuma vulnerabilidade identificada.", self.styles['Normal']))
        
        return elements
    
    def create_countermeasures_section(self, threats_data: Dict[str, Any]) -> List:
        """Cria seção de contramedidas"""
        elements = []
        
        elements.append(Paragraph("5. CONTRAMEDIDAS RECOMENDADAS", self.styles['CustomSubtitle']))
        
        # Contramedidas genéricas baseadas nas ameaças
        countermeasures = [
            "Implementar autenticação multifator (MFA) em todos os pontos de acesso",
            "Configurar logs de auditoria abrangentes e centralizados",
            "Implementar monitoramento de segurança em tempo real (SIEM)",
            "Realizar testes de penetração regulares",
            "Manter todos os componentes atualizados com as últimas correções",
            "Implementar princípio do menor privilégio",
            "Configurar backup e recuperação de desastres",
            "Implementar criptografia de dados em trânsito e em repouso",
            "Configurar rate limiting e proteção contra DDoS",
            "Estabelecer plano de resposta a incidentes de segurança"
        ]
        
        for i, countermeasure in enumerate(countermeasures, 1):
            elements.append(Paragraph(f"{i}. {countermeasure}", self.styles['Normal']))
        
        return elements
    
    def create_recommendations_section(self) -> List:
        """Cria seção de recomendações"""
        elements = []
        
        elements.append(Paragraph("6. RECOMENDAÇÕES GERAIS", self.styles['CustomSubtitle']))
        
        recommendations = [
            "Estabelecer um programa de segurança contínua",
            "Treinar equipe em práticas de segurança",
            "Implementar revisões regulares de arquitetura",
            "Criar políticas de segurança claras e documentadas",
            "Estabelecer métricas de segurança e KPIs",
            "Implementar governança de segurança",
            "Realizar avaliações de risco periódicas",
            "Manter documentação de segurança atualizada"
        ]
        
        for i, rec in enumerate(recommendations, 1):
            elements.append(Paragraph(f"{i}. {rec}", self.styles['Normal']))
        
        return elements
    
    def create_charts_section(self, threats_data: Dict[str, Any]) -> List:
        """Cria seção com gráficos"""
        elements = []
        
        elements.append(Paragraph("7. GRÁFICOS E VISUALIZAÇÕES", self.styles['CustomSubtitle']))
        
        # Tabela de distribuição de riscos (mais simples que gráfico)
        summary = threats_data.get('summary', {})
        if summary:
            risk_data = [
                ['Nível de Risco', 'Quantidade'],
                ['Crítico', str(summary.get('critical_risks', 0))],
                ['Alto', str(summary.get('high_risks', 0))],
                ['Médio', str(summary.get('medium_risks', 0))],
                ['Baixo', str(summary.get('low_risks', 0))]
            ]
            
            risk_table = Table(risk_data, colWidths=[2*inch, 1*inch])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(risk_table)
        
        return elements
    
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
    
    def get_score_interpretation(self, score: int) -> str:
        """Retorna interpretação do score de segurança"""
        if score >= 90:
            return "Excelente - Arquitetura muito segura"
        elif score >= 75:
            return "Bom - Poucos riscos identificados"
        elif score >= 50:
            return "Regular - Alguns riscos que precisam de atenção"
        else:
            return "Crítico - Muitos riscos que precisam ser tratados urgentemente"
    
    def get_risk_style(self, risk_level: str) -> str:
        """Retorna estilo baseado no nível de risco"""
        risk_level = risk_level.lower()
        if risk_level == 'critical':
            return 'CriticalRisk'
        elif risk_level == 'high':
            return 'HighRisk'
        elif risk_level == 'medium':
            return 'MediumRisk'
        else:
            return 'LowRisk'
