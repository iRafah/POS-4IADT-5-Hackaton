from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_cors import CORS
import os
import json
from werkzeug.utils import secure_filename
from datetime import datetime
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

from src.image_analyzer import ImageAnalyzer
from src.stride_analyzer import STRIDEAnalyzer
from src.vulnerability_analyzer import VulnerabilityAnalyzer
from src.report_generator import ReportGenerator
from src.simple_pdf_generator import SimplePDFReportGenerator
from src.dashboard_generator import DashboardGenerator
from src.compliance_analyzer import ComplianceAnalyzer, ComplianceFramework
from src.devops_integration import DevOpsIntegration
from src.diagram_corrector_improved import DiagramCorrectorImproved
from src.s3_service import S3Service
from config import Config

app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = Config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Criar diretórios necessários
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)
os.makedirs(Config.DATASET_FOLDER, exist_ok=True)
os.makedirs(Config.MODELS_FOLDER, exist_ok=True)

# Inicializar analisadores
image_analyzer = ImageAnalyzer()
stride_analyzer = STRIDEAnalyzer()
vulnerability_analyzer = VulnerabilityAnalyzer()
report_generator = ReportGenerator()
pdf_generator = SimplePDFReportGenerator()
dashboard_generator = DashboardGenerator()
compliance_analyzer = ComplianceAnalyzer()
devops_integration = DevOpsIntegration()
diagram_corrector = DiagramCorrectorImproved()
s3_service = S3Service()

# Armazenamento de sessão para múltiplos diagramas
session_diagrams = {}

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Endpoint para upload de imagens"""
    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        # Salvar arquivo localmente temporariamente
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Upload para S3
        s3_result = s3_service.upload_file(filepath, f"images/{filename}")
        
        if s3_result['success']:
            # Remover arquivo local após upload para S3
            os.remove(filepath)
            
            return jsonify({
                'success': True,
                'filename': filename,
                'filepath': filepath,  # Manter para compatibilidade
                's3_url': s3_result['url'],
                's3_key': s3_result['key']
            })
        else:
            return jsonify({
                'success': False,
                'error': f"Erro ao fazer upload para S3: {s3_result['error']}"
            }), 500
    
    return jsonify({'error': 'Tipo de arquivo não suportado'}), 400

@app.route('/analyze', methods=['POST'])
def analyze_architecture():
    """Endpoint para análise de arquitetura com geração automática de diagrama corrigido"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        s3_key = data.get('s3_key')
        
        # Se temos s3_key, usar URL do S3, senão usar arquivo local
        if s3_key:
            # Download temporário do S3 para análise
            temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"temp_{os.path.basename(s3_key)}")
            try:
                s3_service.s3_client.download_file(s3_service.bucket_name, s3_key, temp_path)
                analysis_image_path = temp_path
            except Exception as e:
                return jsonify({'error': f'Erro ao baixar imagem do S3: {e}'}), 500
        else:
            if not image_path or not os.path.exists(image_path):
                return jsonify({'error': 'Caminho da imagem inválido'}), 400
            analysis_image_path = image_path
        
        # Análise da arquitetura
        analysis_result = image_analyzer.analyze_architecture(analysis_image_path)
        
        if 'error' in analysis_result:
            return jsonify(analysis_result), 500
        
        # Gerar diagrama corrigido automaticamente
        corrected_diagram_info = None
        try:
            print("🎨 Gerando diagrama corrigido...")
            corrected_diagram_path = diagram_corrector.generate_corrected_diagram(
                analysis_image_path, 
                analysis_result,
                {'threats': analysis_result.get('threats', [])},
                {'vulnerabilities': []}  # Dados de vulnerabilidades vazios por enquanto
            )
            
            # Upload do diagrama corrigido para S3
            corrected_s3_result = s3_service.upload_file(corrected_diagram_path, f"corrected_diagrams/{os.path.basename(corrected_diagram_path)}")
            
            if corrected_s3_result['success']:
                corrected_diagram_info = {
                    'corrected_diagram_path': corrected_diagram_path,
                    's3_url': corrected_s3_result['url'],
                    's3_key': corrected_s3_result['key'],
                    'download_url': f'/download/{os.path.basename(corrected_diagram_path)}'
                }
                print("✅ Diagrama corrigido gerado e enviado para S3!")
            else:
                corrected_diagram_info = {
                    'corrected_diagram_path': corrected_diagram_path,
                    'download_url': f'/download/{os.path.basename(corrected_diagram_path)}',
                    'error': f'Erro ao enviar para S3: {corrected_s3_result["error"]}'
                }
                print("⚠️ Diagrama corrigido gerado, mas erro ao enviar para S3")
            
        except Exception as e:
            print(f"⚠️ Erro ao gerar diagrama corrigido: {e}")
            corrected_diagram_info = {
                'error': f'Erro ao gerar diagrama corrigido: {str(e)}'
            }
        
        # Adicionar diagramas aos dados de análise
        diagram_info = {
            'original_path': image_path,
            'original_s3_url': s3_service.get_public_url(s3_key) if s3_key else None,
            'corrected_path': corrected_diagram_info.get('corrected_diagram_path') if corrected_diagram_info and 'corrected_diagram_path' in corrected_diagram_info else None,
            'corrected_s3_url': corrected_diagram_info.get('s3_url') if corrected_diagram_info else None,
            'analysis': f"Arquitetura analisada em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        }
        
        # Adicionar aos diagramas da sessão
        session_id = data.get('session_id', 'default')
        if session_id not in session_diagrams:
            session_diagrams[session_id] = []
        session_diagrams[session_id].append(diagram_info)
        
        # Incluir diagramas nos dados de análise
        analysis_result['diagrams'] = session_diagrams[session_id]
        
        # Salvar dados no dashboard (analytics)
        try:
            filename = os.path.basename(s3_key) if s3_key else os.path.basename(image_path) if image_path else "unknown"
            dashboard_generator.save_analysis_data(
                analysis_data=analysis_result,
                threats_data={'threats': analysis_result.get('threats', [])},
                vulnerabilities_data={'vulnerabilities': []},
                filename=filename,
                user_id=session_id,
                project_id=session_id,
                analysis_duration=None
            )
            print("📊 Dados salvos no dashboard analytics")
        except Exception as e:
            print(f"⚠️ Erro ao salvar no dashboard: {e}")
        
        return jsonify({
            'success': True,
            'analysis': analysis_result,
            'corrected_diagram': corrected_diagram_info
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise: {str(e)}'}), 500

@app.route('/threats', methods=['POST'])
def analyze_threats():
    """Endpoint para análise de ameaças STRIDE"""
    try:
        data = request.get_json()
        architecture_data = data.get('architecture_data')
        
        if not architecture_data:
            return jsonify({'error': 'Dados de arquitetura não fornecidos'}), 400
        
        # Análise de ameaças
        threats_result = stride_analyzer.analyze_threats(architecture_data)
        
        if 'error' in threats_result:
            return jsonify(threats_result), 500
        
        return jsonify({
            'success': True,
            'threats': threats_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise de ameaças: {str(e)}'}), 500

@app.route('/vulnerabilities', methods=['POST'])
def find_vulnerabilities():
    """Endpoint para busca de vulnerabilidades"""
    try:
        data = request.get_json()
        component_type = data.get('component_type')
        threat_category = data.get('threat_category')
        
        if not component_type or not threat_category:
            return jsonify({'error': 'Tipo de componente e categoria de ameaça são obrigatórios'}), 400
        
        # Busca de vulnerabilidades
        vulnerabilities_result = vulnerability_analyzer.find_vulnerabilities(
            component_type, threat_category
        )
        
        if 'error' in vulnerabilities_result:
            return jsonify(vulnerabilities_result), 500
        
        return jsonify({
            'success': True,
            'vulnerabilities': vulnerabilities_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na busca de vulnerabilidades: {str(e)}'}), 500

@app.route('/countermeasures', methods=['POST'])
def generate_countermeasures():
    """Endpoint para geração de contramedidas"""
    try:
        data = request.get_json()
        threat_data = data.get('threat_data')
        
        if not threat_data:
            return jsonify({'error': 'Dados da ameaça não fornecidos'}), 400
        
        # Geração de contramedidas
        countermeasures_result = vulnerability_analyzer.generate_countermeasures(threat_data)
        
        if 'error' in countermeasures_result:
            return jsonify(countermeasures_result), 500
        
        return jsonify({
            'success': True,
            'countermeasures': countermeasures_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na geração de contramedidas: {str(e)}'}), 500

@app.route('/report', methods=['POST'])
def generate_report():
    """Endpoint para geração de relatório completo"""
    try:
        data = request.get_json()
        analysis_data = data.get('analysis_data')
        threats_data = data.get('threats_data')
        vulnerabilities_data = data.get('vulnerabilities_data')
        report_format = data.get('format', 'html')
        
        # Corrigir estrutura dos dados se necessário
        if analysis_data and 'analysis' in analysis_data:
            # Se analysis_data contém {'analysis': {...}}, extrair apenas a parte analysis
            analysis_data = analysis_data['analysis']
            print("✅ Estrutura de dados corrigida: extraído 'analysis'")
        
        # Debug: verificar se functionality_analysis está presente
        if analysis_data and 'functionality_analysis' in analysis_data:
            print(f"✅ functionality_analysis encontrada: {analysis_data['functionality_analysis']}")
        else:
            print("❌ functionality_analysis NÃO encontrada na analysis_data")
            if analysis_data:
                print(f"Chaves disponíveis: {list(analysis_data.keys())}")
        
        if not all([analysis_data, threats_data]):
            return jsonify({'error': 'Dados de análise e ameaças são obrigatórios'}), 400
        
        # Gera relatório
        if report_format == 'html':
            report_path = report_generator.generate_html_report(
                analysis_data, threats_data, vulnerabilities_data or {}
            )
        elif report_format == 'pdf':
            report_path = pdf_generator.generate_pdf_report(
                analysis_data, threats_data, vulnerabilities_data or {}
            )
        else:
            report_path = report_generator.generate_json_report(
                analysis_data, threats_data, vulnerabilities_data or {}
            )
        
        return jsonify({
            'success': True,
            'report_path': report_path,
            'download_url': f'/download/{os.path.basename(report_path)}'
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na geração do relatório: {str(e)}'}), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    """Endpoint para análise em lote"""
    try:
        files = request.files.getlist('files')
        
        if not files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400
        
        results = []
        total_threats = 0
        total_critical = 0
        total_high = 0
        min_security_score = 100
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Análise completa
                analysis_result = image_analyzer.analyze_architecture(filepath)
                if 'error' not in analysis_result:
                    threats_result = stride_analyzer.analyze_threats(analysis_result)
                    if 'error' not in threats_result:
                        # Calcula score de segurança
                        security_score = calculate_security_score(threats_result.get('threats', []))
                        min_security_score = min(min_security_score, security_score)
                        
                        # Conta ameaças
                        threats = threats_result.get('threats', [])
                        total_threats += len(threats)
                        
                        for threat in threats:
                            risk_level = threat.get('risk_level', 'low').lower()
                            if risk_level == 'critical':
                                total_critical += 1
                            elif risk_level == 'high':
                                total_high += 1
                        
                        results.append({
                            'filename': filename,
                            'components': len(analysis_result.get('components', [])),
                            'threats': len(threats),
                            'security_score': security_score,
                            'success': True
                        })
                    else:
                        results.append({
                            'filename': filename,
                            'error': threats_result['error'],
                            'success': False
                        })
                else:
                    results.append({
                        'filename': filename,
                        'error': analysis_result['error'],
                        'success': False
                    })
        
        return jsonify({
            'success': True,
            'total_files': len(files),
            'successful_analyses': len([r for r in results if r.get('success', False)]),
            'total_threats': total_threats,
            'critical_risks': total_critical,
            'high_risks': total_high,
            'min_security_score': min_security_score,
            'results': results
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise em lote: {str(e)}'}), 500

@app.route('/security-score', methods=['POST'])
def calculate_security_score_endpoint():
    """Endpoint para cálculo de score de segurança"""
    try:
        data = request.get_json()
        threats = data.get('threats', [])
        
        score = calculate_security_score(threats)
        
        return jsonify({
            'success': True,
            'security_score': score,
            'interpretation': get_score_interpretation(score)
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro no cálculo do score: {str(e)}'}), 500

@app.route('/history', methods=['GET'])
def get_analysis_history():
    """Endpoint para obter histórico de análises"""
    try:
        # Em uma implementação real, isso viria de um banco de dados
        # Por agora, retorna dados simulados
        history = [
            {
                'id': 1,
                'timestamp': '2024-09-13T22:24:57Z',
                'filename': 'imagens-000.jpg',
                'components': 8,
                'threats': 5,
                'security_score': 75,
                'status': 'completed'
            },
            {
                'id': 2,
                'timestamp': '2024-09-13T22:28:25Z',
                'filename': 'imagens-001.png',
                'components': 7,
                'threats': 6,
                'security_score': 68,
                'status': 'completed'
            }
        ]
        
        return jsonify({
            'success': True,
            'history': history
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao obter histórico: {str(e)}'}), 500

@app.route('/dashboard', methods=['GET'])
def show_dashboard():
    """Endpoint para exibir dashboard executivo"""
    try:
        # Gera dashboard com dados padrão
        dashboard_path = dashboard_generator.generate_executive_dashboard(
            project_id="default",
            start_date=None,
            end_date=None
        )
        
        # Serve o arquivo HTML do dashboard
        return send_file(dashboard_path, mimetype='text/html')
    
    except Exception as e:
        return jsonify({'error': f'Erro ao exibir dashboard: {str(e)}'}), 500

@app.route('/dashboard/generate', methods=['POST'])
def generate_dashboard():
    """Endpoint para gerar dashboard executivo personalizado"""
    try:
        data = request.get_json()
        project_id = data.get('project_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Gera dashboard
        dashboard_path = dashboard_generator.generate_executive_dashboard(
            project_id, start_date, end_date
        )
        
        return jsonify({
            'success': True,
            'dashboard_path': dashboard_path,
            'download_url': f'/download/{os.path.basename(dashboard_path)}'
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na geração do dashboard: {str(e)}'}), 500

@app.route('/reports-page')
def reports_page():
    """Página HTML para visualizar relatórios"""
    return send_file('templates/reports.html', mimetype='text/html')

@app.route('/reports', methods=['GET'])
def list_reports():
    """Endpoint para listar todos os relatórios gerados"""
    try:
        reports_folder = "reports"
        if not os.path.exists(reports_folder):
            return jsonify({'reports': []})
        
        reports = []
        for filename in os.listdir(reports_folder):
            if filename.endswith(('.html', '.pdf')):
                filepath = os.path.join(reports_folder, filename)
                stat = os.stat(filepath)
                reports.append({
                    'filename': filename,
                    'size': stat.st_size,
                    'created': datetime.fromtimestamp(stat.st_ctime).strftime('%d/%m/%Y %H:%M'),
                    'url': f'/reports/{filename}'
                })
        
        # Ordena por data de criação (mais recente primeiro)
        reports.sort(key=lambda x: x['created'], reverse=True)
        
        return jsonify({
            'success': True,
            'reports': reports,
            'total': len(reports)
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao listar relatórios: {str(e)}'}), 500

@app.route('/reports/<filename>')
def serve_report(filename):
    """Endpoint para servir relatórios HTML/PDF"""
    try:
        filepath = os.path.join('reports', filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Relatório não encontrado'}), 404
        
        # Determina o tipo de conteúdo
        if filename.endswith('.html'):
            mimetype = 'text/html'
        elif filename.endswith('.pdf'):
            mimetype = 'application/pdf'
        else:
            mimetype = 'application/octet-stream'
        
        return send_file(filepath, mimetype=mimetype)
    
    except Exception as e:
        return jsonify({'error': f'Erro ao servir relatório: {str(e)}'}), 500

@app.route('/reports/delete/<filename>', methods=['DELETE'])
def delete_report(filename):
    """Endpoint para deletar um relatório"""
    try:
        filepath = os.path.join('reports', filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Relatório não encontrado'}), 404
        
        os.remove(filepath)
        return jsonify({
            'success': True,
            'message': f'Relatório {filename} deletado com sucesso'
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao deletar relatório: {str(e)}'}), 500

@app.route('/compliance', methods=['POST'])
def analyze_compliance():
    """Endpoint para análise de compliance"""
    try:
        data = request.get_json()
        analysis_data = data.get('analysis_data')
        threats_data = data.get('threats_data')
        vulnerabilities_data = data.get('vulnerabilities_data')
        frameworks = data.get('frameworks', ['lgpd', 'pci_dss', 'iso_27001', 'nist'])
        
        if not all([analysis_data, threats_data]):
            return jsonify({'error': 'Dados de análise e ameaças são obrigatórios'}), 400
        
        # Converte frameworks para enum
        framework_enums = []
        for fw in frameworks:
            try:
                framework_enums.append(ComplianceFramework(fw))
            except ValueError:
                continue
        
        # Analisa compliance
        compliance_result = compliance_analyzer.analyze_compliance(
            analysis_data, threats_data, vulnerabilities_data or {}, framework_enums
        )
        
        return jsonify({
            'success': True,
            'compliance_result': compliance_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise de compliance: {str(e)}'}), 500

@app.route('/devops/pipeline', methods=['POST'])
def create_devops_pipeline():
    """Endpoint para criar pipeline DevOps"""
    try:
        data = request.get_json()
        project_type = data.get('project_type', 'web_app')
        analysis_data = data.get('analysis_data', {})
        
        # Cria pipeline personalizado
        pipeline = devops_integration.create_security_pipeline(project_type, analysis_data)
        
        return jsonify({
            'success': True,
            'pipeline': pipeline
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na criação do pipeline: {str(e)}'}), 500

@app.route('/devops/terraform', methods=['POST'])
def analyze_terraform():
    """Endpoint para análise de segurança Terraform"""
    try:
        data = request.get_json()
        terraform_files = data.get('terraform_files', [])
        
        if not terraform_files:
            return jsonify({'error': 'Arquivos Terraform são obrigatórios'}), 400
        
        # Analisa segurança do Terraform
        security_result = devops_integration.analyze_terraform_security(terraform_files)
        
        return jsonify({
            'success': True,
            'security_result': security_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise do Terraform: {str(e)}'}), 500

@app.route('/devops/kubernetes', methods=['POST'])
def analyze_kubernetes():
    """Endpoint para análise de segurança Kubernetes"""
    try:
        data = request.get_json()
        k8s_manifests = data.get('k8s_manifests', [])
        
        if not k8s_manifests:
            return jsonify({'error': 'Manifestos Kubernetes são obrigatórios'}), 400
        
        # Analisa segurança do Kubernetes
        security_result = devops_integration.analyze_kubernetes_security(k8s_manifests)
        
        return jsonify({
            'success': True,
            'security_result': security_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise do Kubernetes: {str(e)}'}), 500

@app.route('/devops/docker', methods=['POST'])
def analyze_docker():
    """Endpoint para análise de segurança Docker"""
    try:
        data = request.get_json()
        dockerfile_path = data.get('dockerfile_path')
        
        if not dockerfile_path:
            return jsonify({'error': 'Caminho do Dockerfile é obrigatório'}), 400
        
        # Analisa segurança do Docker
        security_result = devops_integration.analyze_docker_security(dockerfile_path)
        
        return jsonify({
            'success': True,
            'security_result': security_result
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise do Docker: {str(e)}'}), 500

@app.route('/diagram/correct', methods=['POST'])
def generate_corrected_diagram():
    """Endpoint para geração de diagrama corrigido"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        analysis_data = data.get('analysis_data')
        threats_data = data.get('threats_data')
        vulnerabilities_data = data.get('vulnerabilities_data')
        
        if not all([image_path, analysis_data, threats_data]):
            return jsonify({'error': 'image_path, analysis_data e threats_data são obrigatórios'}), 400
        
        # Gera diagrama corrigido
        corrected_diagram_path = diagram_corrector.generate_corrected_diagram(
            image_path, analysis_data, threats_data, vulnerabilities_data or {}
        )
        
        return jsonify({
            'success': True,
            'corrected_diagram_path': corrected_diagram_path,
            'download_url': f'/download/{os.path.basename(corrected_diagram_path)}'
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na geração do diagrama corrigido: {str(e)}'}), 500

@app.route('/diagram/analyze-style', methods=['POST'])
def analyze_diagram_style():
    """Endpoint para análise do estilo do diagrama"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        
        if not image_path:
            return jsonify({'error': 'image_path é obrigatório'}), 400
        
        # Analisa estilo do diagrama
        style_analysis = diagram_corrector.analyze_diagram_style(image_path)
        
        return jsonify({
            'success': True,
            'style_analysis': style_analysis
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro na análise do estilo: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Endpoint para download de arquivos"""
    try:
        file_path = os.path.join(Config.REPORTS_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'Arquivo não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Erro no download: {str(e)}'}), 500

@app.route('/uploads/<filename>')
def serve_uploaded_file(filename):
    """Endpoint para servir arquivos de upload"""
    try:
        file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            # Determinar o Content-Type baseado na extensão
            import mimetypes
            mimetype, _ = mimetypes.guess_type(file_path)
            if not mimetype:
                mimetype = 'application/octet-stream'
            
            response = send_file(file_path, mimetype=mimetype)
            response.headers['Cache-Control'] = 'public, max-age=3600'
            response.headers['Access-Control-Allow-Origin'] = '*'
            return response
        else:
            return jsonify({'error': 'Arquivo não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Erro ao servir arquivo: {str(e)}'}), 500

@app.route('/corrected_diagrams/<filename>')
def serve_corrected_diagram(filename):
    """Endpoint para servir diagramas corrigidos"""
    try:
        file_path = os.path.join('corrected_diagrams', filename)
        if os.path.exists(file_path):
            response = send_file(file_path, mimetype='text/html')
            response.headers['Cache-Control'] = 'public, max-age=3600'
            response.headers['Access-Control-Allow-Origin'] = '*'
            return response
        else:
            return jsonify({'error': 'Diagrama não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Erro ao servir diagrama: {str(e)}'}), 500

@app.route('/teste_imagens_simples.html')
def serve_test_page():
    """Endpoint para servir página de teste de imagens"""
    try:
        file_path = 'teste_imagens_simples.html'
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='text/html')
        else:
            return jsonify({'error': 'Página de teste não encontrada'}), 404
    except Exception as e:
        return jsonify({'error': f'Erro ao servir página de teste: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Endpoint de verificação de saúde"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/diagrams/<session_id>', methods=['GET'])
def get_diagrams(session_id):
    """Endpoint para obter diagramas de uma sessão"""
    diagrams = session_diagrams.get(session_id, [])
    return jsonify({
        'success': True,
        'diagrams': diagrams,
        'count': len(diagrams)
    })

@app.route('/diagrams/<session_id>', methods=['DELETE'])
def clear_diagrams(session_id):
    """Endpoint para limpar diagramas de uma sessão"""
    if session_id in session_diagrams:
        del session_diagrams[session_id]
        return jsonify({
            'success': True,
            'message': f'Diagramas da sessão {session_id} removidos'
        })
    else:
        return jsonify({
            'success': False,
            'message': f'Sessão {session_id} não encontrada'
        }), 404

def allowed_file(filename):
    """Verifica se o arquivo é permitido"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.SUPPORTED_FORMATS

def calculate_security_score(threats):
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

def get_score_interpretation(score):
    """Retorna interpretação do score de segurança"""
    if score >= 90:
        return "Excelente - Arquitetura muito segura"
    elif score >= 75:
        return "Bom - Poucos riscos identificados"
    elif score >= 50:
        return "Regular - Alguns riscos que precisam de atenção"
    else:
        return "Crítico - Muitos riscos que precisam ser tratados urgentemente"

if __name__ == '__main__':
    app.run(debug=Config.FLASK_DEBUG, host='0.0.0.0', port=5000)
