# 1. IMPORTACIONES
from dataclasses import dataclass  # Para crear clases de datos fácilmente
from datetime import date  # Para manejar fechas
from typing import Optional  # Para indicar valores opcionales

# 2. CLASE CATEGORÍA
@dataclass
class Categoria:
    """
    Representa una categoría para clasificar transacciones.
    """
    id: Optional[int]  # ID opcional (None cuando es nueva)
    nombre: str  # Nombre de la categoría (ej: "Alimentación")
    tipo: str  # 'INGRESO' o 'GASTO'
    presupuesto: float = 0.0  # Presupuesto máximo (para control)
    color: str = '#2196F3'  # Color hexadecimal para la UI
    icono: str = '💰'  # Icono/emoji para visualización

# 3. CLASE TRANSACCIÓN
@dataclass
class Transaccion:
    """
    Representa una transacción financiera (ingreso o gasto).
    """
    id: Optional[int]  # ID opcional
    tipo: str  # 'INGRESO' o 'GASTO'
    monto: float  # Cantidad de dinero
    fecha: date  # Fecha de la transacción
    descripcion: str  # Descripción/detalle
    categoria_id: Optional[int] = None  # ID de categoría (opcional)

# 4. CLASE ALERTA
@dataclass
class Alerta:
    """
    Representa una alerta/notificación del sistema.
    """
    id: Optional[int]  # ID opcional
    mensaje: str  # Texto de la alerta
    tipo: str  # 'INFO', 'ADVERTENCIA', 'CRITICO'
    fecha: date  # Fecha de creación
    leida: bool = False  # Estado de lectura

# 5. CLASE RESULTADO (para operaciones)
@dataclass
class ResultadoOperacion:
    """
    Resultado de una operación en la base de datos.
    """
    exito: bool  # True si la operación fue exitosa
    mensaje: str  # Mensaje descriptivo
    datos: Optional[dict] = None  # Datos adicionales (opcional)
    error: Optional[str] = None  # Mensaje de error (si hubo)