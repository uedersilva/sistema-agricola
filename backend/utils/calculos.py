# backend/utils/calculos.py
from datetime import datetime, timedelta
from models.models import Talhao, Fertilizante

# backend/utils/calculos.py - MODIFICAR AMBOS OS MÉTODOS

class CalculosAgricolas:
    @staticmethod
    def calcular_compras():
        """Calcula agenda de compras - AGORA DOSE DIRETAMENTE POR PLANTA"""
        try:
            # Obter dados do banco
            talhoes = Talhao.get_all()
            fertilizantes = Fertilizante.get_all()
            
            if not talhoes or not fertilizantes:
                return {
                    'agenda_compras': [],
                    'gasto_por_adubo': {},
                    'total_geral': 0,
                    'total_talhoes': 0,
                    'total_fertilizantes': 0
                }
            
            # Converter datas
            for t in talhoes:
                t['data_plantio'] = datetime.strptime(t['data_plantio'], '%Y-%m-%d').date()
            
            # Obter cronogramas - AGORA DIRETAMENTE POR PLANTA (NÃO DIVIDE POR 4)
            cronogramas = {}
            for f in fertilizantes:
                crono = Fertilizante.get_cronograma(f['id'])
                cronogramas[f['id']] = {
                    item['semana']: float(item['dose'])  # NÃO DIVIDE POR 4!
                    for item in crono
                }
            
            # Encontrar período de simulação
            datas_plantio = [t['data_plantio'] for t in talhoes]
            data_min = min(datas_plantio)
            data_max_plantio = max(datas_plantio)
            semanas_totais = 34 + ((data_max_plantio - data_min).days // 7)
            
            # Cálculo das compras
            eventos_compras = {}
            gasto_por_adubo = {f['nome']: 0.0 for f in fertilizantes}
            
            for f in fertilizantes:
                f_id = f['id']
                f_nome = f['nome']
                f_vol = float(f['vol_embalagem'])
                f_preco = float(f['preco'])
                doses_f = cronogramas[f_id]
                
                acum_g = 0.0
                estoque_g = 0.0
                
                for s_cal in range(semanas_totais):
                    data_at = data_min + timedelta(weeks=s_cal)
                    cons_sem = 0.0
                    
                    for t in talhoes:
                        s_v = (data_at - t['data_plantio']).days // 7
                        if 0 <= s_v <= 33:
                            dose_semana = doses_f.get(s_v, 0.0)
                            # AGORA: dose já é por planta, multiplica diretamente
                            cons_sem += (t['qtde_plantas'] * dose_semana)
                    
                    acum_g += cons_sem
                    compras_hoje = 0
                    
                    while acum_g > estoque_g:
                        compras_hoje += 1
                        estoque_g += f_vol
                    
                    if compras_hoje > 0:
                        valor = compras_hoje * f_preco
                        gasto_por_adubo[f_nome] += valor
                        
                        if data_at not in eventos_compras:
                            eventos_compras[data_at] = []
                        
                        eventos_compras[data_at].append({
                            'nome': f_nome,
                            'qtd': compras_hoje,
                            'valor': round(valor, 2),
                            'acum_kg': acum_g / 1000.0
                        })
            
            # Formatar resposta
            agenda_compras = []
            total_geral = 0.0
            
            for data in sorted(eventos_compras.keys()):
                itens = eventos_compras[data]
                valor_semana = sum(item['valor'] for item in itens)
                total_geral += valor_semana
                
                acum_kg_max = 0.0
                if itens:
                    acum_kg_max = max(item['acum_kg'] for item in itens)
                
                agenda_compras.append({
                    'data': data.strftime('%Y-%m-%d'),
                    'data_formatada': data.strftime('%d/%m/%y'),
                    'compras': itens,
                    'valor_semana': round(valor_semana, 2),
                    'acum_kg': round(acum_kg_max, 1)
                })
            
            gasto_por_adubo_arredondado = {
                nome: round(valor, 2) 
                for nome, valor in gasto_por_adubo.items()
            }
            
            return {
                'agenda_compras': agenda_compras,
                'gasto_por_adubo': gasto_por_adubo_arredondado,
                'total_geral': round(total_geral, 2),
                'total_talhoes': len(talhoes),
                'total_fertilizantes': len(fertilizantes)
            }
            
        except Exception as e:
            print(f"Erro em calcular_compras: {e}")
            import traceback
            traceback.print_exc()
            return {
                'agenda_compras': [],
                'gasto_por_adubo': {},
                'total_geral': 0,
                'total_talhoes': 0,
                'total_fertilizantes': 0,
                'error': str(e)
            }
    
    @staticmethod
    def calcular_custo_talhoes():
        """Calcula custo por talhão - AGORA DOSE DIRETAMENTE POR PLANTA"""
        try:
            talhoes = Talhao.get_all()
            fertilizantes = Fertilizante.get_all()
            
            resultados = []
            
            for t in talhoes:
                custo_total = 0.0
                consumo_total_kg = 0.0
                
                for f in fertilizantes:
                    crono = Fertilizante.get_cronograma(f['id'])
                    
                    # SOMA das doses - AGORA JÁ SÃO POR PLANTA
                    soma_doses = sum(float(item['dose']) for item in crono)
                    
                    # Consumo em gramas para este talhão
                    consumo_g = soma_doses * t['qtde_plantas']  # Multiplica diretamente
                    consumo_total_kg += consumo_g / 1000.0
                    
                    # Quantidade de embalagens necessárias
                    f_vol = float(f['vol_embalagem'])
                    f_preco = float(f['preco'])
                    embalagens = consumo_g / f_vol
                    custo_fertilizante = embalagens * f_preco
                    custo_total += custo_fertilizante
                
                custo_por_planta = custo_total / t['qtde_plantas'] if t['qtde_plantas'] > 0 else 0
                
                resultados.append({
                    'id': t['id'],
                    'nome': t['nome'],
                    'qtde_plantas': t['qtde_plantas'],
                    'consumo_total_kg': round(consumo_total_kg, 1),
                    'custo_total': round(custo_total, 2),
                    'custo_por_planta': round(custo_por_planta, 2)
                })
            
            return resultados
            
        except Exception as e:
            print(f"Erro em calcular_custo_talhoes: {e}")
            import traceback
            traceback.print_exc()
            return []