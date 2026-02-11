import urllib.request
import json

response = urllib.request.urlopen('http://localhost:5000/api/fertilizantes/1/cronograma')
data = json.loads(response.read().decode())

print("Resposta da API:")
print(json.dumps(data, indent=2)[:500])
print("\n..." if len(str(data)) > 500 else "")
