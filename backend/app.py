# backend/app.py
import sys
import os

# Adiciona o diretório atual ao sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify
from flask_cors import CORS
import config
from routes.talhoes import talhoes_bp
from routes.fertilizantes import fertilizantes_bp
from routes.relatorios import relatorios_bp
from routes.cronograma import cronograma_bp

# Criar aplicação Flask
app = Flask(__name__)
app.config.from_object(config.Config)

# Configurar CORS para permitir frontend React
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Registrar blueprints (rotas)
app.register_blueprint(talhoes_bp, url_prefix='/api')
app.register_blueprint(fertilizantes_bp, url_prefix='/api')
app.register_blueprint(relatorios_bp, url_prefix='/api')
app.register_blueprint(cronograma_bp, url_prefix='/api')

# Rota de saúde da API
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'API do Sistema Agrícola está funcionando!'})

# Rota principal
@app.route('/')
def index():
    return '''
    <h1>Sistema Agrícola - API</h1>
    <p>API REST para gestão de fertilizantes e talhões.</p>
    <p>Endpoints disponíveis:</p>
    <ul>
        <li>GET /api/talhoes - Lista talhões</li>
        <li>POST /api/talhoes - Cria talhão</li>
        <li>GET /api/fertilizantes - Lista fertilizantes</li>
        <li>PUT /api/fertilizantes/{id}/cronograma - Edita cronograma</li>
        <li>GET /api/relatorios/compras - Relatório de compras</li>
        <li>GET /api/relatorios/talhoes - Custo por talhão</li>
        <li>GET /api/relatorios/dashboard - Dados do dashboard</li>
    </ul>
    '''

# Tratamento de erros
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint não encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Erro interno do servidor'}), 500

if __name__ == '__main__':
    print("🚀 Iniciando API do Sistema Agrícola...")
    print("📊 Banco de dados: MySQL")
    print("🔗 Endereço: http://localhost:5000")
    print("📋 Documentação: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)