# App Financiera 

Sistema integral de gestión de finanzas personales desarrollado con Python y Flet 0.28.3.

## Características

- 📊 **Dashboard interactivo** con gráficos nativos (PieChart)
- 💰 **Gestión completa** de ingresos y gastos por categorías
- 📈 **Análisis visual** de datos financieros en tiempo real
- 🔔 **Sistema de alertas** automáticas e inteligentes
- 📄 **Exportación** de reportes a Excel (.xlsx) y PDF (.pdf)
- 🌙 **Tema claro y oscuro** adaptable
- 🗑️ **Gestión de datos** con opciones de limpieza
- ✅ **Validaciones robustas** de entrada de datos
- 🔄 **Migración automática** de base de datos

## Tecnologías

- **Python 3.13**
- **Flet 0.28.3** - Framework UI multiplataforma
- **SQLite** - Base de datos local
- **ReportLab** - Generación de reportes PDF
- **OpenPyXL** - Exportación a Excel

## Instalación

### Prerrequisitos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)

### Pasos de instalación

1. **Clonar el repositorio**
```bash
git clone <https://github.com/xlade87/app_finanzas.git>
cd app-financiera
Crear entorno virtual
python -m venv .venv
Activar entorno virtual
Windows:

.venv\Scripts\activate
macOS/Linux:

source .venv/bin/activate
Instalar dependencias
pip install -r requirements.txt
Ejecutar la aplicación
python main.py
📁 Estructura del Proyecto
app-financiera/
├── main.py              # Controlador principal de la aplicación
├── database.py          # Gestión de base de datos SQLite
├── models.py            # Modelos de datos
├── validators.py        # Validaciones de entrada
├── reports.py           # Generación de reportes PDF/Excel
├── requirements.txt     # Dependencias del proyecto
├── finanzas.db         # Base de datos SQLite (se crea automáticamente)
└── ui/
    ├── __init__.py
    ├── components.py    # Componentes UI reutilizables
    └── screens.py       # Pantallas de la aplicación
Uso de la Aplicación
Primera ejecución
Al iniciar por primera vez, la aplicación creará automáticamente:

Base de datos SQLite (finanzas.db)
Categorías predeterminadas
Estructura de tablas necesaria
Si no hay transacciones, verás una alerta de bienvenida

Funcionalidades principales
Dashboard
Tarjetas de resumen: Ingresos, gastos y balance del mes actual
Gráfico circular: Visualización de la proporción ingresos vs gastos
Transacciones recientes: Últimas 5 transacciones registradas
Alertas: Notificaciones del sistema (máximo 3 recientes)
Gestión de Transacciones
Agregar: Botón "Nueva Transacción" en el dashboard
Visualizar: Pantalla "Transacciones" con lista completa
Eliminar: Botón de eliminar en cada transacción (con confirmación)
Filtrar: Por tipo (ingresos/gastos) y búsqueda de texto
📈 Categorías Predeterminadas
Ingresos:

Salario 💼
Freelance 💻
Inversiones 📈
Gastos:

Alimentación 🍕
Transporte 🚗
Vivienda 🏠
Entretenimiento 🎬
Servicios 💡
Salud 🏥
Educación 📚
Exportación de Reportes
Clic en el botón de descarga (📥) en la barra superior
Seleccionar formato: Excel (.xlsx) o PDF (.pdf)
El archivo se genera automáticamente en el escritorio
Sistema de Alertas
Automáticas: Se crean al agregar/eliminar transacciones
Tipos: INFO (azul), ADVERTENCIA (naranja), CRÍTICO (rojo)
Limpieza: Se eliminan automáticamente después de 7 días
Límite: Máximo 5 alertas recientes visibles
Opciones avanzadas
🗑️ borrar transacciones
Clic en el menú "⋮" (más opciones) en la barra superior
Seleccionar "🗑️ borrar transacciones"
Confirmar la eliminación (⚠️ IRREVERSIBLE)
🌙 Cambiar Tema
Clic en el botón de luna/sol en la barra superior
Alterna entre tema claro y oscuro
ℹ️ Información de la App
Menú "⋮" → "ℹ️ Acerca de"
Muestra versión, características y estadísticas
Validaciones
La aplicación incluye validaciones robustas:

Montos: Solo números positivos, máximo 1 billón
Fechas: No futuras, máximo 10 años de antigüedad
Descripciones: Mínimo 3 caracteres, máximo 200
Tipos: Solo "INGRESO" o "GASTO"
📊 Base de Datos
Tablas principales
categorias: Clasificación de transacciones
transacciones: Registros de ingresos y gastos
alertas: Notificaciones del sistema
Migración automática
La aplicación detecta y migra automáticamente estructuras antiguas
Preserva todos los datos existentes
Crea respaldos de seguridad durante migraciones
