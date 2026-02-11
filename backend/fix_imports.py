# backend/fix_imports.py
import os
import re

def fix_imports_in_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Substituir "backend." por nada em importações
    content = re.sub(r'from backend\.', 'from ', content)
    content = re.sub(r'import backend\.', 'import ', content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ Corrigido: {file_path}")

def main():
    # Lista de arquivos para corrigir
    files_to_fix = [
        'routes/relatorios.py',
        'utils/calculos.py',
        'routes/talhoes.py',
        'routes/fertilizantes.py',
        'models/models.py'
    ]
    
    for file_path in files_to_fix:
        if os.path.exists(file_path):
            fix_imports_in_file(file_path)
        else:
            print(f"⚠ Arquivo não encontrado: {file_path}")

if __name__ == "__main__":
    main()