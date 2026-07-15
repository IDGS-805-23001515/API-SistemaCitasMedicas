from flask import Flask, jsonify, request
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "clinica_medica.db"

def conectar_bd():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_bd():
    conn = conectar_bd()
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS especialidades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consultorios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_nombre TEXT NOT NULL,
            piso TEXT NOT NULL,
            ubicacion TEXT,
            estado TEXT NOT NULL DEFAULT 'Disponible'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_completo TEXT NOT NULL,
            especialidad_id INTEGER NOT NULL,
            cedula_profesional TEXT NOT NULL,
            consultorio_id INTEGER,
            telefono TEXT,
            correo TEXT,
            horario_atencion TEXT,
            estado TEXT NOT NULL DEFAULT 'Activo',
            FOREIGN KEY (especialidad_id) REFERENCES especialidades(id),
            FOREIGN KEY (consultorio_id) REFERENCES consultorios(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombres TEXT NOT NULL,
            apellidos TEXT NOT NULL,
            curp TEXT,
            fecha_nacimiento TEXT NOT NULL,
            sexo TEXT NOT NULL,
            telefono TEXT,
            correo TEXT,
            direccion TEXT,
            tipo_sangre TEXT,
            alergias TEXT,
            contacto_emergencia TEXT,
            estado TEXT NOT NULL DEFAULT 'Activo'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            medico_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            motivo_consulta TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Programada',
            observaciones TEXT,
            fecha_creacion TEXT NOT NULL,
            FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
            FOREIGN KEY (medico_id) REFERENCES medicos(id)
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM medicos")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO especialidades (nombre, descripcion) VALUES (?,?)", [
            ("Medicina General", "Atención médica primaria"),
            ("Pediatría", "Cuidado médico de niños"),
            ("Cardiología", "Enfermedades del corazón"),
            ("Ginecología", "Salud del sistema reproductor femenino"),
            ("Dermatología", "Cuidado y afecciones de la piel"),
            ("Neurología", "Sistema nervioso"),
            ("Oftalmología", "Salud visual"),
            ("Oncología", "Tratamiento del cáncer"),
            ("Traumatología", "Lesiones del aparato locomotor"),
            ("Endocrinología", "Sistema endocrino y hormonas"),
            ("Urología", "Sistema urinario"),
            ("Psiquiatría", "Salud mental"),
            ("Gastroenterología", "Aparato digestivo"),
            ("Neumología", "Aparato respiratorio"),
            ("Nefrología", "Función renal")
        ])
        
        cursor.executemany("INSERT INTO consultorios (numero_nombre, piso, ubicacion) VALUES (?,?,?)", [
            (f"Consultorio {i+100}", "Planta Baja" if i < 5 else "Primer Piso", f"Ala { 'Norte' if i%2==0 else 'Sur' }")
            for i in range(15)
        ])
        
        doctores_semilla = [
            ("Dr. Rios Vega", 3, "CED-9876543"), ("Dra. Martinez Luna", 2, "CED-1234567"),
            ("Dr. Alatorre Silva", 1, "CED-1111111"), ("Dra. Garmendia Cruz", 4, "CED-2222222"),
            ("Dr. Zúñiga Prieto", 5, "CED-3333333"), ("Dra. Pantoja Rosas", 6, "CED-4444444"),
            ("Dr. Benavídez Soto", 7, "CED-5555555"), ("Dra. Elizondo Mier", 8, "CED-6666666"),
            ("Dr. Campomanes Leal", 9, "CED-7777777"), ("Dra. Villalobos Ostos", 10, "CED-8888888"),
            ("Dr. Santacruz Tello", 11, "CED-9999999"), ("Dra. Castellanos Moro", 12, "CED-1010101"),
            ("Dr. Fuenmayor Vaca", 13, "CED-2020202"), ("Dra. Miramontes Terán", 14, "CED-3030303"),
            ("Dr. Archundia Soria", 15, "CED-4040404")
        ]
        
        cursor.executemany("""
            INSERT INTO medicos (nombre_completo, especialidad_id, cedula_profesional, consultorio_id, telefono, correo, horario_atencion) 
            VALUES (?, ?, ?, ?, '4771234567', 'doctor@clinica.com', '08:00 - 16:00')
        """, [(d[0], d[1], d[2], i+1) for i, d in enumerate(doctores_semilla)])
        
        cursor.executemany("INSERT INTO pacientes (nombres, apellidos, fecha_nacimiento, sexo, telefono, correo, tipo_sangre, alergias) VALUES (?,?,?,?,?,?,?,?)", [
            ("Carlos", "Gómez Escamilla", "1995-04-12", "Masculino", "4775556677", "carlos@correo.com", "O+", "Ninguna"),
            ("Ana", "López Belmonte", "2018-08-23", "Femenino", "4778889900", "ana@correo.com", "A-", "Penicilina")
        ])
        
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO citas (paciente_id, medico_id, fecha, hora, motivo_consulta, estado, fecha_creacion) VALUES (1, 1, '2026-07-15', '09:00', 'Revisión de los signos vitales', 'Programada', ?)", (ahora,))
        
    conn.commit()
    conn.close()

@app.route('/medicos', methods=['GET'])
def obtener_medicos():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        query = """
            SELECT m.*, e.nombre AS especialidad_nombre
            FROM medicos m
            INNER JOIN especialidades e ON m.especialidad_id = e.id
            ORDER BY m.nombre_completo ASC
        """
        cursor.execute(query)
        filas = cursor.fetchall()
        conn.close()
        return jsonify([dict(f) for f in filas]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/citas', methods=['GET'])
def obtener_citas():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        query = """
            SELECT c.id, c.paciente_id, (p.nombres || ' ' || p.apellidos) AS paciente, 
                   c.medico_id, m.nombre_completo AS medico, c.fecha, c.hora, 
                   c.motivo_consulta AS motivo, c.estado, c.observaciones
            FROM citas c
            INNER JOIN pacientes p ON c.paciente_id = p.id
            INNER JOIN medicos m ON c.medico_id = m.id
        """
        cursor.execute(query)
        filas = cursor.fetchall()
        conn.close()
        return jsonify([dict(f) for f in filas]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/citas', methods=['POST'])
def agregar_cita():
    data = request.get_json()
    if not data or not all(k in data for k in ('fecha', 'hora', 'motivo')):
        return jsonify({"error": "Parámetros obligatorios faltantes"}), 400
        
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        nombre_capturado = data.get('paciente', 'Paciente Temporal')
        partes = nombre_capturado.split(" ", 1)
        nombres = partes[0]
        apellidos = partes[1] if len(partes) > 1 else "Registrado desde App"
        
        cursor.execute("""
            INSERT INTO pacientes (nombres, apellidos, fecha_nacimiento, sexo, estado)
            VALUES (?, ?, '2026-01-01', 'Masculino', 'Activo')
        """, (nombres, apellidos))
        nuevo_paciente_id = cursor.lastrowid
        
        nombre_medico = data.get('medico', '')
        nombre_medico_limpio = nombre_medico.split(" (")[0]
        
        cursor.execute("SELECT id FROM medicos WHERE nombre_completo LIKE ?", (f"%{nombre_medico_limpio}%",))
        resultado_medico = cursor.fetchone()
        
        medico_id_real = resultado_medico[0] if resultado_medico else 1
        
        cursor.execute("""
            INSERT INTO citas (paciente_id, medico_id, fecha, hora, motivo_consulta, estado, observaciones, fecha_creacion)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (nuevo_paciente_id, medico_id_real, data['fecha'], data['hora'], data['motivo'], 
              data.get('estado', 'Programada'), data.get('observaciones', ''), ahora))
        
        nuevo_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({"mensaje": "Cita y Paciente registrados con éxito", "id": nuevo_id}), 201
    except Exception as e:
        if 'conn' in locals(): conn.close()
        return jsonify({"error": str(e)}), 500

@app.route('/citas/<int:cita_id>', methods=['PUT'])
def actualizar_cita(cita_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No se recibieron datos"}), 400
        
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM citas WHERE id = ?", (cita_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({"error": "Cita no encontrada en la base de datos"}), 404
            
        nombre_medico = data.get('medico', '')
        nombre_medico_limpio = nombre_medico.split(" (")[0]
        cursor.execute("SELECT id FROM medicos WHERE nombre_completo LIKE ?", (f"%{nombre_medico_limpio}%",))
        resultado_medico = cursor.fetchone()
        
        if resultado_medico:
            cursor.execute("""
                UPDATE citas 
                SET fecha = ?, hora = ?, motivo_consulta = ?, estado = ?, observaciones = ?, medico_id = ?
                WHERE id = ?
            """, (data.get('fecha', ''), data.get('hora', ''), data.get('motivo', ''), 
                  data.get('estado', 'Programada'), data.get('observaciones', ''), resultado_medico[0], cita_id))
        else:
            cursor.execute("""
                UPDATE citas 
                SET fecha = ?, hora = ?, motivo_consulta = ?, estado = ?, observaciones = ?
                WHERE id = ?
            """, (data.get('fecha', ''), data.get('hora', ''), data.get('motivo', ''), 
                  data.get('estado', 'Programada'), data.get('observaciones', ''), cita_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({"mensaje": "Cita actualizada correctamente", "status": "success"}), 200
    except Exception as e:
        if 'conn' in locals(): conn.close()
        return jsonify({"error": str(e)}), 500

@app.route('/citas/<int:cita_id>', methods=['DELETE'])
def eliminar_cita(cita_id):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM citas WHERE id = ?", (cita_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({"error": "Cita no encontrada"}), 404
            
        cursor.execute("DELETE FROM citas WHERE id = ?", (cita_id,))
        conn.commit()
        conn.close()
        return jsonify({"mensaje": "Cita eliminada correctamente"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    inicializar_bd()
    app.run(host='0.0.0.0', port=5000, debug=True)