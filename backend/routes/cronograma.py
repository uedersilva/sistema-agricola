# backend/routes/cronograma.py
from flask import Blueprint, request, jsonify
from models.models import Fertilizante

cronograma_bp = Blueprint('cronograma', __name__)

@cronograma_bp.route('/fertilizantes/<int:fertilizante_id>/cronograma', methods=['GET'])
def get_cronograma_completo(fertilizante_id):
    """Retorna cronograma completo de um fertilizante"""
    try:
        from models.models import Fertilizante
        
        cronograma = Fertilizante.get_cronograma(fertilizante_id)
        
        # Formatar como array simples
        doses = [0.0] * 34
        
        if cronograma:
            for item in cronograma:
                semana = item.get('semana')
                dose = item.get('dose')
                if semana is not None and 0 <= semana < 34:
                    doses[semana] = float(dose) if dose is not None else 0.0
        
        return jsonify({
            'fertilizante_id': fertilizante_id,
            'doses': doses,
            'semanas': 34,
            'has_data': len(cronograma) > 0
        })
    except Exception as e:
        import traceback
        print(f"Erro em get_cronograma_completo: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@cronograma_bp.route('/fertilizantes/<int:fertilizante_id>/cronograma', methods=['PUT'])
def update_cronograma_completo(fertilizante_id):
    """Atualiza cronograma completo"""
    try:
        data = request.get_json()
        
        if 'doses' not in data:
            return jsonify({'error': 'Campo "doses" é obrigatório'}), 400
        
        doses = data['doses']
        if len(doses) != 34:
            return jsonify({'error': 'O cronograma deve ter exatamente 34 semanas'}), 400
        
        # Converter doses para números
        doses_numericas = []
        for dose in doses:
            try:
                doses_numericas.append(float(dose))
            except:
                doses_numericas.append(0.0)
        
        Fertilizante.update_cronograma_completo(fertilizante_id, doses_numericas)
        
        return jsonify({
            'message': 'Cronograma atualizado com sucesso',
            'fertilizante_id': fertilizante_id,
            'doses': doses_numericas
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@cronograma_bp.route('/fertilizantes/<int:fertilizante_id>/cronograma/semana/<int:semana>', methods=['PUT'])
def update_dose_semana(fertilizante_id, semana):
    """Atualiza dose específica de uma semana"""
    try:
        if semana < 0 or semana >= 34:
            return jsonify({'error': 'Semana deve estar entre 0 e 33'}), 400
        
        data = request.get_json()
        
        if 'dose' not in data:
            return jsonify({'error': 'Campo "dose" é obrigatório'}), 400
        
        dose = float(data['dose'])
        
        Fertilizante.update_dose(fertilizante_id, semana, dose)
        
        return jsonify({
            'message': 'Dose atualizada com sucesso',
            'fertilizante_id': fertilizante_id,
            'semana': semana,
            'dose': dose
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@cronograma_bp.route('/fertilizantes/<int:fertilizante_id>/cronograma/reset', methods=['POST'])
def reset_cronograma(fertilizante_id):
    """Reseta cronograma para valores padrão"""
    try:
        Fertilizante.reset_cronograma(fertilizante_id)
        return jsonify({
            'message': 'Cronograma resetado para valores padrão',
            'fertilizante_id': fertilizante_id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@cronograma_bp.route('/fertilizantes/<int:fertilizante_id>/cronograma/analise', methods=['GET'])
def analise_cronograma(fertilizante_id):
    """Retorna análise do cronograma - AGORA DOSE POR PLANTA"""
    try:
        cronograma = Fertilizante.get_cronograma(fertilizante_id)
        
        doses = [float(item['dose']) for item in cronograma]
        
        # Estatísticas
        total_doses = sum(doses)
        semanas_com_dose = sum(1 for dose in doses if dose > 0)
        max_dose = max(doses) if doses else 0
        media_dose = total_doses / 34 if 34 > 0 else 0
        
        return jsonify({
            'fertilizante_id': fertilizante_id,
            'total_doses': total_doses,
            'semanas_com_dose': semanas_com_dose,
            'max_dose': max_dose,
            'media_dose': round(media_dose, 2),
            'doses': doses  # REMOVER a conversão / 4.0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500