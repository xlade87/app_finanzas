# 1. IMPORTACIONES
import openpyxl  # Para crear archivos Excel
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill  # Estilos Excel
from reportlab.lib import colors  # Para colores en PDF
from reportlab.lib.pagesizes import letter  # Tamaño de página carta
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer  # Elementos PDF
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # Estilos PDF
from datetime import datetime  # Para fechas
import os  # Para manejo de archivos
from database import obtener_transacciones  # Para obtener datos


# 2. EXPORTAR A EXCEL
def exportar_a_excel(filtros: dict = None, ruta_archivo: str = None):
    """
    Exporta transacciones a un archivo Excel (.xlsx).
    """
    if ruta_archivo is None:
        # Crear nombre de archivo con fecha
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta_archivo = f"reporte_transacciones_{fecha_actual}.xlsx"

    # Obtener datos de la base de datos
    transacciones = obtener_transacciones(limite=1000, filtros=filtros)

    # Crear libro de Excel
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Transacciones"

    # ENCABEZADOS
    encabezados = ['ID', 'Fecha', 'Tipo', 'Categoría', 'Descripción', 'Monto', 'Balance']
    hoja.append(encabezados)

    # ESTILOS PARA ENCABEZADOS
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")

    for col in range(1, len(encabezados) + 1):
        celda = hoja.cell(row=1, column=col)
        celda.font = header_font
        celda.fill = header_fill
        celda.alignment = header_alignment

    # AGREGAR DATOS
    balance_acumulado = 0.0

    for i, trans in enumerate(transacciones, start=2):
        # Calcular balance
        if trans['tipo'] == 'INGRESO':
            balance_acumulado += trans['monto']
        else:
            balance_acumulado -= trans['monto']

        # Preparar datos de la fila
        fila = [
            trans['id'],
            trans['fecha'],
            'Ingreso' if trans['tipo'] == 'INGRESO' else 'Gasto',
            trans.get('categoria_nombre', 'Sin categoría'),
            trans['descripcion'],
            f"${trans['monto']:,.2f}",
            f"${balance_acumulado:,.2f}"
        ]

        hoja.append(fila)

        # APLICAR ESTILOS A LA FILA
        tipo_color = "C6EFCE" if trans['tipo'] == 'INGRESO' else "FFC7CE"  # Verde claro / Rojo claro
        fila_fill = PatternFill(start_color=tipo_color, end_color=tipo_color, fill_type="solid")

        for col in range(1, len(fila) + 1):
            celda = hoja.cell(row=i, column=col)
            celda.fill = fila_fill

    # AJUSTAR ANCHO DE COLUMNAS
    for col in hoja.columns:
        max_length = 0
        col_letra = col[0].column_letter
        for celda in col:
            try:
                if len(str(celda.value)) > max_length:
                    max_length = len(str(celda.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        hoja.column_dimensions[col_letra].width = adjusted_width

    # AGREGAR RESUMEN
    hoja.append([])  # Fila vacía

    # Calcular totales
    total_ingresos = sum(t['monto'] for t in transacciones if t['tipo'] == 'INGRESO')
    total_gastos = sum(t['monto'] for t in transacciones if t['tipo'] == 'GASTO')
    balance_final = total_ingresos - total_gastos

    resumen = [
        ['RESUMEN', ''],
        ['Total Ingresos:', f"${total_ingresos:,.2f}"],
        ['Total Gastos:', f"${total_gastos:,.2f}"],
        ['Balance Final:', f"${balance_final:,.2f}"],
    ]

    for fila in resumen:
        hoja.append(fila)

    # Estilo para resumen
    for i in range(len(transacciones) + 3, len(transacciones) + 7):
        celda_titulo = hoja.cell(row=i, column=1)
        celda_titulo.font = Font(bold=True)

        celda_valor = hoja.cell(row=i, column=2)
        if 'Balance' in str(celda_titulo.value):
            color_balance = "C6EFCE" if balance_final >= 0 else "FFC7CE"
            celda_valor.fill = PatternFill(start_color=color_balance, end_color=color_balance, fill_type="solid")

    # GUARDAR ARCHIVO
    libro.save(ruta_archivo)
    return ruta_archivo


# 3. EXPORTAR A PDF
def exportar_a_pdf(filtros: dict = None, ruta_archivo: str = None):
    """
    Exporta transacciones a un archivo PDF.
    """
    if ruta_archivo is None:
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta_archivo = f"reporte_transacciones_{fecha_actual}.pdf"

    # Obtener datos
    transacciones = obtener_transacciones(limite=100, filtros=filtros)

    # Crear documento PDF
    doc = SimpleDocTemplate(ruta_archivo, pagesize=letter)
    elementos = []
    estilos = getSampleStyleSheet()

    # TÍTULO
    titulo_estilo = ParagraphStyle(
        'CustomTitle',
        parent=estilos['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Centrado
    )
    titulo = Paragraph("Reporte de Transacciones Financieras", titulo_estilo)
    elementos.append(titulo)

    # FECHA DE GENERACIÓN
    fecha_estilo = ParagraphStyle(
        'FechaStyle',
        parent=estilos['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=1
    )
    fecha_texto = Paragraph(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}", fecha_estilo)
    elementos.append(fecha_texto)
    elementos.append(Spacer(1, 20))

    # RESUMEN
    total_ingresos = sum(t['monto'] for t in transacciones if t['tipo'] == 'INGRESO')
    total_gastos = sum(t['monto'] for t in transacciones if t['tipo'] == 'GASTO')
    balance = total_ingresos - total_gastos

    resumen_datos = [
        ['CONCEPTO', 'VALOR'],
        ['Total Ingresos', f"${total_ingresos:,.2f}"],
        ['Total Gastos', f"${total_gastos:,.2f}"],
        ['Balance', f"${balance:,.2f}"]
    ]

    resumen_tabla = Table(resumen_datos, colWidths=[200, 100])
    resumen_tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#C6EFCE')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#FFC7CE')),
        ('BACKGROUND', (0, 3), (-1, 3), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elementos.append(resumen_tabla)
    elementos.append(Spacer(1, 30))

    # TABLA DE TRANSACCIONES
    if transacciones:
        # Preparar datos para la tabla
        datos_tabla = [['ID', 'Fecha', 'Tipo', 'Categoría', 'Descripción', 'Monto']]

        for trans in transacciones:
            tipo_texto = 'Ingreso' if trans['tipo'] == 'INGRESO' else 'Gasto'
            categoria = trans.get('categoria_nombre', 'Sin categoría')
            descripcion = trans['descripcion'][:30] + '...' if len(trans['descripcion']) > 30 else trans['descripcion']

            datos_tabla.append([
                trans['id'],
                trans['fecha'],
                tipo_texto,
                categoria,
                descripcion,
                f"${trans['monto']:,.2f}"
            ])

        # Crear tabla
        tabla = Table(datos_tabla, colWidths=[40, 70, 60, 80, 150, 80])

        # Estilos de la tabla
        estilo_tabla = TableStyle([
            # Encabezado
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

            # Filas de datos
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.whitesmoke]),

            # Colores por tipo
            ('TEXTCOLOR', (2, 1), (2, -1),
             lambda r, c, datos=datos_tabla:
             colors.green if datos[r][2] == 'Ingreso' else colors.red),
        ])

        tabla.setStyle(estilo_tabla)
        elementos.append(tabla)
    else:
        # Mensaje si no hay transacciones
        sin_datos = Paragraph("No hay transacciones para mostrar.", estilos['Normal'])
        elementos.append(sin_datos)

    # PIE DE PÁGINA
    elementos.append(Spacer(1, 50))
    pie_pagina = Paragraph(
        "© 2024 App Financiera - Reporte generado automáticamente",
        ParagraphStyle('PiePagina', parent=estilos['Normal'], fontSize=8, textColor=colors.grey)
    )
    elementos.append(pie_pagina)

    # GENERAR PDF
    doc.build(elementos)
    return ruta_archivo


# 4. FUNCIÓN PARA EXPORTAR (UNIFICADA)
def generar_reporte(formato: str, filtros: dict = None):
    """
    Función principal para generar reportes.
    formato: 'excel' o 'pdf'
    """
    try:
        if formato.lower() == 'excel':
            ruta = exportar_a_excel(filtros)
            return True, ruta, f"Reporte Excel generado: {ruta}"
        elif formato.lower() == 'pdf':
            ruta = exportar_a_pdf(filtros)
            return True, ruta, f"Reporte PDF generado: {ruta}"
        else:
            return False, None, f"Formato no soportado: {formato}"
    except Exception as e:
        return False, None, f"Error al generar reporte: {str(e)}"


# 5. FUNCIÓN PARA OBTENER RUTA DE EXPORTACIÓN
def obtener_ruta_exportacion():
    """
    Obtiene la ruta adecuada para guardar archivos exportados.
    En Android: usa la carpeta de descargas.
    """
    if os.name == 'posix':  # Linux/Android
        # En Android, Flet maneja permisos automáticamente
        return "/storage/emulated/0/Download/"
    else:  # Windows/macOS
        return os.path.expanduser("~/Desktop/")