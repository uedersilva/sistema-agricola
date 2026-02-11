# backend/routes/fertilizantes.py
from flask import Blueprint, request, jsonify
from models.models import Fertilizante

fertilizantes_bp = Blueprint('fertilizantes', __name__)

@fertilizantes_bp.route('/fertilizantes', methods=['GET'])
def get_fertilizantes():
    """Retorna todos os fertilizantes"""
    fertilizantes = Fertilizante.get_all()
    return jsonify({'fertilizantes': fertilizantes})

@fertilizantes_bp.route('/fertilizantes/<int:fertilizante_id>', methods=['GET'])
def get_fertilizante(fertilizante_id):
    """Retorna um fertilizante específico"""
    fertilizante = Fertilizante.get_by_id(fertilizante_id)
    if fertilizante:
        return jsonify(fertilizante)
    return jsonify({'error': 'Fertilizante não encontrado'}), 404

@fertilizantes_bp.route('/fertilizantes', methods=['POST'])
def create_fertilizante():
    """Cria um novo fertilizante"""
    data = request.get_json()
    
    required_fields = ['nome', 'vol_embalagem', 'preco']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Campos obrigatórios faltando'}), 400
    
    try:
        fertilizante_id = Fertilizante.create(
            data['nome'],
            data['vol_embalagem'],
            data['preco'],
            data.get('unidade', 'g')
        )
        return jsonify({
            'message': 'Fertilizante criado com sucesso',
            'id': fertilizante_id
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@fertilizantes_bp.route('/fertilizantes/<int:fertilizante_id>', methods=['PUT'])
def update_fertilizante(fertilizante_id):
    """Atualiza um fertilizante"""
    data = request.get_json()
    
    required_fields = ['nome', 'vol_embalagem', 'preco', 'unidade']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Campos obrigatórios faltando'}), 400
    
    try:
        success = Fertilizante.update(
            fertilizante_id,
            data['nome'],
            data['vol_embalagem'],
            data['preco'],
            data['unidade']
        )
        
        if success:
            return jsonify({'message': 'Fertilizante atualizado com sucesso'})
        else:
            return jsonify({'error': 'Fertilizante não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@fertilizantes_bp.route('/fertilizantes/<int:fertilizante_id>', methods=['DELETE'])
def delete_fertilizante(fertilizante_id):
    """Remove um fertilizante"""
    try:
        success = Fertilizante.delete(fertilizante_id)
        
        if success:
            return jsonify({'message': 'Fertilizante removido com sucesso'})
        else:
            return jsonify({'error': 'Fertilizante não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500