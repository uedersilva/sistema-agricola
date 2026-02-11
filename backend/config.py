# backend/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'chave-secreta-desenvolvimento')
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.getenv('MYSQL_USER', 'agro_user')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'Senha123@')
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'sistema_agricola')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))