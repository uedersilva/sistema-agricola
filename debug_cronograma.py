import sys
sys.path.insert(0, 'backend')

from models.database import Database

conn = Database.get_connection()
cursor = conn.cursor(dictionary=True)

# Verificar quantos registros cada fertilizante tem
cursor.execute('''
    SELECT fertilizante_id, COUNT(*) as count 
    FROM cronograma 
    GROUP BY fertilizante_id 
    ORDER BY fertilizante_id
''')

results = cursor.fetchall()
print("=== Cronogramas por Fertilizante ===")
for r in results:
    print(f"Fertilizante {r['fertilizante_id']}: {r['count']} registros")

# Verificar um exemplo específico
print("\n=== Exemplo: Primeiros 5 registros de fertilizante 1 ===")
cursor.execute('''
    SELECT fertilizante_id, semana, dose 
    FROM cronograma 
    WHERE fertilizante_id = 1 
    ORDER BY semana 
    LIMIT 5
''')

examples = cursor.fetchall()
for ex in examples:
    print(f"Fertilizante {ex['fertilizante_id']}, Semana {ex['semana']}: {ex['dose']}g")

Database.close_connection(conn, cursor)
