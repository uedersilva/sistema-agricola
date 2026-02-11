import sys
sys.path.insert(0, 'backend')

from models.models import Fertilizante
from models.database import Database

print("=== Testando init_cronograma_padrao ===")

# Primeiro limpar os dados incorretos dos fertilizantes 5 e 6
conn = Database.get_connection()
cursor = conn.cursor()

print("\nLimpando cronogramas de fertilizantes 5 e 6...")
cursor.execute("DELETE FROM cronograma WHERE fertilizante_id IN (5, 6)")
conn.commit()
Database.close_connection(conn, cursor)

# Agora reinicializar
print("Reinicializando fertilizante 5...")
result5 = Fertilizante.init_cronograma_padrao(5)
print(f"Resultado: {result5}")

print("Reinicializando fertilizante 6...")
result6 = Fertilizante.init_cronograma_padrao(6)
print(f"Resultado: {result6}")

# Verificar resultado
conn = Database.get_connection()
cursor = conn.cursor(dictionary=True)
cursor.execute('''
    SELECT fertilizante_id, COUNT(*) as count 
    FROM cronograma 
    WHERE fertilizante_id IN (5, 6)
    GROUP BY fertilizante_id
''')
results = cursor.fetchall()
for r in results:
    print(f"\nFertilizante {r['fertilizante_id']}: {r['count']} registros")

Database.close_connection(conn, cursor)
