# 1. IMPORTACIONES
import re  # Para expresiones regulares
from datetime import datetime  # Para validar fechas


# 2. VALIDADOR DE MONTO
def validar_monto(monto: str) -> tuple[bool, str]:
    """
    Valida que un monto sea un número positivo.
    Retorna: (es_válido, mensaje_error)
    """
    if not monto or monto.strip() == "":
        return False, "El monto no puede estar vacío"

    try:
        valor = float(monto)
        if valor <= 0:
            return False, "El monto debe ser mayor a 0"
        if valor > 1000000000:  # Límite de 1 billón
            return False, "El monto es demasiado grande"
        return True, ""
    except ValueError:
        return False, "El monto debe ser un número válido"


# 3. VALIDADOR DE FECHA
def validar_fecha(fecha_str: str, formato: str = "%Y-%m-%d") -> tuple[bool, str]:
    """
    Valida que una fecha tenga el formato correcto y sea válida.
    """
    if not fecha_str:
        return False, "La fecha no puede estar vacía"

    try:
        fecha = datetime.strptime(fecha_str, formato)

        # Verificar que no sea fecha futura (opcional)
        hoy = datetime.now()
        if fecha.date() > hoy.date():
            return False, "La fecha no puede ser futura"

        # Verificar que no sea demasiado antigua (ej: más de 10 años)
        if (hoy.year - fecha.year) > 10:
            return False, "La fecha no puede ser mayor a 10 años"

        return True, ""
    except ValueError:
        return False, f"La fecha debe tener formato {formato} (ej: 2024-11-20)"


# 4. VALIDADOR DE DESCRIPCIÓN
def validar_descripcion(descripcion: str) -> tuple[bool, str]:
    """
    Valida una descripción de transacción.
    """
    if not descripcion or descripcion.strip() == "":
        return False, "La descripción no puede estar vacía"

    descripcion = descripcion.strip()

    # Validar longitud
    if len(descripcion) < 3:
        return False, "La descripción debe tener al menos 3 caracteres"
    if len(descripcion) > 200:
        return False, "La descripción no puede exceder 200 caracteres"

    # Validar caracteres especiales peligrosos
    caracteres_peligrosos = re.findall(r'[<>{}[\]]', descripcion)
    if caracteres_peligrosos:
        return False, "La descripción contiene caracteres no permitidos"

    return True, ""


# 5. VALIDADOR DE TIPO
def validar_tipo(tipo: str) -> tuple[bool, str]:
    """
    Valida que el tipo sea 'INGRESO' o 'GASTO'.
    """
    tipos_validos = ['INGRESO', 'GASTO']

    if not tipo:
        return False, "Debe seleccionar un tipo"

    tipo_upper = tipo.upper()
    if tipo_upper not in tipos_validos:
        return False, f"Tipo debe ser {', '.join(tipos_validos)}"

    return True, ""


# 6. VALIDADOR COMPLETO DE TRANSACCIÓN
def validar_transaccion(tipo: str, monto: str, fecha: str, descripcion: str) -> dict:
    """
    Valida todos los campos de una transacción.
    Retorna un diccionario con resultados.
    """
    resultados = {
        'valido': True,
        'errores': {},
        'datos_validados': {}
    }

    # Validar tipo
    tipo_valido, error_tipo = validar_tipo(tipo)
    if not tipo_valido:
        resultados['valido'] = False
        resultados['errores']['tipo'] = error_tipo
    else:
        resultados['datos_validados']['tipo'] = tipo.upper()

    # Validar monto
    monto_valido, error_monto = validar_monto(monto)
    if not monto_valido:
        resultados['valido'] = False
        resultados['errores']['monto'] = error_monto
    else:
        resultados['datos_validados']['monto'] = float(monto)

    # Validar fecha
    fecha_valida, error_fecha = validar_fecha(fecha)
    if not fecha_valida:
        resultados['valido'] = False
        resultados['errores']['fecha'] = error_fecha
    else:
        resultados['datos_validados']['fecha'] = fecha

    # Validar descripción
    descripcion_valida, error_descripcion = validar_descripcion(descripcion)
    if not descripcion_valida:
        resultados['valido'] = False
        resultados['errores']['descripcion'] = error_descripcion
    else:
        resultados['datos_validados']['descripcion'] = descripcion.strip()

    return resultados


# 7. VALIDADOR DE CATEGORÍA
def validar_categoria(nombre: str, tipo: str) -> tuple[bool, str]:
    """
    Valida los datos de una categoría.
    """
    if not nombre or nombre.strip() == "":
        return False, "El nombre de categoría no puede estar vacío"

    nombre = nombre.strip()

    if len(nombre) < 2:
        return False, "El nombre debe tener al menos 2 caracteres"
    if len(nombre) > 50:
        return False, "El nombre no puede exceder 50 caracteres"

    tipo_valido, error_tipo = validar_tipo(tipo)
    if not tipo_valido:
        return False, error_tipo

    return True, ""


# 8. FORMATEADOR DE MONTO
def formatear_monto(monto: float) -> str:
    """
    Formatea un monto para mostrar en la UI.
    """
    return f"${monto:,.2f}"  # Ej: $1,250.50