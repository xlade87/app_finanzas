import flet as ft
from datetime import datetime
import sys

# IMPORTACIONES
from database import (
    init_database, agregar_transaccion, obtener_transacciones,
    obtener_categorias, obtener_ingresos_mes_actual, obtener_gastos_mes_actual,
    crear_alerta, obtener_alertas_no_leidas, verificar_conexion,
    eliminar_transaccion
)

from validators import validar_transaccion
from reports import generar_reporte
from ui.screens import DashboardScreen, TransaccionesScreen, FormularioTransaccion


class AppController:
    def __init__(self, page: ft.Page):
        self.page = page
        self.setup_page()
        self.inicializar_aplicacion()

    def setup_page(self):
        """Configura la página principal"""
        self.page.title = "App Financiera - Gestión de Finanzas"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.padding = 20
        self.page.scroll = ft.ScrollMode.AUTO
        self.page.window_width = 400
        self.page.window_height = 800
        self.page.window_min_width = 800
        self.page.window_min_height = 600

        self.page.theme = ft.Theme(
            color_scheme=ft.ColorScheme(
                primary=ft.Colors.BLUE,
                secondary=ft.Colors.GREEN,
                error=ft.Colors.RED,
                surface=ft.Colors.WHITE,
            ),
            font_family="Segoe UI"
        )

        # Variables de estado
        self.transacciones_cache = []
        self.categorias_cache = []
        self.filtros_actuales = {}
        self.tema_oscuro = False

        # Barra de aplicación
        self.app_bar = ft.AppBar(
            title=ft.Text("App Financiera", weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=ft.Colors.BLUE,
            color=ft.Colors.WHITE,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.DARK_MODE,
                    tooltip="Cambiar tema",
                    on_click=self.cambiar_tema
                ),
                ft.IconButton(
                    icon=ft.Icons.DOWNLOAD,
                    tooltip="Exportar reportes",
                    on_click=self.exportar_reportes
                ),
                ft.PopupMenuButton(
                    icon=ft.Icons.MENU,
                    items=[
                        ft.PopupMenuItem(
                            text="Dashboard",
                            on_click=lambda e: self.navigate_to("dashboard")
                        ),
                        ft.PopupMenuItem(
                            text="Transacciones",
                            on_click=lambda e: self.navigate_to("transacciones")
                        ),
                        ft.PopupMenuItem(),  # Separador
                        ft.PopupMenuItem(text="Salir", on_click=self.salir_aplicacion),
                    ]
                )
            ]
        )

        self.page.appbar = self.app_bar

    def inicializar_aplicacion(self):
        """Inicializa la aplicación"""
        try:
            # Inicializar base de datos
            init_database()

            # Verificar conexión
            if not verificar_conexion():
                raise Exception("No se pudo conectar a la base de datos")

            # Cargar datos iniciales
            self.cargar_datos_iniciales()

            # Crear pantallas
            self.crear_pantallas()

            # Navegar al dashboard
            self.navigate_to("dashboard")

            # Verificar alertas
            self.verificar_alertas_iniciales()

        except Exception as e:
            self.mostrar_error_inicial(str(e))

    def cargar_datos_iniciales(self):
        """Carga los datos iniciales desde la base de datos"""
        self.transacciones_cache = obtener_transacciones(limite=50)
        self.categorias_cache = obtener_categorias()

        # Crear alerta de bienvenida si no hay transacciones
        if len(self.transacciones_cache) == 0:
            crear_alerta(
                "¡Bienvenido a tu App Financiera! Comienza agregando tu primera transacción.",
                "INFO"
            )

    def crear_pantallas(self):
        """Crea todas las pantallas de la aplicación"""

        # Dashboard (SIN datos_iniciales)
        self.dashboard_screen = DashboardScreen(
            on_navigate=self.navigate_to,
            on_refresh=self.actualizar_dashboard
        )

        # Transacciones
        self.transacciones_screen = TransaccionesScreen(
            on_navigate=self.navigate_to,
            on_eliminar=self.eliminar_transaccion,
            on_exportar=self.exportar_reportes
        )

        # Formulario
        self.formulario_screen = FormularioTransaccion(
            on_guardar=self.guardar_transaccion,
            on_cancelar=lambda: self.navigate_to("dashboard"),
            categorias=self.categorias_cache
        )

    def navigate_to(self, screen_name: str, datos_extra: dict = None):
        """Navega entre pantallas"""
        try:
            self.page.clean()

            if screen_name == "dashboard":
                # PRIMERO agregar a la página
                self.page.add(self.dashboard_screen)
                # LUEGO actualizar datos
                self.actualizar_dashboard()

            elif screen_name == "transacciones":
                # Actualizar lista de transacciones
                self.transacciones_screen.actualizar_transacciones(self.transacciones_cache)
                self.page.add(self.transacciones_screen)

            elif screen_name == "form_transaccion":
                # Limpiar formulario si existe el método
                if hasattr(self.formulario_screen, 'limpiar_formulario'):
                    self.formulario_screen.limpiar_formulario()
                self.page.add(self.formulario_screen)

            else:
                self.mostrar_mensaje(f"Pantalla '{screen_name}' en desarrollo", "info")
                self.navigate_to("dashboard")

            self.page.update()

        except Exception as e:
            self.mostrar_mensaje(f"Error al navegar: {str(e)}", "error")
            print(f"Error detallado: {e}")

    def obtener_datos_dashboard(self) -> dict:
        """Obtiene los datos para el dashboard"""
        hoy = datetime.now()

        try:
            ingresos = obtener_ingresos_mes_actual()
            gastos = obtener_gastos_mes_actual()
        except Exception as e:
            print(f"Error al obtener datos: {e}")
            ingresos = 0.0
            gastos = 0.0

        return {
            'ingresos_mes': ingresos,
            'gastos_mes': gastos,
            'balance_mes': ingresos - gastos,
            'transacciones_recientes': self.transacciones_cache[:5],
            'alertas_pendientes': obtener_alertas_no_leidas(limite=3),
            'mes_actual': hoy.strftime("%B %Y")
        }

    def actualizar_dashboard(self):
        """Actualiza los datos del dashboard"""
        if hasattr(self.dashboard_screen, 'actualizar_datos'):
            nuevos_datos = self.obtener_datos_dashboard()
            self.dashboard_screen.actualizar_datos(nuevos_datos)
            self.page.update()

    def guardar_transaccion(self, datos_transaccion: dict):
        """Guarda una nueva transacción"""
        try:
            # Validar datos
            validacion = validar_transaccion(
                datos_transaccion['tipo'],
                str(datos_transaccion['monto']),
                datos_transaccion['fecha'],
                datos_transaccion['descripcion']
            )

            if not validacion['valido']:
                errores = "\n".join(validacion['errores'].values())
                self.mostrar_mensaje(f"Errores:\n{errores}", "error")
                return False

            # Guardar en base de datos
            transaccion_id = agregar_transaccion(
                tipo=validacion['datos_validados']['tipo'],
                monto=validacion['datos_validados']['monto'],
                fecha=validacion['datos_validados']['fecha'],
                descripcion=validacion['datos_validados']['descripcion'],
                categoria_id=datos_transaccion.get('categoria_id')
            )

            # Crear objeto de transacción para el cache
            nueva_transaccion = {
                'id': transaccion_id,
                'tipo': validacion['datos_validados']['tipo'],
                'monto': validacion['datos_validados']['monto'],
                'fecha': validacion['datos_validados']['fecha'],
                'descripcion': validacion['datos_validados']['descripcion'],
                'categoria_id': datos_transaccion.get('categoria_id'),
                'categoria_nombre': self.obtener_nombre_categoria(datos_transaccion.get('categoria_id'))
            }

            # Actualizar cache
            self.transacciones_cache.insert(0, nueva_transaccion)

            # Mostrar mensaje y regresar al dashboard
            self.mostrar_mensaje("✅ Transacción guardada exitosamente", "success")
            self.navigate_to("dashboard")
            return True

        except Exception as e:
            self.mostrar_mensaje(f"Error al guardar: {str(e)}", "error")
            return False

    def eliminar_transaccion(self, transaccion_id: int):
        """Elimina una transacción"""
        try:
            def confirmar_eliminar(e):
                if eliminar_transaccion(transaccion_id):
                    # Actualizar cache
                    self.transacciones_cache = [
                        t for t in self.transacciones_cache
                        if t['id'] != transaccion_id
                    ]
                    self.mostrar_mensaje("✅ Transacción eliminada", "success")
                    self.page.close(dialog)
                    self.navigate_to("transacciones")
                else:
                    self.mostrar_mensaje("❌ No se pudo eliminar la transacción", "error")
                    self.page.close(dialog)

            # Crear diálogo de confirmación
            dialog = ft.AlertDialog(
                title=ft.Text("Confirmar eliminación"),
                content=ft.Text(
                    "¿Estás seguro de eliminar esta transacción?\nEsta acción no se puede deshacer."
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dialog)),
                    ft.ElevatedButton(
                        "Eliminar",
                        on_click=confirmar_eliminar,
                        bgcolor=ft.Colors.RED,
                        color=ft.Colors.WHITE
                    )
                ]
            )

            self.page.open(dialog)

        except Exception as e:
            self.mostrar_mensaje(f"Error: {str(e)}", "error")

    def exportar_transacciones(self, formato: str = "excel"):
        """Exporta las transacciones a Excel o PDF"""
        try:
            self.mostrar_mensaje("Generando reporte...", "info")

            exito, ruta_archivo, mensaje = generar_reporte(
                formato=formato,
                filtros=self.filtros_actuales
            )

            if exito:
                self.mostrar_mensaje(f"Reporte generado: {ruta_archivo}", "success")
            else:
                self.mostrar_mensaje(f" {mensaje}", "error")

        except Exception as e:
            self.mostrar_mensaje(f"Error al exportar: {str(e)}", "error")

    def exportar_reportes(self, e=None):
        """Muestra el menú de exportación"""

        def exportar_excel(e):
            self.exportar_transacciones("excel")
            self.page.close(dialog)

        def exportar_pdf(e):
            self.exportar_transacciones("pdf")
            self.page.close(dialog)

        dialog = ft.AlertDialog(
            title=ft.Text("Exportar Reportes"),
            content=ft.Text("Selecciona el formato de exportación:"),
            actions=[
                ft.ElevatedButton(
                    "📊 Excel (.xlsx)",
                    on_click=exportar_excel,
                    bgcolor=ft.Colors.BLUE_GREY_800,
                    icon=ft.Icons.FILE_DOWNLOAD
                ),
                ft.ElevatedButton(
                    "📄 PDF (.pdf)",
                    on_click=exportar_pdf,
                    bgcolor=ft.Colors.BLUE_GREY_800,
                    icon=ft.Icons.PICTURE_AS_PDF
                ),
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dialog))
            ]
        )

        self.page.open(dialog)

    def cambiar_tema(self, e=None):
        """Cambia entre tema claro y oscuro"""
        self.tema_oscuro = not self.tema_oscuro

        if self.tema_oscuro:
            self.page.theme_mode = ft.ThemeMode.DARK
            self.mostrar_mensaje("🌙 Tema oscuro activado", "info")
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
            self.mostrar_mensaje("☀️ Tema claro activado", "info")

        self.page.update()

    def mostrar_mensaje(self, mensaje: str, tipo: str = "info"):
        """Muestra un mensaje temporal en la pantalla"""
        colores = {
            "info": ft.Colors.BLUE,
            "success": ft.Colors.GREEN,
            "warning": ft.Colors.ORANGE,
            "error": ft.Colors.RED
        }

        iconos = {
            "info": ft.Icons.INFO,
            "success": ft.Icons.CHECK_CIRCLE,
            "warning": ft.Icons.WARNING,
            "error": ft.Icons.ERROR
        }

        snackbar = ft.SnackBar(
            content=ft.Row([
                ft.Icon(iconos.get(tipo, ft.Icons.INFO), color=ft.Colors.WHITE),
                ft.Text(mensaje, expand=True, color=ft.Colors.WHITE)
            ]),
            bgcolor=colores.get(tipo, ft.Colors.BLUE),
            duration=3000
        )

        self.page.snackbar = snackbar
        snackbar.open = True
        self.page.update()

    def mostrar_error_inicial(self, mensaje_error: str):
        """Muestra una pantalla de error crítico"""
        self.page.clean()
        self.page.add(
            ft.Column([
                ft.Icon(ft.Icons.ERROR, size=64, color=ft.Colors.RED),
                ft.Text("Error Crítico", size=32, weight=ft.FontWeight.BOLD),
                ft.Text("No se pudo iniciar la aplicación", size=20),
                ft.Divider(),
                ft.Container(
                    content=ft.Text(
                        mensaje_error,
                        selectable=True,
                        font_family="Consolas"
                    ),
                    padding=20,
                    border_radius=10,
                    bgcolor=ft.Colors.GREY_100
                ),
                ft.ElevatedButton(
                    "Reintentar",
                    on_click=lambda e: self.inicializar_aplicacion(),
                    icon=ft.Icons.REFRESH
                ),
                ft.TextButton(
                    "Salir",
                    on_click=lambda e: self.page.window_close(),
                    icon=ft.Icons.EXIT_TO_APP
                )
            ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20
            )
        )
        self.page.update()

    def verificar_alertas_iniciales(self):
        """Verifica y muestra alertas pendientes"""
        alertas = obtener_alertas_no_leidas()
        if alertas:
            for alerta in alertas[:3]:  # Máximo 3 alertas
                self.mostrar_mensaje(alerta['mensaje'], "warning")

    def obtener_nombre_categoria(self, categoria_id: int) -> str:
        """Obtiene el nombre de una categoría por su ID"""
        if categoria_id:
            for cat in self.categorias_cache:
                if cat['id'] == categoria_id:
                    return cat['nombre']
        return "Sin categoría"

    def salir_aplicacion(self, e=None):
        """Muestra diálogo de confirmación para salir"""

        def confirmar_salir(e):
            self.page.window_close()

        dialog = ft.AlertDialog(
            title=ft.Text("Confirmar salida"),
            content=ft.Text("¿Estás seguro de salir de la aplicación?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dialog)),
                ft.ElevatedButton(
                    "Salir",
                    on_click=confirmar_salir,
                    bgcolor=ft.Colors.RED,
                    color=ft.Colors.WHITE
                )
            ]
        )

        self.page.open(dialog)


def main(page: ft.Page):
    """Función principal que inicia la aplicación"""
    AppController(page)


if __name__ == "__main__":
    try:
        ft.app(target=main)
    except Exception as e:
        import traceback

        traceback.print_exc()
        sys.exit(1)