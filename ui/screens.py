import flet as ft
from datetime import datetime
from ui.components import (
    TarjetaResumen, BotonAccion, ItemTransaccion,
    CampoTexto, CampoNumero, SelectorFecha, SelectorCategoria, CardAlerta,
    GraficoMejorado
)


class DashboardScreen(ft.Column):
    """Pantalla principal del Dashboard"""

    def __init__(self, on_navigate, on_refresh):
        super().__init__(spacing=20, scroll=ft.ScrollMode.AUTO)

        self.on_navigate = on_navigate
        self.on_refresh = on_refresh

        # Crear tarjetas (inicialmente con valores en 0)
        self.tarjeta_ingresos = TarjetaResumen(
            "Ingresos", 0, ft.Colors.GREEN, ft.Icons.TRENDING_UP, "Este mes"
        )
        self.tarjeta_gastos = TarjetaResumen(
            "Gastos", 0, ft.Colors.RED, ft.Icons.TRENDING_DOWN, "Este mes"
        )
        self.tarjeta_balance = TarjetaResumen(
            "Balance", 0, ft.Colors.BLUE, ft.Icons.ACCOUNT_BALANCE_WALLET, "Disponible"
        )

        # Contenedores para listas dinámicas
        self.lista_transacciones = ft.Column(spacing=8)
        self.lista_alertas = ft.Column(spacing=8)
        
        # Gráfico mejorado (con manejo de errores)
        try:
            self.grafico_mejorado = GraficoMejorado()
        except Exception as e:
            print(f"Error creando gráfico mejorado: {e}")
            self.grafico_mejorado = None

        # Construir interfaz
        self.construir_interfaz()

    def construir_interfaz(self):
        """Construye la interfaz del dashboard"""

        # ENCABEZADO
        encabezado = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Dashboard Financiero", size=28, weight=ft.FontWeight.BOLD),
                        ft.Text(datetime.now().strftime("%B %Y"), size=14, color=ft.Colors.GREY_600),
                    ],
                    spacing=2,
                    expand=True
                ),
                ft.Row(
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.REFRESH,
                            tooltip="Actualizar",
                            on_click=lambda e: self.on_refresh()
                        ),
                        BotonAccion(
                            "Nueva Transacción",
                            ft.Icons.ADD,
                            lambda e: self.on_navigate("form_transaccion")
                        ),
                    ],
                    spacing=10
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        # TARJETAS DE RESUMEN - FALLBACK A ROW NORMAL
        tarjetas = ft.Row(
            controls=[
                self.tarjeta_ingresos,
                self.tarjeta_gastos,
                self.tarjeta_balance,
            ],
            spacing=15,
            wrap=True
        )

        # TRANSACCIONES RECIENTES - COMPACTAS
        seccion_transacciones = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("Últimas Transacciones", size=18, weight=ft.FontWeight.BOLD, expand=True),
                            ft.TextButton(
                                "Ver todas",
                                on_click=lambda e: self.on_navigate("transacciones")
                            ),
                        ]
                    ),
                    self.lista_transacciones,
                ],
                spacing=12
            ),
            padding=15,
            border_radius=10,
            bgcolor=None,
            border=ft.border.all(1, ft.Colors.OUTLINE)
        )

        # ALERTAS - COMPACTAS
        seccion_alertas = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Alertas Recientes", size=18, weight=ft.FontWeight.BOLD),
                    ft.Container(
                        content=self.lista_alertas,
                        height=180,  # Altura máxima fija más pequeña
                        padding=10,
                        border_radius=8,
                        bgcolor=None,
                        border=ft.border.all(1, ft.Colors.OUTLINE)
                    ),
                ],
                spacing=12
            ),
            padding=15,
            border_radius=10,
            bgcolor=None,
            border=ft.border.all(1, ft.Colors.OUTLINE)
        )

        # SECCIÓN CON GRÁFICO MEJORADO (si está disponible)
        if self.grafico_mejorado:
            seccion_grafico = ft.Container(
                content=self.grafico_mejorado,
                margin=ft.margin.only(bottom=20)
            )
            
            # Layout con gráfico mejorado
            self.controls = [
                encabezado,
                ft.Divider(height=1),
                tarjetas,
                seccion_grafico,  # Gráfico en su propia fila con más espacio
                ft.Row(
                    controls=[
                        seccion_transacciones,
                        seccion_alertas,
                    ],
                    spacing=15,
                    vertical_alignment=ft.CrossAxisAlignment.START
                ),
            ]
        else:
            # Layout sin gráfico (fallback)
            self.controls = [
                encabezado,
                ft.Divider(height=1),
                tarjetas,
                ft.Row(
                    controls=[
                        seccion_transacciones,
                        seccion_alertas,
                    ],
                    spacing=15,
                    vertical_alignment=ft.CrossAxisAlignment.START
                ),
            ]

    def actualizar_datos(self, datos: dict):
        """Actualiza los datos mostrados en el dashboard"""

        # Actualizar tarjetas
        self.tarjeta_ingresos.actualizar_valor(datos.get('ingresos_mes', 0), "Este mes")
        self.tarjeta_gastos.actualizar_valor(datos.get('gastos_mes', 0), "Este mes")
        self.tarjeta_balance.actualizar_valor(datos.get('balance_mes', 0), "Disponible")

        # Actualizar gráfico mejorado (si está disponible)
        if self.grafico_mejorado:
            try:
                self.grafico_mejorado.actualizar_datos(
                    datos.get('ingresos_mes', 0),
                    datos.get('gastos_mes', 0)
                )
            except Exception as e:
                print(f"Error actualizando gráfico: {e}")

        # Actualizar transacciones recientes
        self.lista_transacciones.controls.clear()
        transacciones = datos.get('transacciones_recientes', [])

        if transacciones:
            for trans in transacciones[:5]:
                self.lista_transacciones.controls.append(ItemTransaccion(trans))
        else:
            self.lista_transacciones.controls.append(
                ft.Text("No hay transacciones recientes", size=14, color=ft.Colors.GREY_500, italic=True)
            )

        # Actualizar alertas (máximo 3, más compactas)
        self.lista_alertas.controls.clear()
        alertas = datos.get('alertas_pendientes', [])

        if alertas:
            for alerta in alertas[:3]:  # Máximo 3 alertas
                self.lista_alertas.controls.append(CardAlerta(alerta))
        else:
            self.lista_alertas.controls.append(
                ft.Text("No hay alertas pendientes", size=12, color=ft.Colors.GREY_500, italic=True)
            )


class TransaccionesScreen(ft.Column):
    """Pantalla de gestión de transacciones"""

    def __init__(self, on_navigate, on_eliminar, on_exportar):
        super().__init__(spacing=20, scroll=ft.ScrollMode.AUTO)

        self.on_navigate = on_navigate
        self.on_eliminar = on_eliminar
        self.on_exportar = on_exportar

        # Filtros
        self.filtro_tipo = ft.Dropdown(
            width=150,
            hint_text="Tipo",
            options=[
                ft.dropdown.Option(key="TODAS", text="Todas"),
                ft.dropdown.Option(key="INGRESO", text="Ingresos"),
                ft.dropdown.Option(key="GASTO", text="Gastos"),
            ],
        )

        self.filtro_busqueda = ft.TextField(
            hint_text="Buscar...",
            prefix_icon=ft.Icons.SEARCH,
            expand=True,
        )

        # Lista de transacciones
        self.lista_transacciones = ft.Column(spacing=8)
        self.contador = ft.Text("", size=14, color=ft.Colors.GREY_600)

        # Construir interfaz
        self.construir_interfaz()

    def construir_interfaz(self):
        """Construye la interfaz de transacciones"""

        # ENCABEZADO
        encabezado = ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    tooltip="Volver",
                    on_click=lambda e: self.on_navigate("dashboard")
                ),
                ft.Text("Transacciones", size=24, weight=ft.FontWeight.BOLD, expand=True),
                ft.IconButton(
                    icon=ft.Icons.DOWNLOAD,
                    tooltip="Exportar",
                    on_click=lambda e: self.mostrar_menu_exportar()
                ),
                BotonAccion("Nuevo", ft.Icons.ADD, lambda e: self.on_navigate("form_transaccion")),
            ],
        )

        # FILTROS
        filtros = ft.Row(
            controls=[
                self.filtro_tipo,
                self.filtro_busqueda,
                ft.IconButton(
                    icon=ft.Icons.CLEAR,
                    tooltip="Limpiar",
                    on_click=lambda e: self.limpiar_filtros()
                )
            ],
            spacing=10
        )

        # ENSAMBLAR
        self.controls = [
            encabezado,
            ft.Divider(height=1),
            filtros,
            self.contador,
            self.lista_transacciones,
        ]

    def actualizar_transacciones(self, transacciones: list):
        """Actualiza la lista de transacciones"""
        self.lista_transacciones.controls.clear()

        if transacciones:
            for trans in transacciones:
                self.lista_transacciones.controls.append(
                    ItemTransaccion(trans, on_eliminar=self.on_eliminar)
                )
            self.contador.value = f"{len(transacciones)} transacciones encontradas"
        else:
            self.lista_transacciones.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.RECEIPT_LONG, size=64, color=ft.Colors.GREY_400),
                            ft.Text("No hay transacciones", size=18, color=ft.Colors.GREY_500),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    ),
                    alignment=ft.alignment.center,
                    padding=40
                )
            )
            self.contador.value = "0 transacciones encontradas"

    def limpiar_filtros(self):
        """Limpia los filtros"""
        self.filtro_tipo.value = None
        self.filtro_busqueda.value = ""

    def mostrar_menu_exportar(self):
        """Muestra menú de exportación"""
        if self.on_exportar:
            self.on_exportar()


class FormularioTransaccion(ft.Column):
    """Formulario para crear transacciones"""

    def __init__(self, on_guardar, on_cancelar, categorias: list):
        super().__init__(spacing=20, scroll=ft.ScrollMode.AUTO)

        self.on_guardar = on_guardar
        self.on_cancelar = on_cancelar
        self.categorias = categorias

        # Crear campos
        self.tipo_dropdown = ft.Dropdown(
            hint_text="Seleccionar tipo",
            options=[
                ft.dropdown.Option(key="INGRESO", text="Ingreso"),
                ft.dropdown.Option(key="GASTO", text="Gasto"),
            ],
            border_radius=8
        )

        self.campo_monto = CampoNumero("Monto")
        self.campo_fecha = SelectorFecha("Fecha")
        self.campo_descripcion = CampoTexto("Descripción", "Describe la transacción", multiline=True)
        self.selector_categoria = SelectorCategoria("Categoría", categorias)

        # Mensajes
        self.mensaje_error = ft.Text("", size=14, color=ft.Colors.RED, visible=False)
        self.mensaje_exito = ft.Text("", size=14, color=ft.Colors.GREEN, visible=False)

        # Construir interfaz
        self.construir_interfaz()

    def construir_interfaz(self):
        """Construye el formulario"""

        # TÍTULO
        titulo = ft.Text("Nueva Transacción", size=28, weight=ft.FontWeight.BOLD)

        # CAMPO TIPO
        tipo_container = ft.Column(
            controls=[
                ft.Text("Tipo de transacción *", size=14, weight=ft.FontWeight.BOLD),
                self.tipo_dropdown,
            ],
            spacing=5
        )

        # BOTONES
        botones = ft.Row(
            controls=[
                ft.ElevatedButton(
                    "Guardar",
                    icon=ft.Icons.SAVE,
                    on_click=lambda e: self.guardar(),
                    bgcolor=ft.Colors.GREEN,
                    color=ft.Colors.WHITE,
                    expand=True
                ),
                ft.ElevatedButton(
                    "Cancelar",
                    icon=ft.Icons.CANCEL,
                    on_click=lambda e: self.on_cancelar(),
                    expand=True
                ),
            ],
            spacing=10
        )

        # ENSAMBLAR
        self.controls = [
            titulo,
            ft.Divider(height=1),
            tipo_container,
            self.campo_monto,
            self.campo_fecha,
            self.campo_descripcion,
            self.selector_categoria,
            self.mensaje_error,
            self.mensaje_exito,
            botones
        ]

    def validar_formulario(self) -> bool:
        """Valida todos los campos"""
        es_valido = True

        # Validar tipo
        if not self.tipo_dropdown.value:
            self.mensaje_error.value = "Debe seleccionar un tipo"
            self.mensaje_error.visible = True
            es_valido = False

        # Validar monto
        if not self.campo_monto.validar():
            es_valido = False

        # Validar descripción
        if not self.campo_descripcion.validar():
            es_valido = False

        return es_valido

    def guardar(self):
        """Procesa el guardado"""
        self.mensaje_error.visible = False
        self.mensaje_exito.visible = False

        if not self.validar_formulario():
            return

        # Recopilar datos
        datos = {
            'tipo': self.tipo_dropdown.value,
            'monto': self.campo_monto.get_value(),
            'fecha': self.campo_fecha.get_value(),
            'descripcion': self.campo_descripcion.get_value(),
            'categoria_id': self.selector_categoria.get_value()
        }

        # Llamar callback
        try:
            resultado = self.on_guardar(datos)
            if resultado:
                self.mensaje_exito.value = "✅ Transacción guardada exitosamente"
                self.mensaje_exito.visible = True
        except Exception as e:
            self.mensaje_error.value = f"❌ Error: {str(e)}"
            self.mensaje_error.visible = True

    def limpiar_formulario(self):
        """Limpia todos los campos"""
        self.tipo_dropdown.value = None
        self.campo_monto.set_value(0)
        self.campo_fecha.set_value(datetime.now().strftime("%Y-%m-%d"))
        self.campo_descripcion.set_value("")
        self.selector_categoria.dropdown.value = None
        self.mensaje_error.visible = False
        self.mensaje_exito.visible = False