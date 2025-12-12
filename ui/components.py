import flet as ft
from datetime import datetime


class GraficoSimple(ft.Container):
    """Gráfico simple de barras para mostrar ingresos vs gastos"""
    
    def __init__(self, ingresos: float = 0, gastos: float = 0):
        super().__init__()
        
        self.ingresos = ingresos
        self.gastos = gastos
        
        # Calcular porcentajes para las barras
        total = ingresos + gastos
        if total > 0:
            porcentaje_ingresos = (ingresos / total) * 100
            porcentaje_gastos = (gastos / total) * 100
        else:
            porcentaje_ingresos = 50
            porcentaje_gastos = 50
        
        # Crear barras
        barra_ingresos = ft.Container(
            width=porcentaje_ingresos * 2,  # Escalar para visualización
            height=20,
            bgcolor=ft.Colors.GREEN,
            border_radius=10
        )
        
        barra_gastos = ft.Container(
            width=porcentaje_gastos * 2,  # Escalar para visualización
            height=20,
            bgcolor=ft.Colors.RED,
            border_radius=10
        )
        
        # Construir contenido
        self.content = ft.Column(
            controls=[
                ft.Text("Resumen Mensual", size=16, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.TRENDING_UP, color=ft.Colors.GREEN, size=16),
                        ft.Text(f"Ingresos: ${ingresos:,.2f}", size=12),
                    ],
                    spacing=5
                ),
                barra_ingresos,
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.TRENDING_DOWN, color=ft.Colors.RED, size=16),
                        ft.Text(f"Gastos: ${gastos:,.2f}", size=12),
                    ],
                    spacing=5
                ),
                barra_gastos,
            ],
            spacing=8
        )
        
        # Estilos
        self.padding = 15
        self.border_radius = 10
        self.bgcolor = None
        self.border = ft.border.all(1, ft.Colors.OUTLINE)
    
    def actualizar_datos(self, ingresos: float, gastos: float):
        """Actualiza los datos del gráfico"""
        self.ingresos = ingresos
        self.gastos = gastos
        
        # Calcular nuevos porcentajes
        total = ingresos + gastos
        if total > 0:
            porcentaje_ingresos = (ingresos / total) * 100
            porcentaje_gastos = (gastos / total) * 100
        else:
            porcentaje_ingresos = 50
            porcentaje_gastos = 50
        
        # Actualizar el contenido sin recursión
        self.content = ft.Column(
            controls=[
                ft.Text("Resumen Mensual", size=16, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.TRENDING_UP, color=ft.Colors.GREEN, size=16),
                        ft.Text(f"Ingresos: ${ingresos:,.2f}", size=12),
                    ],
                    spacing=5
                ),
                ft.Container(
                    width=porcentaje_ingresos * 2,
                    height=20,
                    bgcolor=ft.Colors.GREEN,
                    border_radius=10
                ),
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.TRENDING_DOWN, color=ft.Colors.RED, size=16),
                        ft.Text(f"Gastos: ${gastos:,.2f}", size=12),
                    ],
                    spacing=5
                ),
                ft.Container(
                    width=porcentaje_gastos * 2,
                    height=20,
                    bgcolor=ft.Colors.RED,
                    border_radius=10
                ),
            ],
            spacing=8
        )


class TarjetaResumen(ft.Container):
    """Tarjeta para mostrar resúmenes financieros - VERSIÓN COMPACTA"""

    def __init__(self, titulo: str, valor: float, color: str, icono: str, subtitulo: str = ""):
        super().__init__()

        # Guardar valores para referencia
        self.titulo_original = titulo
        self.color_original = color

        # Crear texto del subtítulo más pequeño
        self.texto_subtitulo = ft.Text(
            value=subtitulo,
            size=10,
            color=ft.Colors.GREY_600
        ) if subtitulo else ft.Container(height=0)

        # Crear texto del valor más compacto
        self.texto_valor = ft.Text(
            value=f"${abs(valor):,.2f}",
            size=24,  # Reducido de 32 a 24
            weight=ft.FontWeight.BOLD,
            color=color if valor >= 0 else ft.Colors.RED
        )

        # Construir contenido más compacto
        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(name=icono, color=color, size=20),  # Reducido de 28 a 20
                        ft.Column(
                            controls=[
                                ft.Text(value=titulo, size=14, weight=ft.FontWeight.BOLD),  # Reducido de 16 a 14
                                self.texto_subtitulo
                            ],
                            spacing=1,  # Reducido de 2 a 1
                            expand=True
                        )
                    ],
                    alignment=ft.MainAxisAlignment.START
                ),
                self.texto_valor,
            ],
            spacing=8  # Reducido de 10 a 8
        )

        # Estilos del contenedor más compactos
        self.padding = 15  # Reducido de 20 a 15
        self.border_radius = 10  # Reducido de 12 a 10
        self.bgcolor = None  # Se adapta automáticamente al tema
        self.border = ft.border.all(1, ft.Colors.OUTLINE)

    def actualizar_valor(self, nuevo_valor: float, nuevo_subtitulo: str = ""):
        """Actualiza el valor mostrado en la tarjeta"""
        # Actualizar valor
        self.texto_valor.value = f"${abs(nuevo_valor):,.2f}"
        self.texto_valor.color = self.color_original if nuevo_valor >= 0 else ft.Colors.RED

        # Actualizar subtítulo si se proporciona
        if nuevo_subtitulo and isinstance(self.texto_subtitulo, ft.Text):
            self.texto_subtitulo.value = nuevo_subtitulo


class BotonAccion(ft.ElevatedButton):
    """Botón con estilo consistente"""

    def __init__(self, texto: str, icono: str, on_click, color: str = None):
        super().__init__(
            text=texto,
            icon=icono,
            on_click=on_click,
            bgcolor=color or ft.Colors.BLUE,
            color=ft.Colors.WHITE,
            height=45
        )


class ItemTransaccion(ft.Container):
    """Item individual de transacción"""

    def __init__(self, transaccion: dict, on_eliminar=None):
        super().__init__()

        # Determinar color e icono según tipo
        es_ingreso = transaccion["tipo"] == "INGRESO"
        color_tipo = ft.Colors.GREEN if es_ingreso else ft.Colors.RED
        icono_tipo = ft.Icons.ARROW_UPWARD if es_ingreso else ft.Icons.ARROW_DOWNWARD

        # Crear botón de eliminar si se proporciona callback
        acciones = []
        if on_eliminar:
            acciones.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color=ft.Colors.RED_400,
                    tooltip="Eliminar",
                    on_click=lambda e: on_eliminar(transaccion['id'])
                )
            )

        # Construir contenido
        self.content = ft.Row(
            controls=[
                # Icono
                ft.Container(
                    content=ft.Icon(name=icono_tipo, color=color_tipo, size=20),
                    padding=8,
                    border_radius=20,
                    bgcolor=ft.Colors.with_opacity(0.1, color_tipo)
                ),
                # Información
                ft.Column(
                    controls=[
                        ft.Text(
                            value=transaccion.get("descripcion", "Sin descripción"),
                            weight=ft.FontWeight.BOLD,
                            size=14
                        ),
                        ft.Text(
                            value=transaccion.get("categoria_nombre", "Sin categoría"),
                            size=12,
                            color=ft.Colors.GREY_600
                        ),
                    ],
                    spacing=2,
                    expand=True
                ),
                # Monto y fecha
                ft.Column(
                    controls=[
                        ft.Text(
                            value=f"${transaccion['monto']:,.2f}",
                            color=color_tipo,
                            weight=ft.FontWeight.BOLD,
                            size=15
                        ),
                        ft.Text(
                            value=transaccion["fecha"],
                            size=11,
                            color=ft.Colors.GREY_600
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.END,
                    spacing=2
                ),
                # Acciones
                *acciones
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=10
        )

        # Estilos del contenedor - COMPATIBLE
        self.padding = 12
        self.border_radius = 10
        self.bgcolor = None  # ✅ Se adapta automáticamente
        self.border = ft.border.all(1, ft.Colors.OUTLINE)


class CampoTexto(ft.Column):
    """Campo de texto con etiqueta y validación"""

    def __init__(self, label: str, hint: str = "", required: bool = True, multiline: bool = False):
        super().__init__(spacing=5)

        self.required = required
        self.label_text = label + (" *" if required else "")

        # Etiqueta
        self.label = ft.Text(
            value=self.label_text,
            size=14,
            weight=ft.FontWeight.BOLD
        )

        # Campo de texto
        self.campo = ft.TextField(
            hint_text=hint,
            border_radius=8,
            multiline=multiline,
            min_lines=3 if multiline else 1,
            max_lines=5 if multiline else 1
        )

        # Mensaje de error
        self.error = ft.Text(
            value="",
            size=12,
            color=ft.Colors.RED,
            visible=False
        )

        self.controls = [self.label, self.campo, self.error]

    def get_value(self):
        """Obtiene el valor del campo"""
        return self.campo.value or ""

    def set_value(self, valor):
        """Establece el valor del campo"""
        self.campo.value = valor

    def mostrar_error(self, mensaje: str):
        """Muestra un mensaje de error"""
        self.error.value = mensaje
        self.error.visible = True
        self.campo.border_color = ft.Colors.RED

    def limpiar_error(self):
        """Limpia el mensaje de error"""
        self.error.visible = False
        self.campo.border_color = None

    def validar(self) -> bool:
        """Valida el campo"""
        valor = self.get_value().strip()

        if self.required and not valor:
            self.mostrar_error("Este campo es requerido")
            return False

        self.limpiar_error()
        return True


class CampoNumero(ft.Column):
    """Campo numérico con validación"""

    def __init__(self, label: str, prefijo: str = "$"):
        super().__init__(spacing=5)

        # Etiqueta
        self.label = ft.Text(
            value=label + " *",
            size=14,
            weight=ft.FontWeight.BOLD
        )

        # Campo numérico
        self.campo = ft.TextField(
            hint_text="0.00",
            prefix_text=prefijo + " ",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=8
        )

        # Mensaje de error
        self.error = ft.Text(
            value="",
            size=12,
            color=ft.Colors.RED,
            visible=False
        )

        self.controls = [self.label, self.campo, self.error]

    def get_value(self) -> float:
        """Obtiene el valor como float"""
        try:
            valor = self.campo.value or "0"
            return float(valor)
        except:
            return 0.0

    def set_value(self, valor: float):
        """Establece el valor"""
        self.campo.value = str(valor)

    def mostrar_error(self, mensaje: str):
        """Muestra un mensaje de error"""
        self.error.value = mensaje
        self.error.visible = True
        self.campo.border_color = ft.Colors.RED

    def limpiar_error(self):
        """Limpia el mensaje de error"""
        self.error.visible = False
        self.campo.border_color = None

    def validar(self) -> bool:
        """Valida el campo"""
        try:
            valor = self.get_value()
            if valor <= 0:
                self.mostrar_error("El monto debe ser mayor a 0")
                return False
            self.limpiar_error()
            return True
        except:
            self.mostrar_error("Ingrese un número válido")
            return False


class SelectorFecha(ft.Column):
    """Selector de fecha"""

    def __init__(self, label: str):
        super().__init__(spacing=5)

        # Etiqueta
        self.label = ft.Text(
            value=label + " *",
            size=14,
            weight=ft.FontWeight.BOLD
        )

        # Campo de fecha (solo lectura, se abre con botón)
        self.fecha_actual = datetime.now().strftime("%Y-%m-%d")
        self.campo = ft.TextField(
            value=self.fecha_actual,
            read_only=True,
            border_radius=8,
            hint_text="Seleccionar fecha"
        )

        self.controls = [self.label, self.campo]

    def get_value(self) -> str:
        """Obtiene la fecha en formato YYYY-MM-DD"""
        return self.campo.value or self.fecha_actual

    def set_value(self, fecha: str):
        """Establece la fecha"""
        self.campo.value = fecha


class SelectorCategoria(ft.Column):
    """Selector de categoría con dropdown"""

    def __init__(self, label: str, categorias: list):
        super().__init__(spacing=5)

        # Etiqueta
        self.label = ft.Text(
            value=label,
            size=14,
            weight=ft.FontWeight.BOLD
        )

        # Dropdown
        opciones = [ft.dropdown.Option(key="", text="Sin categoría")]
        for cat in categorias:
            opciones.append(
                ft.dropdown.Option(
                    key=str(cat["id"]),
                    text=cat["nombre"]
                )
            )

        self.dropdown = ft.Dropdown(
            hint_text="Seleccionar categoría (opcional)",
            options=opciones,
            border_radius=8
        )

        self.controls = [self.label, self.dropdown]

    def get_value(self):
        """Obtiene el ID de la categoría seleccionada"""
        valor = self.dropdown.value
        if valor and valor != "":
            return int(valor)
        return None

    def set_value(self, categoria_id: int):
        """Establece la categoría seleccionada"""
        if categoria_id:
            self.dropdown.value = str(categoria_id)


class CardAlerta(ft.Container):
    """Tarjeta de alerta - VERSIÓN COMPACTA"""

    def __init__(self, alerta: dict):
        super().__init__()

        # Determinar color e icono según tipo
        colores = {
            'INFO': ft.Colors.BLUE,
            'ADVERTENCIA': ft.Colors.ORANGE,
            'CRITICO': ft.Colors.RED
        }

        iconos = {
            'INFO': ft.Icons.INFO_OUTLINE,
            'ADVERTENCIA': ft.Icons.WARNING_AMBER,
            'CRITICO': ft.Icons.ERROR_OUTLINE
        }

        color = colores.get(alerta.get('tipo', 'INFO'), ft.Colors.BLUE)
        icono = iconos.get(alerta.get('tipo', 'INFO'), ft.Icons.INFO_OUTLINE)

        # Construir contenido más compacto
        self.content = ft.Row(
            controls=[
                ft.Icon(name=icono, color=color, size=18),  # Reducido de 24 a 18
                ft.Column(
                    controls=[
                        ft.Text(value=alerta.get('mensaje', ''), size=12),  # Reducido de 14 a 12
                        ft.Text(
                            value=f"{alerta.get('fecha', '').split(' ')[0]} - {alerta.get('tipo', 'INFO')}",
                            size=10,  # Reducido de 11 a 10
                            color=ft.Colors.GREY_600
                        ),
                    ],
                    spacing=1,  # Reducido de 2 a 1
                    expand=True
                ),
            ],
            spacing=8  # Reducido de 10 a 8
        )

        # Estilos más compactos
        self.padding = 10  # Reducido de 15 a 10
        self.border_radius = 8  # Reducido de 10 a 8
        self.bgcolor = ft.Colors.with_opacity(0.1, color)
        self.border = ft.border.all(1, color)


class TablaTransacciones(ft.Container):
    """Tabla simple para mostrar transacciones usando Column en lugar de DataTable"""
    
    def __init__(self, transacciones: list = None, on_eliminar=None):
        super().__init__()
        
        self.on_eliminar = on_eliminar
        self.transacciones = transacciones or []
        
        # Lista de transacciones
        self.lista_transacciones = ft.Column(spacing=5)
        
        # Construir contenido inicial
        self._actualizar_contenido()
        
        # Contenedor principal
        self.content = ft.Column(
            controls=[
                ft.Text("Últimas Transacciones", size=16, weight=ft.FontWeight.BOLD),
                ft.Container(
                    content=self.lista_transacciones,
                    height=300,
                    padding=10,
                    border_radius=8,
                    bgcolor=None,
                    border=ft.border.all(1, ft.Colors.OUTLINE)
                )
            ],
            spacing=10
        )
        
        # Estilos del contenedor
        self.padding = 15
        self.border_radius = 10
        self.bgcolor = None
        self.border = ft.border.all(1, ft.Colors.OUTLINE)
    
    def _actualizar_contenido(self):
        """Actualiza el contenido de la lista"""
        self.lista_transacciones.controls.clear()
        
        if not self.transacciones:
            self.lista_transacciones.controls.append(
                ft.Text("No hay transacciones para mostrar", 
                       size=14, color=ft.Colors.GREY_500, italic=True)
            )
            return
        
        # Mostrar hasta 5 transacciones
        for trans in self.transacciones[:5]:
            self.lista_transacciones.controls.append(
                ItemTransaccion(trans, on_eliminar=self.on_eliminar)
            )
    
    def actualizar_transacciones(self, nuevas_transacciones: list):
        """Actualiza las transacciones mostradas"""
        self.transacciones = nuevas_transacciones
        self._actualizar_contenido()

class GraficoMejorado(ft.Container):
    """Gráfico nativo de Flet con mejor diseño y más espacio"""
    
    def __init__(self, ingresos: float = 0, gastos: float = 0):
        super().__init__()
        
        self.ingresos = ingresos
        self.gastos = gastos
        
        # Crear el gráfico
        self._crear_grafico()
        
        # Estilos del contenedor - MUCHO MÁS ESPACIO
        self.padding = 25
        self.border_radius = 12
        self.bgcolor = None
        self.border = ft.border.all(1, ft.Colors.OUTLINE)
        self.expand = True  # Se expande para usar todo el espacio disponible
    
    def _crear_grafico(self):
        """Crea el gráfico de pastel con mejor diseño"""
        try:
            # Calcular totales
            total = self.ingresos + self.gastos
            
            if total > 0:
                # Crear secciones del gráfico - MÁS GRANDES
                secciones = [
                    ft.PieChartSection(
                        value=self.ingresos,
                        title=f"${self.ingresos:,.0f}",
                        title_style=ft.TextStyle(
                            size=14,
                            color=ft.Colors.WHITE,
                            weight=ft.FontWeight.BOLD
                        ),
                        color=ft.Colors.GREEN,
                        radius=80,  # Más grande
                    ),
                    ft.PieChartSection(
                        value=self.gastos,
                        title=f"${self.gastos:,.0f}",
                        title_style=ft.TextStyle(
                            size=14,
                            color=ft.Colors.WHITE,
                            weight=ft.FontWeight.BOLD
                        ),
                        color=ft.Colors.RED,
                        radius=80,  # Más grande
                    ),
                ]
                
                # Crear el gráfico - MÁS GRANDE
                grafico = ft.PieChart(
                    sections=secciones,
                    sections_space=3,
                    center_space_radius=40,
                    expand=True
                )
                
                # Leyenda mejorada con más espacio
                leyenda = ft.Column(
                    controls=[
                        ft.Text("Resumen del Mes", size=18, weight=ft.FontWeight.BOLD),
                        ft.Divider(height=10),
                        ft.Row([
                            ft.Container(width=16, height=16, bgcolor=ft.Colors.GREEN, border_radius=3),
                            ft.Text(f"Ingresos: ${self.ingresos:,.2f}", size=16, expand=True)
                        ], spacing=10),
                        ft.Row([
                            ft.Container(width=16, height=16, bgcolor=ft.Colors.RED, border_radius=3),
                            ft.Text(f"Gastos: ${self.gastos:,.2f}", size=16, expand=True)
                        ], spacing=10),
                        ft.Divider(height=10),
                        ft.Text(
                            f"Balance: ${self.ingresos - self.gastos:,.2f}", 
                            size=18, 
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREEN if (self.ingresos - self.gastos) >= 0 else ft.Colors.RED
                        )
                    ],
                    spacing=8
                )
                
                # Layout horizontal con más espacio
                self.content = ft.Column(
                    controls=[
                        ft.Text("📊 Análisis Financiero", size=20, weight=ft.FontWeight.BOLD),
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=grafico, 
                                    width=200, 
                                    height=200,
                                    alignment=ft.alignment.center
                                ),
                                ft.Container(
                                    content=leyenda,
                                    expand=True,
                                    padding=ft.padding.only(left=20)
                                )
                            ],
                            spacing=20,
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER
                        )
                    ],
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            else:
                # Sin datos - diseño mejorado
                self.content = ft.Column(
                    controls=[
                        ft.Text("📊 Análisis Financiero", size=20, weight=ft.FontWeight.BOLD),
                        ft.Container(
                            content=ft.Column([
                                ft.Icon(ft.Icons.PIE_CHART_OUTLINE, size=64, color=ft.Colors.GREY_400),
                                ft.Text("Sin transacciones este mes", size=16, color=ft.Colors.GREY_500),
                                ft.Text("Agrega tu primera transacción para ver el análisis", size=12, color=ft.Colors.GREY_400)
                            ], 
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10),
                            padding=40,
                            alignment=ft.alignment.center
                        )
                    ],
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
                
        except Exception as e:
            print(f"Error creando gráfico: {e}")
            # Fallback mejorado
            self.content = ft.Column(
                controls=[
                    ft.Text("📊 Análisis Financiero", size=20, weight=ft.FontWeight.BOLD),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"💰 Ingresos: ${self.ingresos:,.2f}", size=16, color=ft.Colors.GREEN),
                            ft.Text(f"💸 Gastos: ${self.gastos:,.2f}", size=16, color=ft.Colors.RED),
                            ft.Divider(),
                            ft.Text(
                                f"📈 Balance: ${self.ingresos - self.gastos:,.2f}", 
                                size=18,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.GREEN if (self.ingresos - self.gastos) >= 0 else ft.Colors.RED
                            )
                        ], spacing=12),
                        padding=20,
                        alignment=ft.alignment.center
                    )
                ],
                spacing=15,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            )
    
    def actualizar_datos(self, ingresos: float, gastos: float):
        """Actualiza los datos del gráfico"""
        self.ingresos = ingresos
        self.gastos = gastos
        self._crear_grafico()