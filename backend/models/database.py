# backend/models/database.py
import mysql.connector
from mysql.connector import Error
from flask import g
import config

class Database:
    @staticmethod
    def get_connection():
        """Obtém conexão com o banco de dados"""
        try:
            connection = mysql.connector.connect(
                host=config.Config.MYSQL_HOST,
                user=config.Config.MYSQL_USER,
                password=config.Config.MYSQL_PASSWORD,
                database=config.Config.MYSQL_DATABASE,
                port=config.Config.MYSQL_PORT
            )
            return connection
        except Error as e:
            print(f"Erro ao conectar ao MySQL: {e}")
            return None

    @staticmethod
    def close_connection(connection, cursor=None):
        """Fecha conexão e cursor"""
        if cursor:
            cursor.close()
        if connection:
            connection.close()