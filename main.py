from tkinter import *
from tkinter import ttk
from conexion_db import inicializar_sistema_usuarios, registrar_log
from auth import GestorAutenticacion
from inventario_view import PanelInventario
from panel_admin import PanelAdmin


class SistemaInventarioApp:
    """Clase coordinadora principal de la aplicación modular de inventario."""

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Inventario - Login")
        self.root.geometry("400x380")
        self.centrar_ventana(self.root, 400, 380)

        # Variables de sesión activa del usuario
        self.usuario_actual = None
        self.nombre_actual = None
        self.apellido_actual = None

        # Componentes del sistema
        self.notebook = None
        self.panel_inventario = None
        self.panel_admin = None

        # Inicializar gestor de autenticación
        self.gestor_auth = GestorAutenticacion(self)

        # Inicialización de tablas del sistema y despliegue del Login
        inicializar_sistema_usuarios()
        self.gestor_auth.crear_pantalla_login()

    def centrar_ventana(self, ventana, ancho, alto):
        """Calcula las coordenadas exactas para centrar cualquier ventana de Tkinter en pantalla."""
        pantalla_ancho = ventana.winfo_screenwidth()
        pantalla_alto = ventana.winfo_screenheight()
        x = int((pantalla_ancho / 2) - (ancho / 2))
        y = int((pantalla_alto / 2) - (alto / 2))
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    def registrar_log(self, accion):
        """Envía el registro de auditoría con los datos del usuario en sesión activa."""
        registrar_log(
            accion=accion,
            usuario=self.usuario_actual,
            nombre=self.nombre_actual,
            apellido=self.apellido_actual,
        )

    def abrir_panel_principal(self):
        """Construye el panel principal con pestañas (Notebook) al completar el login exitoso."""
        nombre_completo = f"{self.nombre_actual} {self.apellido_actual}".strip()
        self.root.title(f"Sistema de Gestión - Base de Datos (Usuario: {nombre_completo})")
        self.root.geometry("1100x800")
        self.centrar_ventana(self.root, 1100, 800)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True)

        # Pestaña 1: Gestión de Inventario
        self.panel_inventario = PanelInventario(self, self.notebook)
        self.panel_inventario.construir_pestana()

        # Pestañas exclusivas para el administrador 'faroca'
        if self.usuario_actual and self.usuario_actual.lower() == "faroca":
            self.panel_admin = PanelAdmin(self, self.notebook)
            self.panel_admin.construir_pestanas()


# Punto de entrada principal de la aplicación
if __name__ == "__main__":
    root = Tk()
    app = SistemaInventarioApp(root)
    root.mainloop()
