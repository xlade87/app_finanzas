import flet as ft
from datetime import datetime


class TarjetaResumen(ft.Container):
    """Tarjeta para mostrar resúmenes financieros"""

    def __init__(self, titulo: str, valor: float, color: str, icono: str, subtitulo: str = ""):
        super().__init__()

        # Guardar valores para referencia
        self.titulo_original = titulo
        self.color_original = color

        # Crear texto del subtítulo (puede ser None)
        self.texto_subtitulo = ft.Text(
            value=subtitulo,
            size=12,
            color=ft.Colors.GREY_600
        ) if subtitulo else ft.Container(height=0)

        # Crear texto del valor
        self.texto_valor = ft.Text(
            value=f"${abs(valor):,.2f}",
            size=32,
            weight=ft.FontWeight.BOLD,
            color=color if valor >= 0 else ft.Colors.RED
        )

        # Construir contenido
        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(name=icono, color=color, size=28),
                        ft.Column(
                            controls=[
                                ft.Text(value=titulo, size=16, weight=ft.FontWeight.BOLD),
                                self.texto_subtitulo
                            ],
                            spacing=2
                        )
                    ],
                    alignment=ft.MainAxisAlignment.START
                ),
                self.texto_valor,
            ],
            spacing=10
        )

        # Estilos del contenedor - COLORES COMPATIBLES
        self.padding = 20
        self.width = 280
        self.border_radius = 12
        # ✅ Usa colores que existen en todas las versiones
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
    """Tarjeta de alerta"""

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

        # Construir contenido
        self.content = ft.Row(
            controls=[
                ft.Icon(name=icono, color=color, size=24),
                ft.Column(
                    controls=[
                        ft.Text(value=alerta.get('mensaje', ''), size=14),
                        ft.Text(
                            value=f"{alerta.get('fecha', '').split(' ')[0]} - {alerta.get('tipo', 'INFO')}",
                            size=11,
                            color=ft.Colors.GREY_600
                        ),
                    ],
                    spacing=2,
                    expand=True
                ),
            ],
            spacing=10
        )

        # Estilos
        self.padding = 15
        self.border_radius = 10
        self.bgcolor = ft.Colors.with_opacity(0.1, color)
        self.border = ft.border.all(1, color)