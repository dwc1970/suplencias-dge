from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_bcrypt import Bcrypt
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dge_mendoza_2026_valter"
bcrypt = Bcrypt(app)
DATABASE = 'suplencias_dge.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Tabla de Suplencias: Ahora usa nombre_escuela en lugar de autoridad
    conn.execute('''CREATE TABLE IF NOT EXISTS suplencias (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        fecha_llamado TEXT, departamento TEXT, localidad TEXT, 
        nro_escuela TEXT, nombre_escuela TEXT, zona TEXT, turno TEXT, 
        dias_suplencia TEXT, publicado TEXT)''')
    
    conn.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nro_escuela TEXT UNIQUE, 
        nombre_escuela TEXT, password TEXT, palabra_seguridad TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/suplencias')
def get_suplencias():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM suplencias ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify({"data": [dict(ix) for ix in rows]})

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nro = request.form.get('nro_escuela')
        nombre = request.form.get('nombre_escuela')
        pw = request.form.get('password')
        pw_conf = request.form.get('password_confirm')
        palabra = request.form.get('palabra_seguridad').strip().upper()

        if pw != pw_conf:
            return render_template('registro.html', error="Las contraseñas no coinciden.")

        hash_pw = bcrypt.generate_password_hash(pw).decode('utf-8')
        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO usuarios (nro_escuela, nombre_escuela, password, palabra_seguridad) VALUES (?, ?, ?, ?)', 
                         (nro, nombre, hash_pw, palabra))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except:
            return render_template('registro.html', error="La escuela ya está registrada.")
    return render_template('registro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nro = request.form.get('usuario')
        pw = request.form.get('password')
        palabra = request.form.get('palabra_seguridad').strip().upper()
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM usuarios WHERE nro_escuela = ?', (nro,)).fetchone()
        conn.close()
        
        if user and bcrypt.check_password_hash(user['password'], pw) and user['palabra_seguridad'] == palabra:
            session['logged_in'] = True
            session['nro_escuela'] = nro
            session['nombre_escuela'] = user['nombre_escuela']
            return redirect(url_for('dashboard'))
        return render_template('login.html', error="Datos incorrectos.")
    return render_template('login.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('logged_in'): return redirect(url_for('login'))
    if request.method == 'POST':
        conn = get_db_connection()
        fecha_pub = datetime.now().strftime("%d/%m/%Y %H:%M")
        conn.execute('''INSERT INTO suplencias 
            (fecha_llamado, departamento, localidad, nro_escuela, nombre_escuela, zona, turno, dias_suplencia, publicado) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (request.form['fecha_llamado'], request.form['depto'], request.form['localidad'], 
             session['nro_escuela'], session['nombre_escuela'], request.form['zona'], 
             request.form['turno'], request.form['dias_suplencia'], fecha_pub))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('dashboard.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)