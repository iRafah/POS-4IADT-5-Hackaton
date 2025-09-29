import os
from datetime import datetime
from typing import Dict, List, Any
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

class SimplePDFReportGenerator:
    """Gerador de PDF simplificado"""
    
    def __init__(self):
        self.reports_folder = "reports"
        os.makedirs(self.reports_folder, exist_ok=True)
        self.styles = getSampleStyleSheet()
    
    def generate_pdf_report(self, analysis_data: Dict[str, Any], 
                           threats_data: Dict[str, Any], 
                           vulnerabilities_data: Dict[str, Any]) -> str:
        """Gera relatório PDF simples"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"threat_modeling_report_{timestamp}.pdf"
        filepath = os.path.join(self.reports_folder, filename)
        
        # Cria documento PDF
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=72, leftMargin=72, 
                               topMargin=72, bottomMargin=18)
        
        # Lista de elementos
        story = []
        
        # Título
        title_style = self.styles['Title']
        title_style.alignment = TA_CENTER
        story.append(Paragraph("🛡️ FIAP Threat Modeling AI", title_style))
        story.append(Paragraph("Relatório de Modelagem de Ameaças", self.styles['Heading1']))
        story.append(Paragraph(f"Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}", 
                             self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Resumo executivo
        story.append(Paragraph("1. RESUMO EXECUTIVO", self.styles['Heading2']))
        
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
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Interpretação do score
        score_interpretation = self.get_score_interpretation(security_score)
        story.append(Paragraph(f"<b>Interpretação do Score:</b> {score_interpretation}", 
                             self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Arquitetura
        story.append(Paragraph("2. ARQUITETURA ANALISADA", self.styles['Heading2']))
        
        components = analysis_data.get('components', [])
        if components:
            story.append(Paragraph(f"<b>Total de Componentes:</b> {len(components)}", 
                                 self.styles['Normal']))
            story.append(Paragraph(f"<b>Tipo de Arquitetura:</b> {analysis_data.get('architecture_type', 'N/A')}", 
                                 self.styles['Normal']))
            story.append(Spacer(1, 12))
            
            # Lista de componentes
            for i, comp in enumerate(components[:10], 1):  # Limita a 10
                story.append(Paragraph(f"{i}. <b>{comp.get('name', 'N/A')}</b> ({comp.get('type', 'N/A')})", 
                                     self.styles['Normal']))
                story.append(Paragraph(f"   {comp.get('description', 'N/A')}", 
                                     self.styles['Normal']))
                story.append(Spacer(1, 6))
        else:
            story.append(Paragraph("Nenhum componente identificado.", self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Ameaças
        story.append(Paragraph("3. ANÁLISE DE AMEAÇAS (STRIDE)", self.styles['Heading2']))
        
        threats = threats_data.get('threats', [])
        if threats:
            for i, threat in enumerate(threats, 1):
                story.append(Paragraph(f"{i}. <b>{threat.get('title', 'N/A')}</b>", 
                                     self.styles['Normal']))
                story.append(Paragraph(f"   Categoria: {threat.get('category', 'N/A')} | Componente: {threat.get('component', 'N/A')} | Risco: {threat.get('risk_level', 'N/A')}", 
                                     self.styles['Normal']))
                story.append(Paragraph(f"   {threat.get('description', 'N/A')}", 
                                     self.styles['Normal']))
                story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("Nenhuma ameaça identificada.", self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Vulnerabilidades
        story.append(Paragraph("4. VULNERABILIDADES IDENTIFICADAS", self.styles['Heading2']))
        
        vulnerabilities = vulnerabilities_data.get('vulnerabilities', [])
        if vulnerabilities:
            for i, vuln in enumerate(vulnerabilities, 1):
                story.append(Paragraph(f"{i}. <b>{vuln.get('name', 'N/A')}</b>", 
                                     self.styles['Normal']))
                story.append(Paragraph(f"   Severidade: {vuln.get('severity', 'N/A')} | CVSS: {vuln.get('cvss_score', 'N/A')}", 
                                     self.styles['Normal']))
                story.append(Paragraph(f"   {vuln.get('description', 'N/A')}", 
                                     self.styles['Normal']))
                story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("Nenhuma vulnerabilidade identificada.", self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Contramedidas
        story.append(Paragraph("5. CONTRAMEDIDAS RECOMENDADAS", self.styles['Heading2']))
        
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
            story.append(Paragraph(f"{i}. {countermeasure}", self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Recomendações
        story.append(Paragraph("6. RECOMENDAÇÕES GERAIS", self.styles['Heading2']))
        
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
            story.append(Paragraph(f"{i}. {rec}", self.styles['Normal']))
        
        # Constrói o PDF
        doc.build(story)
        
        return filepath
    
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
