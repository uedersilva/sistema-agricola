# backend/routes/relatorios.py - MODIFICAR/ADICIONAR
from flask import Blueprint, jsonify, request
from utils.calculos import CalculosAgricolas
from models.models import Talhao, Fertilizante
from datetime import datetime, timedelta

relatorios_bp = Blueprint('relatorios', __name__)

@relatorios_bp.route('/relatorios/compras', methods=['GET'])
def relatorio_compras():
    """Gera relatório de compras com filtros"""
    try:
        # Obter parâmetros de filtro
        filtro_data_inicio = request.args.get('data_inicio')
        filtro_data_fim = request.args.get('data_fim')
        filtro_mes = request.args.get('mes')
        filtro_ano = request.args.get('ano')
        filtro_fertilizante = request.args.get('fertilizante')
        filtro_intervalo_min = request.args.get('intervalo_min')
        filtro_intervalo_max = request.args.get('intervalo_max')
        
        # Calcular compras normalmente
        resultado = CalculosAgricolas.calcular_compras()
        
        # Aplicar filtros se fornecidos
        agenda_filtrada = resultado.get('agenda_compras', [])
        
        if filtro_data_inicio and filtro_data_fim:
            try:
                data_inicio = datetime.strptime(filtro_data_inicio, '%Y-%m-%d')
                data_fim = datetime.strptime(filtro_data_fim, '%Y-%m-%d')
                
                agenda_filtrada = [
                    item for item in agenda_filtrada
                    if data_inicio <= datetime.strptime(item['data'], '%Y-%m-%d') <= data_fim
                ]
            except ValueError:
                pass
        
        elif filtro_mes and filtro_ano:
            try:
                mes = int(filtro_mes)
                ano = int(filtro_ano)
                
                agenda_filtrada = [
                    item for item in agenda_filtrada
                    if datetime.strptime(item['data'], '%Y-%m-%d').month == mes
                    and datetime.strptime(item['data'], '%Y-%m-%d').year == ano
                ]
            except ValueError:
                pass
        
        # Filtrar por fertilizante
        if filtro_fertilizante:
            agenda_filtrada = [
                item for item in agenda_filtrada
                if any(filtro_fertilizante.lower() in compra['nome'].lower() 
                      for compra in item['compras'])
            ]
        
        # Calcular intervalo entre compras
        agenda_com_intervalo = []
        data_anterior = None
        
        for i, item in enumerate(agenda_filtrada):
            data_atual = datetime.strptime(item['data'], '%Y-%m-%d')
            
            # Calcular dias desde a última compra
            intervalo_dias = None
            if data_anterior:
                intervalo_dias = (data_atual - data_anterior).days
            
            # Adicionar intervalo ao item
            item_com_intervalo = item.copy()
            item_com_intervalo['intervalo_dias'] = intervalo_dias
            
            agenda_com_intervalo.append(item_com_intervalo)
            data_anterior = data_atual
        
        # Filtrar por intervalo de dias
        if filtro_intervalo_min or filtro_intervalo_max:
            try:
                intervalo_min = int(filtro_intervalo_min) if filtro_intervalo_min else 0
                intervalo_max = int(filtro_intervalo_max) if filtro_intervalo_max else float('inf')
                
                agenda_com_intervalo = [
                    item for item in agenda_com_intervalo
                    if item['intervalo_dias'] is not None and intervalo_min <= item['intervalo_dias'] <= intervalo_max
                ]
            except (ValueError, TypeError):
                pass
        
        # Recalcular totais com dados filtrados
        total_geral_filtrado = sum(item['valor_semana'] for item in agenda_com_intervalo)
        
        # Calcular gasto por adubo filtrado
        gasto_por_adubo_filtrado = {}
        for item in agenda_com_intervalo:
            for compra in item['compras']:
                if compra['nome'] not in gasto_por_adubo_filtrado:
                    gasto_por_adubo_filtrado[compra['nome']] = 0
                gasto_por_adubo_filtrado[compra['nome']] += compra['valor']
        
        # Estatísticas de intervalo
        intervalos = [item['intervalo_dias'] for item in agenda_com_intervalo 
                     if item['intervalo_dias'] is not None]
        
        intervalo_medio = sum(intervalos) / len(intervalos) if intervalos else 0
        intervalo_min = min(intervalos) if intervalos else 0
        intervalo_max = max(intervalos) if intervalos else 0
        
        return jsonify({
            'agenda_compras': agenda_com_intervalo,
            'gasto_por_adubo': gasto_por_adubo_filtrado,
            'total_geral': round(total_geral_filtrado, 2),
            'total_talhoes': resultado.get('total_talhoes', 0),
            'total_fertilizantes': resultado.get('total_fertilizantes', 0),
            'filtros_aplicados': {
                'data_inicio': filtro_data_inicio,
                'data_fim': filtro_data_fim,
                'mes': filtro_mes,
                'ano': filtro_ano,
                'fertilizante': filtro_fertilizante,
                'intervalo_min': filtro_intervalo_min,
                'intervalo_max': filtro_intervalo_max
            },
            'estatisticas_intervalo': {
                'media': round(intervalo_medio, 1),
                'minimo': intervalo_min,
                'maximo': intervalo_max,
                'total_compras': len(agenda_com_intervalo)
            }
        })
    except Exception as e:
        print(f"Erro em relatorio_compras: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'agenda_compras': [],
            'gasto_por_adubo': {},
            'total_geral': 0,
            'total_talhoes': 0,
            'total_fertilizantes': 0,
            'error': str(e)
        }), 500

# Adicionar nova rota para opções de filtro
@relatorios_bp.route('/relatorios/compras/opcoes-filtro', methods=['GET'])
def opcoes_filtro_compras():
    """Retorna opções disponíveis para filtro"""
    try:
        # Calcular datas mínima e máxima das compras
        resultado = CalculosAgricolas.calcular_compras()
        agenda = resultado.get('agenda_compras', [])
        
        if agenda:
            datas = [datetime.strptime(item['data'], '%Y-%m-%d') for item in agenda]
            data_min = min(datas)
            data_max = max(datas)
        else:
            data_min = datetime.now()
            data_max = datetime.now()
        
        # Obter fertilizantes únicos
        fertilizantes = Fertilizante.get_all()
        nomes_fertilizantes = [f['nome'] for f in fertilizantes]
        
        return jsonify({
            'periodo_disponivel': {
                'data_inicio_minima': data_min.strftime('%Y-%m-%d'),
                'data_fim_maxima': data_max.strftime('%Y-%m-%d'),
                'anos_disponiveis': list(range(data_min.year, data_max.year + 1))
            },
            'fertilizantes': nomes_fertilizantes,
            'meses': [
                {'valor': 1, 'nome': 'Janeiro'},
                {'valor': 2, 'nome': 'Fevereiro'},
                {'valor': 3, 'nome': 'Março'},
                {'valor': 4, 'nome': 'Abril'},
                {'valor': 5, 'nome': 'Maio'},
                {'valor': 6, 'nome': 'Junho'},
                {'valor': 7, 'nome': 'Julho'},
                {'valor': 8, 'nome': 'Agosto'},
                {'valor': 9, 'nome': 'Setembro'},
                {'valor': 10, 'nome': 'Outubro'},
                {'valor': 11, 'nome': 'Novembro'},
                {'valor': 12, 'nome': 'Dezembro'}
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@relatorios_bp.route('/relatorios/talhoes', methods=['GET'])
def relatorio_talhoes():
    """Retorna custo por talhão"""
    try:
        resultado_talhoes = CalculosAgricolas.calcular_custo_talhoes()
        
        total_custo = sum(t['custo_total'] for t in resultado_talhoes)
        total_consumo = sum(t['consumo_total_kg'] for t in resultado_talhoes)
        
        return jsonify({
            'talhoes': resultado_talhoes,
            'resumo': {
                'total_custo': round(total_custo, 2),
                'total_consumo_kg': round(total_consumo, 1),
                'custo_medio_por_planta': round(total_custo / sum(t['qtde_plantas'] for t in resultado_talhoes), 2) if resultado_talhoes else 0
            }
        })
    except Exception as e:
        print(f"Erro em relatorio_talhoes: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@relatorios_bp.route('/relatorios/dashboard', methods=['GET'])
def relatorio_dashboard():
    """Retorna dados para dashboard"""
    try:
        # Obter dados de compras
        compras = CalculosAgricolas.calcular_compras()
        
        # Obter dados de talhões
        talhoes = Talhao.get_all()
        total_plantas = sum(t['qtde_plantas'] for t in talhoes) if talhoes else 0
        
        # Obter próximas compras (próximas 5)
        proximas_compras = compras.get('agenda_compras', [])[:5]
        
        return jsonify({
            'investimento_total': compras.get('total_geral', 0),
            'total_talhoes': len(talhoes) if talhoes else 0,
            'total_plantas': total_plantas,
            'proximas_compras': proximas_compras,
            'gasto_por_adubo': compras.get('gasto_por_adubo', {})
        })
    except Exception as e:
        print(f"Erro em relatorio_dashboard: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@relatorios_bp.route('/relatorios/simulacao/agrupamento', methods=['GET'])
def simular_agrupamento():
    """Simula agrupamento de compras com intervalo parametrizável"""
    try:
        intervalo_dias = int(request.args.get('intervalo_dias', 7))
        
        # Obter compras originais
        resultado = CalculosAgricolas.calcular_compras()
        agenda = resultado.get('agenda_compras', [])
        
        if not agenda:
            return jsonify({
                'mensagem': 'Sem compras para simular',
                'original': [],
                'agrupado': [],
                'economia': {'compras_reduzidas': 0, 'dias_economizados': 0}
            })
        
        # Construir agenda com intervalo calculado
        agenda_com_intervalo = []
        data_anterior = None
        
        for item in agenda:
            data_atual = datetime.strptime(item['data'], '%Y-%m-%d')
            intervalo = None
            if data_anterior:
                intervalo = (data_atual - data_anterior).days
            
            item_completo = item.copy()
            item_completo['intervalo_dias'] = intervalo
            agenda_com_intervalo.append(item_completo)
            data_anterior = data_atual
        
        # Simular agrupamento
        agenda_agrupada = []
        grupo_atual = None
        data_grupo = None
        
        for item in agenda_com_intervalo:
            data_item = datetime.strptime(item['data'], '%Y-%m-%d')
            
            # Se é a primeira compra ou intervalo é maior que o limiar
            if grupo_atual is None or (data_grupo and (data_item - data_grupo).days > intervalo_dias):
                # Salvar grupo anterior se existe
                if grupo_atual:
                    agenda_agrupada.append(grupo_atual)
                
                # Iniciar novo grupo
                grupo_atual = {
                    'data': item['data'],
                    'data_formatada': item['data_formatada'],
                    'compras': item['compras'],
                    'valor_semana': item['valor_semana'],
                    'compras_agrupadas': 1,
                    'datas_originais': [item['data_formatada']]
                }
                data_grupo = data_item
            else:
                # Adicionar ao grupo existente
                grupo_atual['compras'].extend(item['compras'])
                grupo_atual['valor_semana'] += item['valor_semana']
                grupo_atual['compras_agrupadas'] += 1
                grupo_atual['datas_originais'].append(item['data_formatada'])
        
        # Não esquecer do último grupo
        if grupo_atual:
            agenda_agrupada.append(grupo_atual)
        
        # Calcular estatísticas
        compras_originais = len(agenda_com_intervalo)
        compras_agrupadas = len(agenda_agrupada)
        compras_reduzidas = compras_originais - compras_agrupadas
        economia_percentual = (compras_reduzidas / compras_originais * 100) if compras_originais > 0 else 0
        
        # Calcular dias economizados (diferença entre compras que foram agrupadas)
        dias_economizados = sum(item['compras_agrupadas'] - 1 for item in agenda_agrupada if item['compras_agrupadas'] > 1)
        
        # Formas de pagamento
        forma_pagamento = request.args.get('forma_pagamento', 'avista')
        num_parcelas = int(request.args.get('num_parcelas', 2)) if request.args.get('num_parcelas') else None

        parcelamentos = []
        if forma_pagamento == 'parcelado' and num_parcelas and num_parcelas > 1:
            # Parcelar cada compra agrupada
            for grupo in agenda_agrupada:
                valor = grupo['valor_semana']
                data_compra = grupo['data_formatada']
                for i in range(num_parcelas):
                    vencimento = (datetime.strptime(grupo['data'], '%Y-%m-%d') + timedelta(days=30*i)).strftime('%d/%m/%Y')
                    parcelamentos.append({
                        'numero': i+1,
                        'valor': round(valor/num_parcelas, 2),
                        'vencimento': vencimento,
                        'data_compra': data_compra
                    })
        elif forma_pagamento == 'credito':
            # Crédito à vista: vencimento 30 dias após compra
            for grupo in agenda_agrupada:
                parcelamentos.append({
                    'numero': 1,
                    'valor': round(grupo['valor_semana'], 2),
                    'vencimento': (datetime.strptime(grupo['data'], '%Y-%m-%d') + timedelta(days=30)).strftime('%d/%m/%Y'),
                    'data_compra': grupo['data_formatada']
                })
        else:
            # À vista: vencimento na data da compra
            for grupo in agenda_agrupada:
                parcelamentos.append({
                    'numero': 1,
                    'valor': round(grupo['valor_semana'], 2),
                    'vencimento': datetime.strptime(grupo['data'], '%Y-%m-%d').strftime('%d/%m/%Y'),
                    'data_compra': grupo['data_formatada']
                })

        return jsonify({
            'intervalo_simulado': intervalo_dias,
            'original': agenda_com_intervalo,
            'agrupado': agenda_agrupada,
            'total_original': compras_originais,
            'total_agrupado': compras_agrupadas,
            'economia': {
                'compras_reduzidas': compras_reduzidas,
                'reducao_percentual': round(economia_percentual, 1),
                'dias_economizados': dias_economizados,
                'valor_total_original': round(sum(item['valor_semana'] for item in agenda_com_intervalo), 2),
                'valor_total_agrupado': round(sum(item['valor_semana'] for item in agenda_agrupada), 2)
            },
            'estatisticas_intervalo': resultado.get('estatisticas_intervalo', {}),
            'parcelamentos': parcelamentos
        })
    except Exception as e:
        print(f"Erro em simular_agrupamento: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500