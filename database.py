import sqlite3
from contextlib import contextmanager
from datetime import datetime
import os
from pathlib import Path



def get_database_path():
    """
    Determina la ruta correcta para la base de datos.
    En desarrollo: en la carpeta del proyecto
    En APK: en la carpeta de datos de la app
    """
    return "finanzas.db"


DATABASE_PATH = get_database_path()



@contextmanager
def get_db_connection():
    """
    Crea y gestiona conexiones a la base de datos.
    Se asegura de que la conexión se cierre automáticamente.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()



def init_database():
    """
    Crea todas las tablas si no existen.
    Inserta datos iniciales (categorías por defecto).
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,  -- ID automático único
                nombre TEXT NOT NULL UNIQUE,  -- Nombre de categoría (único)
                tipo TEXT NOT NULL CHECK(tipo IN ('INGRESO', 'GASTO')),  -- Solo estos valores
                presupuesto REAL DEFAULT 0.0,  -- Presupuesto máximo (para alertas)
                color TEXT DEFAULT '#2196F3',  -- Color para mostrar en la app
                icono TEXT DEFAULT '💰'  -- Emoji/icono para visualización
            )
        ''')

        # TABLA 2: TRANSACCIONES (registros de dinero)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transacciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,  -- ID automático
                tipo TEXT NOT NULL CHECK(tipo IN ('INGRESO', 'GASTO')),  -- INGRESO o GASTO
                monto REAL NOT NULL CHECK(monto > 0),  -- Cantidad positiva
                fecha DATE NOT NULL DEFAULT (date('now')),  -- Fecha automática si no se especifica
                descripcion TEXT,  -- Descripción opcional
                categoria_id INTEGER,  -- Relación con categorías
                FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
                -- Si se borra una categoría, las transacciones no se borran
            )
        ''')

        # TABLA 3: ALERTAS (notificaciones del sistema) - MIGRACIÓN INCLUIDA
        # Primero verificar si la tabla existe con la estructura antigua
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='alertas'")
        tabla_existe = cursor.fetchone()
        
        if tabla_existe:
            # Migrar tabla existente
            migrar_tabla_alertas(cursor)
        else:
            # Crear tabla nueva con estructura correcta
            cursor.execute('''
                CREATE TABLE alertas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mensaje TEXT NOT NULL,
                    tipo TEXT NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    leida INTEGER DEFAULT 0
                )
            ''')

        conn.commit()


        categorias_default = [

            ('Salario', 'INGRESO', '#4CAF50', '💼'),
            ('Freelance', 'INGRESO', '#8BC34A', '💻'),
            ('Inversiones', 'INGRESO', '#CDDC39', '📈'),
            ('Alimentación', 'GASTO', '#FF9800', '🍕'),
            ('Transporte', 'GASTO', '#FF5722', '🚗'),
            ('Vivienda', 'GASTO', '#795548', '🏠'),
            ('Entretenimiento', 'GASTO', '#9C27B0', '🎬'),
            ('Servicios', 'GASTO', '#2196F3', '💡'),
            ('Salud', 'GASTO', '#F44336', '🏥'),
            ('Educación', 'GASTO', '#3F51B5', '📚')
        ]

        cursor.executemany(
            """INSERT OR IGNORE INTO categorias 
               (nombre, tipo, color, icono) VALUES (?, ?, ?, ?)""",
            categorias_default
        )

        conn.commit()



def agregar_transaccion(tipo: str, monto: float, fecha: str, descripcion: str, categoria_id: int = None) -> int:
    """
    Agrega una nueva transacción a la base de datos.
    Retorna el ID de la transacción creada.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO transacciones (tipo, monto, fecha, descripcion, categoria_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (tipo, monto, fecha, descripcion, categoria_id))
        conn.commit()
        return cursor.lastrowid  # Devuelve el ID generado automáticamente


def obtener_transacciones(limite: int = 100, filtros: dict = None):
    """
    Obtiene transacciones con filtros opcionales.
    límite: máximo número de transacciones a devolver
    filtros: diccionario con criterios de búsqueda
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Consulta base con JOIN para obtener nombre de categoría
        query = """
            SELECT t.*, c.nombre as categoria_nombre, c.color as categoria_color
            FROM transacciones t 
            LEFT JOIN categorias c ON t.categoria_id = c.id
            WHERE 1=1
        """
        params = []

        if filtros:
            if 'tipo' in filtros and filtros['tipo'] != 'TODAS':
                query += " AND t.tipo = ?"
                params.append(filtros['tipo'])

            if 'categoria_id' in filtros and filtros['categoria_id']:
                query += " AND t.categoria_id = ?"
                params.append(filtros['categoria_id'])

            if 'fecha_inicio' in filtros:
                query += " AND t.fecha >= ?"
                params.append(filtros['fecha_inicio'])

            if 'fecha_fin' in filtros:
                query += " AND t.fecha <= ?"
                params.append(filtros['fecha_fin'])

            if 'busqueda' in filtros and filtros['busqueda']:
                query += " AND (t.descripcion LIKE ? OR c.nombre LIKE ?)"
                search_term = f"%{filtros['busqueda']}%"
                params.extend([search_term, search_term])

        # Ordenar por fecha (más reciente primero) y limitar resultados
        query += " ORDER BY t.fecha DESC LIMIT ?"
        params.append(limite)

        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]  # Convierte a lista de diccionarios


def eliminar_transaccion(transaccion_id: int) -> bool:
    """
    Elimina una transacción por su ID.
    Retorna True si se eliminó, False si no existía.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transacciones WHERE id = ?", (transaccion_id,))
        conn.commit()
        return cursor.rowcount > 0  # rowcount = número de filas afectadas



def obtener_categorias(tipo: str = None):
    """
    Obtiene todas las categorías, opcionalmente filtradas por tipo.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if tipo:
            cursor.execute(
                "SELECT * FROM categorias WHERE tipo = ? ORDER BY nombre",
                (tipo,)
            )
        else:
            cursor.execute("SELECT * FROM categorias ORDER BY tipo, nombre")
        return [dict(row) for row in cursor.fetchall()]


def obtener_categoria_por_id(categoria_id: int):
    """
    Obtiene una categoría específica por su ID.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categorias WHERE id = ?", (categoria_id,))
        resultado = cursor.fetchone()
        return dict(resultado) if resultado else None



def obtener_resumen_mensual(mes: int, año: int) -> dict:
    """
    Calcula ingresos, gastos y balance de un mes específico.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                SUM(CASE WHEN tipo = 'INGRESO' THEN monto ELSE 0 END) as total_ingresos,
                SUM(CASE WHEN tipo = 'GASTO' THEN monto ELSE 0 END) as total_gastos
            FROM transacciones 
            WHERE strftime('%Y-%m', fecha) = ?
        ''', (f"{año:04d}-{mes:02d}",))  # Formato: "2024-11"

        resultado = cursor.fetchone()
        ingresos = resultado['total_ingresos'] or 0.0  # Si es None, usa 0.0
        gastos = resultado['total_gastos'] or 0.0

        return {
            'ingresos': ingresos,
            'gastos': gastos,
            'balance': ingresos - gastos
        }


def obtener_ingresos_mes_actual() -> float:
    """
    Obtiene el total de ingresos del mes actual.
    """
    hoy = datetime.now()
    resumen = obtener_resumen_mensual(hoy.month, hoy.year)
    return resumen['ingresos']


def obtener_gastos_mes_actual() -> float:
    """
    Obtiene el total de gastos del mes actual.
    """
    hoy = datetime.now()
    resumen = obtener_resumen_mensual(hoy.month, hoy.year)
    return resumen['gastos']



def crear_alerta(mensaje: str, tipo: str = 'INFO'):
    """
    Crea una nueva alerta en el sistema.
    Tipos: 'INFO', 'SUCCESS', 'WARNING', 'ERROR'
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO alertas (mensaje, tipo) VALUES (?, ?)",
            (mensaje, tipo)
        )
        conn.commit()


def crear_alerta_transaccion(tipo_transaccion: str, monto: float, exito: bool = True):
    """
    Crea alertas específicas para transacciones.
    """
    if exito:
        tipo_texto = "ingreso" if tipo_transaccion == "INGRESO" else "gasto"
        mensaje = f"✅ {tipo_texto.capitalize()} de ${monto:,.2f} agregado exitosamente"
        crear_alerta(mensaje, "INFO")  # Usar tipo compatible
    else:
        mensaje = f"❌ Error al agregar transacción de ${monto:,.2f}"
        crear_alerta(mensaje, "CRITICO")  # Usar tipo compatible


def obtener_alertas_no_leidas(limite: int = 5):
    """
    Obtiene las alertas no leídas más recientes (máximo 5).
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM alertas WHERE leida = 0 ORDER BY fecha DESC LIMIT ?",
            (limite,)
        )
        return [dict(row) for row in cursor.fetchall()]


def limpiar_alertas_antiguas():
    """
    Elimina alertas de más de 7 días para mantener la base limpia.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM alertas WHERE fecha < datetime('now', '-7 days')"
        )
        conn.commit()


def marcar_alerta_como_leida(alerta_id: int):
    """
    Marca una alerta como leída.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE alertas SET leida = 1 WHERE id = ?",
            (alerta_id,)
        )
        conn.commit()


def migrar_tabla_alertas(cursor):
    """
    Migra la tabla de alertas para soportar los nuevos tipos.
    """
    try:
        # Crear tabla temporal con nueva estructura
        cursor.execute('''
            CREATE TABLE alertas_temp (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mensaje TEXT NOT NULL,
                tipo TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                leida INTEGER DEFAULT 0
            )
        ''')
        
        # Copiar datos existentes
        cursor.execute('''
            INSERT INTO alertas_temp (id, mensaje, tipo, fecha, leida)
            SELECT id, mensaje, tipo, fecha, leida FROM alertas
        ''')
        
        # Eliminar tabla antigua
        cursor.execute('DROP TABLE alertas')
        
        # Renombrar tabla temporal
        cursor.execute('ALTER TABLE alertas_temp RENAME TO alertas')
        
        print("✅ Tabla de alertas migrada exitosamente")
        
    except Exception as e:
        print(f"Error en migración de alertas: {e}")
        # Si falla la migración, crear tabla nueva
        cursor.execute('DROP TABLE IF EXISTS alertas_temp')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mensaje TEXT NOT NULL,
                tipo TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                leida INTEGER DEFAULT 0
            )
        ''')


def verificar_conexion() -> bool:
    """
    Verifica que la base de datos esté accesible.
    """
    try:
        with get_db_connection():
            return True
    except:
        return False

def limpiar_datos_prueba():
    """
    Elimina todas las transacciones y alertas para empezar limpio.
    USAR CON CUIDADO - Esta función elimina TODOS los datos.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Eliminar todas las transacciones
        cursor.execute("DELETE FROM transacciones")
        
        # Eliminar todas las alertas
        cursor.execute("DELETE FROM alertas")
        
        # Reiniciar los contadores de ID
        cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('transacciones', 'alertas')")
        
        conn.commit()
        
        print("🗑️ Todos los datos de prueba han sido eliminados")
        return True


def contar_transacciones() -> int:
    """
    Cuenta el número total de transacciones en la base de datos.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transacciones")
        return cursor.fetchone()[0]