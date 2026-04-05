import sqlite3
from flask_bcrypt import Bcrypt

# Configuración básica
bcrypt = Bcrypt()
DATABASE = 'suplencias_dge.db'

def crear_usuario_manual():
    print("--- Creador Manual de Usuarios (DGE Celadores) ---")
    nro_escuela = input("Ingrese el N° de Escuela (ej: 4-123): ")
    nombre_director = input("Ingrese el nombre del Director/a: ")
    password = input("Ingrese la contraseña: ")
    
    # Generar el hash seguro de la contraseña
    password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO usuarios (nro_escuela, director, password) 
            VALUES (?, ?, ?)
        ''', (nro_escuela, nombre_director, password_hash))
        
        conn.commit()
        print(f"\n✅ ¡Éxito! La escuela {nro_escuela} ha sido registrada correctamente.")
        
    except sqlite3.IntegrityError:
        print(f"\n❌ Error: El número de escuela '{nro_escuela}' ya existe en la base de datos.")
    except Exception as e:
        print(f"\n❌ Ocurrió un error inesperado: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    crear_usuario_manual()