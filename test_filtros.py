import urllib.request
import json

# Testar API com filtros
resp = urllib.request.urlopen('http://localhost:5000/api/relatorios/compras')
data = json.loads(resp.read())

print("=== Teste de Filtros de Intervalo ===\n")

# Mostrar primeiro item
if data['agenda_compras']:
    item = data['agenda_compras'][0]
    print("Primeiro item da agenda:")
    print(f"  Data: {item.get('data_formatada')}")
    print(f"  Intervalo (dias): {item.get('intervalo_dias')}")
    print(f"  Valor: {item.get('valor_semana')}")
    print()

print("Estatísticas de intervalo:")
stats = data.get('estatisticas_intervalo', {})
print(f"  Média: {stats.get('media')} dias")
print(f"  Mínimo: {stats.get('minimo')} dias")
print(f"  Máximo: {stats.get('maximo')} dias")
print(f"  Total de compras: {stats.get('total_compras')}")
print()

# Testar com filtro
print("Testando com filtro intervalo_min=5 e intervalo_max=10...")
resp2 = urllib.request.urlopen('http://localhost:5000/api/relatorios/compras?intervalo_min=5&intervalo_max=10')
data2 = json.loads(resp2.read())
print(f"Resultados com filtro: {len(data2['agenda_compras'])} registros")
print(f"Total investido: R$ {data2.get('total_geral', 0):.2f}")
