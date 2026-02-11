# backend/verificar_calculos.py
from utils.calculos import CalculosAgricolas
from datetime import datetime

def verificar():
    print("=" * 80)
    print("VERIFICAÇÃO DE CÁLCULOS - COMPARAÇÃO COM CÓDIGO ORIGINAL")
    print("=" * 80)
    
    # Calcular compras
    print("\n1. CALCULANDO COMPRAS...")
    compras = CalculosAgricolas.calcular_compras()
    
    print(f"Total Geral Calculado: R$ {compras.get('total_geral', 0):.2f}")
    print(f"Total de Talhões: {compras.get('total_talhoes', 0)}")
    print(f"Total de Fertilizantes: {compras.get('total_fertilizantes', 0)}")
    
    print("\nGasto por Fertilizante:")
    for nome, valor in compras.get('gasto_por_adubo', {}).items():
        print(f"  {nome}: R$ {valor:.2f}")
    
    # Calcular custos por talhão
    print("\n2. CALCULANDO CUSTOS POR TALHÃO...")
    custos = CalculosAgricolas.calcular_custo_talhoes()
    
    for talhao in custos:
        print(f"\n  Talhão: {talhao['nome']}")
        print(f"    Plantas: {talhao['qtde_plantas']}")
        print(f"    Consumo Total: {talhao['consumo_total_kg']} kg")
        print(f"    Custo Total: R$ {talhao['custo_total']:.2f}")
        print(f"    Custo por Planta: R$ {talhao['custo_por_planta']:.4f}")
    
    # Valores esperados
    print("\n3. VALORES ESPERADOS (do código original):")
    esperados = CalculosAgricolas.calcular_valores_originais_comparacao()
    
    print(f"Total Geral Esperado: R$ {esperados['total_geral_esperado']:.2f}")
    
    print("\nDiferença Total: R$ {:.2f}".format(
        compras.get('total_geral', 0) - esperados['total_geral_esperado']
    ))
    
    # Agenda de compras
    print("\n4. AGENDA DE COMPRAS (primeiras 5):")
    agenda = compras.get('agenda_compras', [])[:5]
    for item in agenda:
        print(f"\n  Data: {item['data_formatada']}")
        print(f"  Valor: R$ {item['valor_semana']:.2f}")
        print(f"  Consumo Acumulado: {item['acum_kg']:.1f} kg")
        for compra in item['compras']:
            print(f"    - {compra['qtd']}x {compra['nome']}")

if __name__ == "__main__":
    verificar()