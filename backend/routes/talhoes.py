# backend/routes/talhoes.py
from flask import Blueprint, request, jsonify
from models.models import Talhao

talhoes_bp = Blueprint('talhoes', __name__)

@talhoes_bp.route('/talhoes', methods=['GET'])
def get_talhoes():
    """Retorna todos os talhões"""
    talhoes = Talhao.get_all()
    return jsonify({'talhoes': talhoes})

@talhoes_bp.route('/talhoes/<int:talhao_id>', methods=['GET'])
def get_talhao(talhao_id):
    """Retorna um talhão específico"""
    talhao = Talhao.get_by_id(talhao_id)
    if talhao:
        return jsonify(talhao)
    return jsonify({'error': 'Talhão não encontrado'}), 404

@talhoes_bp.route('/talhoes', methods=['POST'])
def create_talhao():
    """Cria um novo talhão"""
    data = request.get_json()
    
    required_fields = ['nome', 'data_plantio', 'qtde_plantas']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Campos obrigatórios faltando'}), 400
    
    try:
        talhao_id = Talhao.create(
            data['nome'],
            data['data_plantio'],
            data['qtde_plantas']
        )
        return jsonify({
            'message': 'Talhão criado com sucesso',
            'id': talhao_id
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talhoes_bp.route('/talhoes/<int:talhao_id>', methods=['PUT'])
def update_talhao(talhao_id):
    """Atualiza um talhão"""
    data = request.get_json()
    
    required_fields = ['nome', 'data_plantio', 'qtde_plantas']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Campos obrigatórios faltando'}), 400
    
    try:
        success = Talhao.update(
            talhao_id,
            data['nome'],
            data['data_plantio'],
            data['qtde_plantas']
        )
        
        if success:
            return jsonify({'message': 'Talhão atualizado com sucesso'})
        else:
            return jsonify({'error': 'Talhão não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talhoes_bp.route('/talhoes/<int:talhao_id>', methods=['DELETE'])
def delete_talhao(talhao_id):
    """Remove um talhão"""
    try:
        success = Talhao.delete(talhao_id)
        
        if success:
            return jsonify({'message': 'Talhão removido com sucesso'})
        else:
            return jsonify({'error': 'Talhão não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500