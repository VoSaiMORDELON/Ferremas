import os
import sqlite3
from datetime import datetime

# Ruta base del archivo actual
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Ruta directa a la base de datos
DB_PATH = os.path.join(BASE_DIR, "ferremas.db")

def eliminar_tabla_antigua():
    """
    Elimina la tabla antigua de transbank_transactions si existe
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DROP TABLE IF EXISTS transbank_transactions")
        conn.commit()
        conn.close()
        print("✅ Tabla antigua eliminada correctamente")
    except sqlite3.Error as e:
        print(f"❌ Error al eliminar tabla antigua: {e}")

def crear_base():
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        # Crear tabla de productos si no existe
        cur.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT,
                marca TEXT,
                modelo TEXT,
                precio INTEGER,
                stock INTEGER
            )
        """)

        # Crear tabla de contactos si no existe
        cur.execute("""
            CREATE TABLE IF NOT EXISTS contacto (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                telefono TEXT NOT NULL,
                correo TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha_creacion TIMESTAMP NOT NULL
            )
        """)

        # Crear tabla de transacciones si no existe
        cur.execute('''CREATE TABLE IF NOT EXISTS transacciones
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      orden_compra TEXT NOT NULL,
                      token TEXT NOT NULL,
                      monto INTEGER NOT NULL,
                      estado TEXT NOT NULL,
                      fecha_creacion TIMESTAMP NOT NULL,
                      fecha_actualizacion TIMESTAMP,
                      response_code TEXT,
                      detalle_productos TEXT)''')

        con.commit()
        con.close()
        print(f"✅ Base de datos lista en: {DB_PATH}")
    except sqlite3.Error as e:
        print(f"❌ Error al crear la base de datos: {e}")

def obtener_todos_productos():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM productos')
    productos = c.fetchall()
    conn.close()
    return productos

def registrar_transaccion(orden_compra, token, monto, estado, detalle_productos):
    """
    Registra una nueva transacción en la base de datos
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        c.execute('''INSERT INTO transacciones 
                    (orden_compra, token, monto, estado, fecha_creacion, detalle_productos)
                    VALUES (?, ?, ?, ?, ?, ?)''',
                (orden_compra, token, monto, estado, fecha_actual, detalle_productos))
        
        conn.commit()
        conn.close()
        print(f"✅ Transacción registrada: Orden={orden_compra}, Token={token}")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error al registrar la transacción: {e}")
        return False

def actualizar_estado_transaccion(token, estado, response_code=None):
    """
    Actualiza el estado de una transacción existente
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        if response_code is not None:
            c.execute('''UPDATE transacciones 
                        SET estado = ?, fecha_actualizacion = ?, response_code = ?
                        WHERE token = ?''',
                    (estado, fecha_actual, response_code, token))
        else:
            c.execute('''UPDATE transacciones 
                        SET estado = ?, fecha_actualizacion = ?
                        WHERE token = ?''',
                    (estado, fecha_actual, token))
        
        conn.commit()
        conn.close()
        print(f"✅ Estado de transacción actualizado: Token={token}, Estado={estado}")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error al actualizar estado de la transacción: {e}")
        return False

def obtener_transaccion(token):
    """
    Obtiene los detalles de una transacción por su token
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''SELECT id, orden_compra, token, monto, estado, 
                           fecha_creacion, fecha_actualizacion, response_code, 
                           detalle_productos 
                    FROM transacciones 
                    WHERE token = ?''', (token,))
        row = c.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'orden_compra': row[1],
                'token': row[2],
                'monto': row[3],
                'estado': row[4],
                'fecha_creacion': row[5],
                'fecha_actualizacion': row[6],
                'response_code': row[7],
                'detalle_productos': row[8]
            }
        return None
        
    except sqlite3.Error as e:
        print(f"❌ Error al obtener la transacción: {e}")
        return None

def obtener_todas_transacciones():
    """
    Obtiene todas las transacciones de la base de datos
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''SELECT id, orden_compra, token, monto, estado, 
                           fecha_creacion, fecha_actualizacion, response_code, 
                           detalle_productos 
                    FROM transacciones 
                    ORDER BY fecha_creacion DESC''')
        rows = c.fetchall()
        conn.close()
        
        transacciones = []
        for row in rows:
            transacciones.append({
                'id': row[0],
                'orden_compra': row[1],
                'token': row[2],
                'monto': row[3],
                'estado': row[4],
                'fecha_creacion': row[5],
                'fecha_actualizacion': row[6],
                'response_code': row[7],
                'detalle_productos': row[8]
            })
        return transacciones
        
    except sqlite3.Error as e:
        print(f"❌ Error al obtener las transacciones: {e}")
        return []

def obtener_transaccion_por_orden(orden_compra):
    """
    Obtiene una transacción por su número de orden de compra
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''SELECT id, orden_compra, token, monto, estado, 
                           fecha_creacion, fecha_actualizacion, response_code, 
                           detalle_productos 
                    FROM transacciones 
                    WHERE orden_compra = ?''', (orden_compra,))
        row = c.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'orden_compra': row[1],
                'token': row[2],
                'monto': row[3],
                'estado': row[4],
                'fecha_creacion': row[5],
                'fecha_actualizacion': row[6],
                'response_code': row[7],
                'detalle_productos': row[8]
            }
        return None
        
    except sqlite3.Error as e:
        print(f"❌ Error al obtener la transacción: {e}")
        return None

def registrar_transaccion_nueva(orden_compra, token, monto, estado, detalle_productos):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    c.execute('''INSERT INTO transacciones 
                 (orden_compra, token, monto, estado, fecha_creacion, detalle_productos)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (orden_compra, token, monto, estado, fecha_actual, detalle_productos))
    
    conn.commit()
    conn.close()

def insertar_producto(nombre, marca, modelo, precio, stock):
    """
    Inserta un nuevo producto en la base de datos
    """
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        
        cur.execute("""
            INSERT INTO productos (nombre, marca, modelo, precio, stock)
            VALUES (?, ?, ?, ?, ?)
        """, (nombre, marca, modelo, precio, stock))
        
        con.commit()
        producto_id = cur.lastrowid
        con.close()
        
        print(f"✅ Producto registrado con ID: {producto_id}")
        return producto_id
        
    except sqlite3.Error as e:
        print(f"❌ Error al registrar el producto: {e}")
        return None

def obtener_transaccion_nueva(token):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM transacciones WHERE token = ?', (token,))
    transaccion = c.fetchone()
    conn.close()
    return transaccion

def eliminar_transaccion_por_token(token):
    """
    Elimina una transacción de la base de datos por su token
    Retorna True si la eliminación fue exitosa, False en caso contrario
    """
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        
        # Verificar si la transacción existe
        cur.execute("SELECT id FROM transacciones WHERE token = ?", (token,))
        if not cur.fetchone():
            return False
            
        # Eliminar la transacción
        cur.execute("DELETE FROM transacciones WHERE token = ?", (token,))
        con.commit()
        
        return True
    except sqlite3.Error as e:
        print(f"Error al eliminar transacción: {e}")
        return False
    finally:
        if con:
            con.close()

def obtener_transaccion_por_id(id):
    """
    Obtiene los detalles de una transacción por su ID
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''SELECT id, orden_compra, token, monto, estado, 
                           fecha_creacion, fecha_actualizacion, response_code, 
                           detalle_productos 
                    FROM transacciones 
                    WHERE id = ?''', (id,))
        row = c.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'orden_compra': row[1],
                'token': row[2],
                'monto': row[3],
                'estado': row[4],
                'fecha_creacion': row[5],
                'fecha_actualizacion': row[6],
                'response_code': row[7],
                'detalle_productos': row[8]
            }
        return None
        
    except sqlite3.Error as e:
        print(f"❌ Error al obtener la transacción: {e}")
        return None

def eliminar_transaccion_por_id(id):
    """
    Elimina una transacción de la base de datos por su ID
    Retorna True si la eliminación fue exitosa, False en caso contrario
    """
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        
        # Verificar si la transacción existe
        cur.execute("SELECT id FROM transacciones WHERE id = ?", (id,))
        if not cur.fetchone():
            return False
            
        # Eliminar la transacción
        cur.execute("DELETE FROM transacciones WHERE id = ?", (id,))
        con.commit()
        
        return True
    except sqlite3.Error as e:
        print(f"Error al eliminar transacción: {e}")
        return False
    finally:
        if con:
            con.close()

def actualizar_transaccion_por_id(id, datos):
    """
    Actualiza una transacción existente por su ID
    datos: diccionario con los campos a actualizar
    Retorna True si la actualización fue exitosa, False en caso contrario
    """
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        
        # Verificar si la transacción existe
        cur.execute("SELECT id FROM transacciones WHERE id = ?", (id,))
        if not cur.fetchone():
            return False
        
        # Construir la consulta de actualización
        campos = []
        valores = []
        for campo, valor in datos.items():
            campos.append(f"{campo} = ?")
            valores.append(valor)
        
        # Agregar fecha de actualización
        campos.append("fecha_actualizacion = ?")
        valores.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Agregar ID al final de los valores
        valores.append(id)
        
        # Ejecutar la actualización
        query = f"UPDATE transacciones SET {', '.join(campos)} WHERE id = ?"
        cur.execute(query, valores)
        con.commit()
        
        return True
    except sqlite3.Error as e:
        print(f"Error al actualizar transacción: {e}")
        return False
    finally:
        if con:
            con.close()

def obtener_producto_por_id(id):
    """
    Obtiene un producto específico por su ID
    Retorna None si el producto no existe
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM productos WHERE id = ?', (id,))
        producto = c.fetchone()
        conn.close()
        return producto
    except sqlite3.Error as e:
        print(f"❌ Error al obtener el producto: {e}")
        return None

def eliminar_producto_por_id(id):
    """
    Elimina un producto de la base de datos por su ID
    Retorna True si la eliminación fue exitosa, False en caso contrario
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Verificar si el producto existe
        c.execute("SELECT id FROM productos WHERE id = ?", (id,))
        if not c.fetchone():
            return False
            
        # Eliminar el producto
        c.execute("DELETE FROM productos WHERE id = ?", (id,))
        conn.commit()
        
        return True
    except sqlite3.Error as e:
        print(f"❌ Error al eliminar el producto: {e}")
        return False
    finally:
        if conn:
            conn.close()

def actualizar_producto_por_id(id, datos):
    """
    Actualiza un producto existente por su ID
    datos: diccionario con los campos a actualizar
    Retorna True si la actualización fue exitosa, False en caso contrario
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Verificar si el producto existe
        c.execute("SELECT id FROM productos WHERE id = ?", (id,))
        if not c.fetchone():
            return False
        
        # Construir la consulta de actualización
        campos = []
        valores = []
        for campo, valor in datos.items():
            campos.append(f"{campo} = ?")
            valores.append(valor)
        
        # Agregar ID al final de los valores
        valores.append(id)
        
        # Ejecutar la actualización
        query = f"UPDATE productos SET {', '.join(campos)} WHERE id = ?"
        c.execute(query, valores)
        conn.commit()
        
        return True
    except sqlite3.Error as e:
        print(f"❌ Error al actualizar el producto: {e}")
        return False
    finally:
        if conn:
            conn.close()

def insertar_contacto(nombre, apellido, telefono, correo, mensaje):
    """
    Inserta un nuevo contacto en la base de datos
    """
    try:
        # Asegurarse de que la tabla existe
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Verificar si la tabla existe, si no, crearla
        c.execute("""
            CREATE TABLE IF NOT EXISTS contacto (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                telefono TEXT NOT NULL,
                correo TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha_creacion TIMESTAMP NOT NULL
            )
        """)
        
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Insertar el nuevo contacto
        c.execute('''INSERT INTO contacto 
                    (nombre, apellido, telefono, correo, mensaje, fecha_creacion)
                    VALUES (?, ?, ?, ?, ?, ?)''',
                (nombre, apellido, telefono, correo, mensaje, fecha_actual))
        
        conn.commit()
        print(f"✅ Contacto guardado correctamente: {nombre} {apellido}")
        return True
    except sqlite3.Error as e:
        print(f"❌ Error al guardar el contacto en la base de datos: {e}")
        return False
    finally:
        if conn:
            conn.close()

def obtener_contactos():
    """
    Obtiene todos los contactos de la base de datos
    Retorna una lista de diccionarios con los datos de cada contacto
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''SELECT id, nombre, apellido, telefono, correo, mensaje, fecha_creacion 
                    FROM contacto 
                    ORDER BY fecha_creacion DESC''')
        contactos = c.fetchall()
        conn.close()
        
        return [{
            'id': contacto[0],
            'nombre': contacto[1],
            'apellido': contacto[2],
            'telefono': contacto[3],
            'correo': contacto[4],
            'mensaje': contacto[5],
            'fecha_creacion': contacto[6]
        } for contacto in contactos]
        
    except sqlite3.Error as e:
        print(f"❌ Error al obtener los contactos: {e}")
        return []

def eliminar_contacto(id):
    """
    Elimina un contacto de la base de datos por su ID
    Retorna True si se eliminó correctamente, False si hubo un error o no existe
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Verificar si el contacto existe
        c.execute("SELECT id FROM contacto WHERE id = ?", (id,))
        if not c.fetchone():
            print(f"❌ Contacto con ID {id} no encontrado")
            return False
            
        # Eliminar el contacto
        c.execute("DELETE FROM contacto WHERE id = ?", (id,))
        conn.commit()
        
        print(f"✅ Contacto con ID {id} eliminado correctamente")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error al eliminar el contacto: {e}")
        return False
    finally:
        if conn:
            conn.close()

def actualizar_contacto(id, datos):
    """
    Actualiza un contacto existente por su ID
    datos: diccionario con los campos a actualizar
    Retorna True si se actualizó correctamente, False si hubo un error o no existe
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Verificar si el contacto existe
        c.execute("SELECT id FROM contacto WHERE id = ?", (id,))
        if not c.fetchone():
            print(f"❌ Contacto con ID {id} no encontrado")
            return False
        
        # Construir la consulta de actualización
        campos = []
        valores = []
        for campo, valor in datos.items():
            if campo in ['nombre', 'apellido', 'telefono', 'correo', 'mensaje']:
                campos.append(f"{campo} = ?")
                valores.append(valor)
        
        if not campos:
            print("❌ No se proporcionaron campos válidos para actualizar")
            return False
        
        # Agregar fecha de actualización
        campos.append("fecha_creacion = ?")
        valores.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Agregar ID al final de los valores
        valores.append(id)
        
        # Ejecutar la actualización
        query = f"UPDATE contacto SET {', '.join(campos)} WHERE id = ?"
        c.execute(query, valores)
        conn.commit()
        
        print(f"✅ Contacto con ID {id} actualizado correctamente")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error al actualizar el contacto: {e}")
        return False
    finally:
        if conn:
            conn.close()