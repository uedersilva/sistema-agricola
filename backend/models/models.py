# backend/models/models.py
import decimal

class Talhao:
    @staticmethod
    def get_all():
        """Retorna todos os talhões"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, nome, DATE_FORMAT(data_plantio, '%Y-%m-%d') as data_plantio, 
                   qtde_plantas, created_at 
            FROM talhoes 
            ORDER BY nome
        """)
        
        talhoes = cursor.fetchall()
        Database.close_connection(conn, cursor)
        return talhoes
    
    @staticmethod
    def get_by_id(talhao_id):
        """Retorna um talhão específico"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, nome, DATE_FORMAT(data_plantio, '%Y-%m-%d') as data_plantio, 
                   qtde_plantas 
            FROM talhoes 
            WHERE id = %s
        """, (talhao_id,))
        
        talhao = cursor.fetchone()
        Database.close_connection(conn, cursor)
        return talhao
    
    @staticmethod
    def create(nome, data_plantio, qtde_plantas):
        """Cria um novo talhão"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO talhoes (nome, data_plantio, qtde_plantas) 
            VALUES (%s, %s, %s)
        """, (nome, data_plantio, qtde_plantas))
        
        conn.commit()
        talhao_id = cursor.lastrowid
        Database.close_connection(conn, cursor)
        return talhao_id
    
    @staticmethod
    def update(talhao_id, nome, data_plantio, qtde_plantas):
        """Atualiza um talhão"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE talhoes 
            SET nome = %s, data_plantio = %s, qtde_plantas = %s 
            WHERE id = %s
        """, (nome, data_plantio, qtde_plantas, talhao_id))
        
        conn.commit()
        Database.close_connection(conn, cursor)
        return cursor.rowcount > 0
    
    @staticmethod
    def delete(talhao_id):
        """Remove um talhão"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM talhoes WHERE id = %s", (talhao_id,))
        conn.commit()
        
        Database.close_connection(conn, cursor)
        return cursor.rowcount > 0

class Fertilizante:
    @staticmethod
    def get_all():
        """Retorna todos os fertilizantes"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, nome, 
                   CAST(vol_embalagem AS FLOAT) as vol_embalagem, 
                   CAST(preco AS FLOAT) as preco, 
                   unidade 
            FROM fertilizantes 
            ORDER BY nome
        """)
        
        fertilizantes = cursor.fetchall()
        Database.close_connection(conn, cursor)
        return fertilizantes
    
    @staticmethod
    def get_by_id(fertilizante_id):
        """Retorna um fertilizante específico"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, nome, 
                   CAST(vol_embalagem AS FLOAT) as vol_embalagem, 
                   CAST(preco AS FLOAT) as preco, 
                   unidade 
            FROM fertilizantes 
            WHERE id = %s
        """, (fertilizante_id,))
        
        fertilizante = cursor.fetchone()
        Database.close_connection(conn, cursor)
        return fertilizante
    
    @staticmethod
    def create(nome, vol_embalagem, preco, unidade='g'):
        """Cria um novo fertilizante"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO fertilizantes (nome, vol_embalagem, preco, unidade) 
            VALUES (%s, %s, %s, %s)
        """, (nome, vol_embalagem, preco, unidade))
        
        conn.commit()
        fertilizante_id = cursor.lastrowid
        Database.close_connection(conn, cursor)
        
        # Inicializar cronograma com valores padrão
        Fertilizante.init_cronograma_padrao(fertilizante_id)
        
        return fertilizante_id
    
    @staticmethod
    def update(fertilizante_id, nome, vol_embalagem, preco, unidade):
        """Atualiza um fertilizante"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE fertilizantes 
            SET nome = %s, vol_embalagem = %s, preco = %s, unidade = %s 
            WHERE id = %s
        """, (nome, vol_embalagem, preco, unidade, fertilizante_id))
        
        conn.commit()
        Database.close_connection(conn, cursor)
        return cursor.rowcount > 0
    
    @staticmethod
    def delete(fertilizante_id):
        """Remove um fertilizante"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM fertilizantes WHERE id = %s", (fertilizante_id,))
        conn.commit()
        
        Database.close_connection(conn, cursor)
        return cursor.rowcount > 0
    
    @staticmethod
    def get_cronograma(fertilizante_id):
        """Retorna cronograma de um fertilizante"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT semana, CAST(dose AS FLOAT) as dose 
            FROM cronograma 
            WHERE fertilizante_id = %s 
            ORDER BY semana
        """, (fertilizante_id,))
        
        cronograma = cursor.fetchall()
        Database.close_connection(conn, cursor)
        return cronograma
    
    @staticmethod
    def get_dose_por_semana(fertilizante_id, semana):
        """Retorna a dose específica de uma semana"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT dose 
            FROM cronograma 
            WHERE fertilizante_id = %s AND semana = %s
        """, (fertilizante_id, semana))
        
        resultado = cursor.fetchone()
        Database.close_connection(conn, cursor)
        return resultado['dose'] if resultado else 0
    
    @staticmethod
    def update_dose(fertilizante_id, semana, dose):
        """Atualiza ou cria uma dose específica"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Verificar se já existe
        cursor.execute("""
            SELECT COUNT(*) as count 
            FROM cronograma 
            WHERE fertilizante_id = %s AND semana = %s
        """, (fertilizante_id, semana))
        
        existe = cursor.fetchone()[0] > 0
        
        if existe:
            cursor.execute("""
                UPDATE cronograma 
                SET dose = %s 
                WHERE fertilizante_id = %s AND semana = %s
            """, (dose, fertilizante_id, semana))
        else:
            cursor.execute("""
                INSERT INTO cronograma (fertilizante_id, semana, dose) 
                VALUES (%s, %s, %s)
            """, (fertilizante_id, semana, dose))
        
        conn.commit()
        Database.close_connection(conn, cursor)
        return True
    
    @staticmethod
    def update_cronograma_completo(fertilizante_id, cronograma):
        """Atualiza todas as semanas de uma vez"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        try:
            # Remover cronograma existente
            cursor.execute("DELETE FROM cronograma WHERE fertilizante_id = %s", (fertilizante_id,))
            
            # Inserir novo cronograma
            for semana, dose in enumerate(cronograma):
                cursor.execute("""
                    INSERT INTO cronograma (fertilizante_id, semana, dose) 
                    VALUES (%s, %s, %s)
                """, (fertilizante_id, semana, dose))
            
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            Database.close_connection(conn, cursor)
    
    @staticmethod
    def reset_cronograma(fertilizante_id):
        """Reseta o cronograma para valores padrão - AGORA POR PLANTA"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # MATRIZES PADRÃO - AGORA POR PLANTA (não precisa dividir por 4)
        # Valores em gramas por planta
        matrizes_padrao = {
            1: [0,0,1.25,1.25,1.25,1.25,1.25,1.75,1.75,1.75,3.75,3.75,3.75,3.75,3.75,3.75,4,10,7.5,10,7.5,10,7.5,10,7.5,7.5,7.5,7.5,7.5,7.5,7.5,7.5,7.5,7.5],  # Cloreto Potássio
            2: [0,0,5,10,10,0,0,10,0,12.5,15,0,15,0,0,15,15,0,25,25,0,25,0,30,0,0,0,30,0,30,30,0,0,30],  # Nitrato Cálcio
            3: [0,0,0,0,0,12.5,0,0,0,0,0,15,0,0,15,0,0,20,0,0,0,0,25,0,0,25,0,0,25,0,0,25,0,0],  # Sulfato Amônio
            4: [0,0,0,0,0,0,5,0,7.5,0,0,0,0,7.5,0,0,0,0,0,0,12.5,0,0,0,15,0,15,0,0,0,0,0,15,0],  # Ureia
            5: [50] + [0]*33,  # Primaz - AGORA 50g por planta (era 200g por bacia)
            6: [70] + [0]*33,  # Stimulphos - AGORA 70g por planta (era 280g por bacia)
            7: [0,0,0,0,0,0,6.25,0,12.5,0,12.5,0,12.5,0,0,0,0,12.5,0,12.5,0,0,12.5,0,0,0,0,0,0,0,0,0,0,0]  # Sulfato Magnésio
        }
        
        try:
            # Remover cronograma existente
            cursor.execute("DELETE FROM cronograma WHERE fertilizante_id = %s", (fertilizante_id,))
            
            # Inserir valores padrão - AGORA JÁ SÃO POR PLANTA
            matriz = matrizes_padrao.get(fertilizante_id, [0]*34)
            for semana, dose in enumerate(matriz):
                cursor.execute("""
                    INSERT INTO cronograma (fertilizante_id, semana, dose) 
                    VALUES (%s, %s, %s)
                """, (fertilizante_id, semana, dose))
            
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            Database.close_connection(conn, cursor)
    
    @staticmethod
    def init_cronograma_padrao(fertilizante_id):
        """Inicializa cronograma padrão (todos os valores zerados) para novo fertilizante"""
        try:
            from models.database import Database
            conn = Database.get_connection()
            cursor = conn.cursor()
            
            # Inserir 34 semanas com dose zero
            for semana in range(34):
                cursor.execute("""
                    INSERT INTO cronograma (fertilizante_id, semana, dose) 
                    VALUES (%s, %s, %s)
                """, (fertilizante_id, semana, 0))
            
            conn.commit()
            Database.close_connection(conn, cursor)
            return True
        except Exception as e:
            print(f"Erro ao inicializar cronograma para fertilizante {fertilizante_id}: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    def get_nomes_fertilizantes():
        """Retorna lista de nomes de fertilizantes para filtro"""
        from models.database import Database
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT nome FROM fertilizantes ORDER BY nome")
        nomes = [row[0] for row in cursor.fetchall()]
        
        Database.close_connection(conn, cursor)
        return nomes