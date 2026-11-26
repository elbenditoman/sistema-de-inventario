from datetime import datetime
import csv
import io
import os
import re
from tkinter import *
from tkinter import filedialog, messagebox, ttk
import mysql.connector


class SistemaInventario:
    """Clase principal que controla la interfaz gráfica (Tkinter) y la conexión con la base de datos MySQL."""

    # Clave para operaciones administrativas. Puede sobreescribirse con la variable de entorno ADMIN_KEY.
    CLAVE_ADMIN = os.environ.get("ADMIN_KEY", "1234")

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Inventario - Login")
        self.root.geometry("400x380")

        # Centrar la ventana de inicio de sesión en la pantalla
        self.centrar_ventana(self.root, 400, 380)
        
        # Variables de control de sesión de usuario
        self.usuario_actual = None
        self.nombre_actual = None
        self.apellido_actual = None

        # Estructuras de datos para la interfaz de inventario
        self.entries_inventario = {}
        self.mapa_columnas_db = {}
        # Metadatos de las columnas activas (tipo SQL, nulabilidad y valor por defecto)
        self.meta_columnas = {}
        
        # Marcos y Entradas para campos especiales según el estado del equipo
        self.frame_nota_especial = None
        self.entry_nota_especial = None
        self.frame_cliente_especial = None
        self.entry_cliente_especial = None
        self.frame_disponible_especial = None
        self.entry_disponible_especial = None

        self.frame_lote_especial = None
        self.entry_lote_especial = None
        self.label_contador = None

        self.frame_estado_ref = None
        self.label_estado_ref = None

        # Variables para manejo de filtros activos
        self.filtro_columna_activo = None
        self.filtro_valor_activo = None
        
        self.filtro_marca_activa = None
        self.filtro_modelo_activo = None
        self.filtro_lote_activo = None
        self.filtro_estado_activo = None
        self.filtro_tipo_activo = None
        self.filtro_fecha_activo = None
        self.col_tipo_db = None

        self.label_filtro_activo = None
        
        # Referencias a elementos de la ventana de filtros
        self.ventana_filtro_ref = None
        self.combo_marca_filtro = None
        self.combo_modelo_filtro = None
        self.combo_lote_filtro = None
        self.combo_estado_filtro = None
        self.combo_tipo_filtro = None

        # --- Variables específicas para el filtro de Stock Bajo ---
        self.frame_stock_bajo = None
        self.entry_stock_limite = None
        self.filtro_stock_bajo_activo = False
        self.cantidad_stock_limite = 0

        # Inicialización de tablas en la base de datos y apertura del Login
        self.inicializar_sistema_usuarios()
        self.crear_pantalla_login()

    def centrar_ventana(self, ventana, ancho, alto):
        """Calcula las coordenadas para centrar cualquier ventana de Tkinter en la pantalla."""
        pantalla_ancho = ventana.winfo_screenwidth()
        pantalla_alto = ventana.winfo_screenheight()
        x = int((pantalla_ancho / 2) - (ancho / 2))
        y = int((pantalla_alto / 2) - (alto / 2))
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    # --- FUNCIONALIDAD: VENTANA DE PROTOCOLOS DE USO ---
    def mostrar_protocolos(self):
        """Abre una ventana modal con los protocolos de uso correcto de la aplicación."""
        ventana = Toplevel(self.root)
        ventana.title("Protocolos de Uso del Sistema de Inventario")
        ventana.geometry("760x620")
        self.centrar_ventana(ventana, 760, 620)
        ventana.transient(self.root)
        ventana.grab_set()

        frame = Frame(ventana, padx=15, pady=15)
        frame.pack(fill=BOTH, expand=True)

        Label(
            frame,
            text="📘 Protocolos de Uso del Sistema de Inventario",
            font=("Arial", 13, "bold"),
            fg="#333333",
        ).pack(pady=(0, 10))

        marco_texto = Frame(frame)
        marco_texto.pack(fill=BOTH, expand=True)

        scrollbar = ttk.Scrollbar(marco_texto, orient=VERTICAL)
        scrollbar.pack(side=RIGHT, fill=Y)

        texto = Text(
            marco_texto,
            wrap="word",
            font=("Arial", 10),
            padx=10,
            pady=10,
            yscrollcommand=scrollbar.set,
            bg="#ffffff",
            relief="groove",
            borderwidth=1,
        )
        texto.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=texto.yview)

        protocolos = (
            "PROTOCOLOS DE USO\n\n"
            "1. ACCESO Y SEGURIDAD\n"
            "• Ingrese con su usuario y contraseña personales; no comparta sus credenciales.\n"
            "• La clave de administrador es confidencial y solo debe usarla el responsable autorizado.\n"
            "• Cierre la sesión al terminar, especialmente en equipos compartidos.\n"
            "• No deje la aplicación abierta y desatendida con su sesión activa.\n\n"
            "2. ANTES DE OPERAR\n"
            "• Verifique que la tabla seleccionada sea la correcta (marcas, modelos, productos o proveedores).\n"
            "• Pulse \"Refrescar\" para trabajar con los datos más recientes.\n"
            "• Confirme la información antes de guardar, modificar o eliminar.\n"
            "• Si usa filtros o búsquedas, recuerde que solo ve parte de los registros.\n\n"
            "3. REGISTRO DE DATOS\n"
            "• Complete todos los campos obligatorios; el sistema bloquea los campos vacíos.\n"
            "• Use valores numéricos válidos en stock, cantidades y campos numéricos.\n"
            "• No invente datos: registre información real y verificada.\n"
            "• El sistema impide guardar registros idénticos (duplicados).\n"
            "• Para duplicar, cambie al menos un dato distintivo antes de guardar.\n\n"
            "4. ASIGNACIÓN DE MODELOS Y NOTAS\n"
            "• Cuando el estado de un modelo sea \"Asignado\", complete siempre los datos de la persona asignada en el campo \"Datos del Asignado\".\n"
            "• Si el modelo se asigna a la empresa FAROCA, escriba primero el nombre de la empresa y luego el nombre de la persona (ejemplo: \"FAROCA - Juan Pérez\").\n"
            "• Si el modelo no es de FAROCA, registre el nombre de la persona o del área responsable de la asignación.\n"
            "• Se recomienda usar las notas de los modelos (Motivo de Daño, Nota de Disponible y Datos del Asignado) para dejar constancia de cualquier detalle importante.\n"
            "• Mantenga las notas claras, breves y actualizadas; facilitan la trazabilidad y el control del inventario.\n\n"
            "5. MODIFICACIÓN\n"
            "• Seleccione la fila correcta antes de modificar.\n"
            "• Modifique únicamente los datos necesarios.\n"
            "• Verifique el resultado en la tabla después de guardar.\n\n"
            "6. ELIMINACIÓN\n"
            "• Elimine solo cuando esté seguro y tenga autorización.\n"
            "• El motivo de eliminación es obligatorio y queda registrado en la auditoría.\n"
            "• En modelos, la eliminación es lógica: el modelo se archiva como \"Dañado\" y pasa a Modelos Eliminados.\n"
            "• En las demás tablas, la eliminación es definitiva.\n"
            "• No elimine registros relacionados con otros datos sin revisarlos primero.\n\n"
            "7. CONTROL DE STOCK (PRODUCTOS)\n"
            "• Registre entradas y salidas reales y justificadas.\n"
            "• No permita que el stock quede en negativo.\n"
            "• Revise el filtro de Stock Bajo para detectar faltantes.\n"
            "• Cada ajuste queda registrado en el historial.\n\n"
            "8. IMPORTACIÓN CSV\n"
            "• Importe solo archivos revisados y autorizados.\n"
            "• La primera fila debe contener los nombres de las columnas.\n"
            "• Exporte una copia de seguridad antes de una importación masiva.\n"
            "• Revise el informe de filas rechazadas y corrija el archivo si es necesario.\n\n"
            "9. EXPORTACIÓN CSV\n"
            "• Recuerde que se exportan las filas visibles según búsqueda, filtros y orden actual.\n"
            "• Guarde los archivos en una ubicación segura y con un nombre claro.\n"
            "• Los datos exportados pueden contener información sensible; no los comparta sin autorización.\n\n"
            "10. ADMINISTRACIÓN (USUARIO AUTORIZADO)\n"
            "• Revise periódicamente el Historial de Cambios.\n"
            "• Cree usuarios solo para personal autorizado y con contraseñas seguras.\n"
            "• Restaure modelos eliminados solo tras verificar que corresponde.\n"
            "• No modifique usuarios ni datos sin respaldo previo cuando sea una operación masiva.\n\n"
            "11. INCIDENTES Y RESPALDOS\n"
            "• Antes de tareas masivas, realice una exportación o respaldo de la información.\n"
            "• Si ocurre un error, no cierre la aplicación a la fuerza; anote el mensaje y avise al responsable técnico.\n"
            "• No intente modificar la base de datos manualmente sin autorización.\n"
            "• Reporte cualquier comportamiento extraño o pérdida de datos de inmediato.\n\n"
            "Al usar la aplicación, usted confirma que conoce y respeta estos protocolos."
        )
        texto.insert("1.0", protocolos)
        texto.config(state="disabled")

        Button(
            frame,
            text="Cerrar",
            bg="#6c757d",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            command=ventana.destroy,
        ).pack(pady=(10, 0))

        ventana.bind("<Escape>", lambda e: ventana.destroy())

    def conectar_db(self):
        """Establece y retorna la conexión con la base de datos MySQL."""
        return mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", "1234"),
            database=os.environ.get("DB_NAME", "base_datos"),
            charset="utf8mb4",
        )

    def registrar_log(self, accion):
        """Registra las acciones de los usuarios en un archivo de texto local ('sistema.log') y en la base de datos."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        nombre_log = self.nombre_actual if self.nombre_actual else "Sistema"
        apellido_log = self.apellido_actual if self.apellido_actual else "Invitado"
        usuario_log = self.usuario_actual if self.usuario_actual else "invitado"

        log_entry = f"[{timestamp}] - Usuario: [{usuario_log} {nombre_log} {apellido_log}] - Acción: {accion}\n"
        try:
            with open("sistema.log", "a", encoding="utf-8") as f:
                f.write(log_entry)
        except Exception as e:
            print(f"Error al escribir en el log: {e}")

        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            sql = "INSERT INTO historial_cambios (fecha_hora, nombre, apellido, usuario, accion) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(
                sql, (timestamp, nombre_log, apellido_log, usuario_log, accion)
            )
            conexion.commit()
            conexion.close()
        except Exception as e:
            print(f"Error al guardar historial en BD: {e}")

    def inicializar_sistema_usuarios(self):
        """Crea automáticamente las tablas necesarias y el usuario administrador por defecto si no existen."""
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(45),
                    apellido VARCHAR(45),
                    usuario VARCHAR(45) UNIQUE,
                    contrasena VARCHAR(45)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS historial_cambios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    fecha_hora VARCHAR(30),
                    nombre VARCHAR(45),
                    apellido VARCHAR(45),
                    usuario VARCHAR(45),
                    accion TEXT
                )
            """)

            cursor.execute("SHOW COLUMNS FROM historial_cambios LIKE 'nombre'")
            if not cursor.fetchone():
                cursor.execute(
                    "ALTER TABLE historial_cambios ADD COLUMN nombre VARCHAR(45) AFTER fecha_hora"
                )
                cursor.execute(
                    "ALTER TABLE historial_cambios ADD COLUMN apellido VARCHAR(45) AFTER nombre"
                )
                conexion.commit()

            try:
                cursor.execute("SHOW TABLES LIKE 'proveedores'")
                if cursor.fetchone():
                    cursor.execute("SHOW COLUMNS FROM proveedores LIKE 'marca'")
                    if not cursor.fetchone():
                        cursor.execute("ALTER TABLE proveedores ADD COLUMN marca VARCHAR(100)")
                        conexion.commit()

                    cursor.execute("SHOW COLUMNS FROM proveedores LIKE 'rif'")
                    if not cursor.fetchone():
                        cursor.execute("ALTER TABLE proveedores ADD COLUMN rif VARCHAR(45)")
                        conexion.commit()
            except Exception as e_prov:
                print(f"Aviso en verificación de columnas proveedores: {e_prov}")

            try:
                cursor.execute("SHOW TABLES LIKE 'modelos'")
                if cursor.fetchone():
                    cursor.execute("SHOW COLUMNS FROM modelos")
                    cols_mod = {str(row[0]).lower() for row in cursor.fetchall()}

                    # Renombrar 'estado' solo si aún no existe 'estado_de_almacen'
                    if "estado" in cols_mod and "estado_de_almacen" not in cols_mod:
                        cursor.execute(
                            "ALTER TABLE modelos CHANGE COLUMN estado estado_de_almacen VARCHAR(45)"
                        )
                        conexion.commit()
                        cols_mod.discard("estado")
                        cols_mod.add("estado_de_almacen")

                    columnas_nuevas = {
                        "estado_de_almacen": "VARCHAR(45)",
                        "nota_dano": "TEXT",
                        "nota_disponible": "TEXT",
                        "nota_asignado": "TEXT",
                        "lote": "VARCHAR(100)",
                        "eliminado": "TINYINT(1) DEFAULT 0",
                        "motivo_eliminacion": "TEXT",
                    }
                    for col_nueva, tipo in columnas_nuevas.items():
                        if col_nueva not in cols_mod:
                            cursor.execute(
                                f"ALTER TABLE modelos ADD COLUMN `{col_nueva}` {tipo}"
                            )
                            conexion.commit()
            except Exception as e_mod:
                print(f"Aviso en verificación de columnas modelos: {e_mod}")

            cursor.execute("SELECT COUNT(*) FROM usuarios WHERE usuario = 'faroca'")
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES ('Administrador', 'Sistema', 'faroca', '1234')"
                )
                conexion.commit()
        except Exception as e:
            print(f"Error al inicializar las tablas del sistema: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def crear_pantalla_login(self):
        """Construye la interfaz gráfica de inicio de sesión."""
        self.root.title("Sistema de Inventario - Login")
        self.root.geometry("400x380")
        self.centrar_ventana(self.root, 400, 380)

        self.frame_login = Frame(self.root, bg="#ffffff", padx=20, pady=20)
        self.frame_login.pack(fill=BOTH, expand=True)

        Label(
            self.frame_login,
            text="INICIO DE SESIÓN",
            font=("Arial", 14, "bold"),
            bg="#ffffff",
            fg="#333333",
        ).pack(pady=10)

        Label(self.frame_login, text="Usuario:", bg="#ffffff", anchor="w").pack(fill=X)
        self.entry_usuario = Entry(self.frame_login, font=("Arial", 12))
        self.entry_usuario.pack(fill=X, pady=5)

        Label(self.frame_login, text="Contraseña:", bg="#ffffff", anchor="w").pack(fill=X)
        self.entry_pass = Entry(self.frame_login, font=("Arial", 12), show="*")
        self.entry_pass.pack(fill=X, pady=5)

        # Permitir iniciar sesión presionando Enter
        # Permitir iniciar sesión con Enter desde cualquier punto de la ventana
        self.root.bind("<Return>", self._on_enter_login)
        self.entry_usuario.focus_set()

        Button(
            self.frame_login,
            text="Ingresar",
            bg="#007bff",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.verificar_login,
        ).pack(fill=X, pady=10)
        Button(
            self.frame_login,
            text="Registrar Nuevo Usuario",
            bg="#5dc45d",
            fg="white",
            font=("Arial", 10),
            command=self.abrir_ventana_registro,
        ).pack(fill=X, pady=5)
        Button(
            self.frame_login,
            text="¿Olvidó su contraseña?",
            bg="#fffb09",
            fg="black",
            font=("Arial", 9),
            command=self.abrir_ventana_recuperar,
        ).pack(fill=X, pady=5)

    def abrir_ventana_recuperar(self):
        """Abre la ventana flotante para restablecer la contraseña de un usuario validando con la clave de admin."""
        self.ventana_rec = Toplevel(self.root)
        self.ventana_rec.title("Recuperar Credenciales")
        self.ventana_rec.geometry("350x380")
        self.centrar_ventana(self.ventana_rec, 350, 380)
        self.ventana_rec.grab_set()

        frame = Frame(self.ventana_rec, padx=20, pady=20, bg="#ffffff")
        frame.pack(fill=BOTH, expand=True)

        Label(
            frame,
            text="RECUPERAR CREDENCIALES",
            font=("Arial", 12, "bold"),
            bg="#ffffff",
        ).pack(pady=5)
        Label(frame, text="Usuario a Recuperar:", bg="#ffffff", anchor="w").pack(fill=X)
        self.rec_usuario_busq = Entry(frame, font=("Arial", 10))
        self.rec_usuario_busq.pack(fill=X, pady=2)

        Label(frame, text="Nueva Contraseña:", bg="#ffffff", anchor="w").pack(fill=X)
        self.rec_nuevo_pas = Entry(frame, font=("Arial", 10), show="*")
        self.rec_nuevo_pas.pack(fill=X, pady=2)

        Label(frame, text="Clave Administrador:", bg="#ffffff", anchor="w").pack(fill=X)
        self.rec_admin_pass = Entry(frame, font=("Arial", 10), show="*")
        self.rec_admin_pass.pack(fill=X, pady=2)

        Button(
            frame,
            text="Actualizar Contraseña",
            bg="#17a2b8",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.procesar_recuperacion,
        ).pack(fill=X, pady=10)

        # Enter confirma la recuperación desde cualquier campo de la ventana
        self.ventana_rec.bind("<Return>", self._on_enter_recuperar)
        self.rec_usuario_busq.focus_set()

    def _on_enter_recuperar(self, evento=None):
        """Procesa la recuperación de contraseña al presionar Enter."""
        self.procesar_recuperacion()
        return "break"

    def procesar_recuperacion(self):
        """Valida la clave de administrador y actualiza la contraseña en la base de datos."""
        usuario_busq = self.rec_usuario_busq.get().strip()
        nuevo_pas = self.rec_nuevo_pas.get().strip()
        clave_admin = self.rec_admin_pass.get().strip()

        if clave_admin != self.CLAVE_ADMIN:
            messagebox.showerror("Error", "Clave de administrador incorrecta.")
            return

        if not usuario_busq or not nuevo_pas:
            messagebox.showwarning("Advertencia", "Por favor, complete todos los campos.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id, usuario, contrasena FROM usuarios WHERE LOWER(usuario) = LOWER(%s)",
                (usuario_busq,),
            )
            resultado = cursor.fetchone()

            if resultado:
                id_usuario, usu_anterior, pass_anterior = resultado
                sql = "UPDATE usuarios SET contrasena = %s WHERE id = %s"
                cursor.execute(sql, (nuevo_pas, id_usuario))
                conexion.commit()

                self.entry_usuario.delete(0, END)
                self.entry_usuario.insert(0, usu_anterior)
                self.entry_pass.delete(0, END)
                self.entry_pass.insert(0, nuevo_pas)

                self.registrar_log(f"Actualizó contraseña para el usuario '{usu_anterior}'.")
                messagebox.showinfo("Éxito", "Contraseña actualizada correctamente.")
                self.ventana_rec.destroy()
            else:
                messagebox.showerror("Error", "No se encontró el usuario.")
        except Exception as err:
            messagebox.showerror("Error", f"No se pudo actualizar:\n{err}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def _on_enter_login(self, evento=None):
        """Inicia sesión al presionar Enter desde cualquier campo del login."""
        self.verificar_login()
        return "break"

    def verificar_login(self):
        """Comprueba las credenciales ingresadas en la base de datos para permitir el acceso."""
        usuario_ingresado = self.entry_usuario.get().strip()
        contrasena = self.entry_pass.get().strip()

        if not usuario_ingresado or not contrasena:
            messagebox.showwarning("Advertencia", "Por favor, complete todos los campos.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT nombre, apellido, usuario FROM usuarios WHERE LOWER(usuario) = LOWER(%s) AND contrasena = %s",
                (usuario_ingresado, contrasena),
            )
            resultado = cursor.fetchone()

            if resultado:
                nombre, apellido, usuario_real = resultado
                self.usuario_actual = usuario_real
                self.nombre_actual = nombre
                self.apellido_actual = apellido

                self.registrar_log("Inicio de sesión exitoso")
                self.root.unbind("<Return>")
                self.frame_login.destroy()
                self.abrir_panel_principal()
            else:
                messagebox.showerror("Error", "Usuario o contraseña incorrectos.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo verificar el login:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def cerrar_sesion(self):
        """Cierra la sesión activa del usuario y regresa a la pantalla de login."""
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de que desea cerrar sesión?"):
            self.registrar_log("Cierre de sesión")
            self.usuario_actual = None
            self.nombre_actual = None
            self.apellido_actual = None

            for widget in self.root.winfo_children():
                widget.destroy()

            self.crear_pantalla_login()

    def abrir_ventana_registro(self):
        """Abre la ventana flotante de registro para dar de alta a un nuevo usuario."""
        self.ventana_reg = Toplevel(self.root)
        self.ventana_reg.title("Registro de Usuario")
        self.ventana_reg.geometry("350x400")
        self.centrar_ventana(self.ventana_reg, 350, 400)
        self.ventana_reg.grab_set()

        frame = Frame(self.ventana_reg, padx=20, pady=20, bg="#ffffff")
        frame.pack(fill=BOTH, expand=True)

        Label(frame, text="NUEVO USUARIO", font=("Arial", 12, "bold"), bg="#ffffff").pack(pady=5)
        Label(frame, text="Nombre:", bg="#ffffff", anchor="w").pack(fill=X)
        self.reg_nombre = Entry(frame, font=("Arial", 10))
        self.reg_nombre.pack(fill=X, pady=2)
        Label(frame, text="Apellido:", bg="#ffffff", anchor="w").pack(fill=X)
        self.reg_apellido = Entry(frame, font=("Arial", 10))
        self.reg_apellido.pack(fill=X, pady=2)
        Label(frame, text="Nombre de Usuario:", bg="#ffffff", anchor="w").pack(fill=X)
        self.reg_usuario = Entry(frame, font=("Arial", 10))
        self.reg_usuario.pack(fill=X, pady=2)
        Label(frame, text="Contraseña:", bg="#ffffff", anchor="w").pack(fill=X)
        self.reg_pass = Entry(frame, font=("Arial", 10), show="*")
        self.reg_pass.pack(fill=X, pady=2)
        Label(frame, text="Clave Administrador:", bg="#ffffff", anchor="w").pack(fill=X)
        self.reg_admin_pass = Entry(frame, font=("Arial", 10), show="*")
        self.reg_admin_pass.pack(fill=X, pady=2)

        Button(
            frame,
            text="Registrar",
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.procesar_registro,
        ).pack(fill=X, pady=10)

        # Enter registra al usuario desde cualquier campo de la ventana
        self.ventana_reg.bind("<Return>", self._on_enter_registro)
        self.reg_nombre.focus_set()

    def _on_enter_registro(self, evento=None):
        """Procesa el registro de usuario al presionar Enter."""
        self.procesar_registro()
        return "break"

    def procesar_registro(self):
        """Inserta el nuevo usuario en la base de datos tras validar la clave de administración."""
        nombre = self.reg_nombre.get().strip()
        apellido = self.reg_apellido.get().strip()
        nuevo_usu = self.reg_usuario.get().strip()
        nuevo_pas = self.reg_pass.get().strip()
        clave_admin = self.reg_admin_pass.get().strip()

        if clave_admin != self.CLAVE_ADMIN:
            messagebox.showerror("Error", "Clave de administrador incorrecta.")
            return

        if not nombre or not apellido or not nuevo_usu or not nuevo_pas:
            messagebox.showwarning("Advertencia", "Complete todos los campos.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            sql = "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nombre, apellido, nuevo_usu, nuevo_pas))
            conexion.commit()

            self.registrar_log(f"Registro exitoso del usuario '@{nuevo_usu}'")
            messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
            self.ventana_reg.destroy()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Error", "El nombre de usuario ya existe.")
            else:
                messagebox.showerror("Error", f"No se pudo registrar:\n{err}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def abrir_panel_principal(self):
        """Construye la interfaz principal con pestañas (Notebook) y todas las herramientas de inventario."""
        nombre_completo_actual = f"{self.nombre_actual} {self.apellido_actual}".strip()
        self.root.title(f"Sistema de Gestión - Base de Datos (Usuario: {nombre_completo_actual})")
        self.root.geometry("1100x800")
        self.centrar_ventana(self.root, 1100, 800)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True)

        # Pestaña 1: Gestión de Inventario
        self.tab_inventario = Frame(self.notebook)
        self.notebook.add(self.tab_inventario, text="   Gestión de Inventario   ")

        # Pestañas adicionales exclusivas para el administrador 'faroca'
        if self.usuario_actual.lower() == "faroca":
            self.tab_historial = Frame(self.notebook)
            self.notebook.add(self.tab_historial, text="   Historial de Cambios   ")

            frame_hist_top = Frame(self.tab_historial, bg="#e9ecef", padx=10, pady=10)
            frame_hist_top.pack(fill=X)
            Button(
                frame_hist_top,
                text="Actualizar Historial",
                bg="#28a745",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.cargar_historial,
            ).pack(side=LEFT, padx=5)

            Button(
                frame_hist_top,
                text="📤 Exportar CSV",
                bg="#20c997",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.exportar_historial_csv,
            ).pack(side=LEFT, padx=5)

            frame_hist_tabla = Frame(self.tab_historial)
            frame_hist_tabla.pack(fill=BOTH, expand=True, padx=10, pady=10)

            self.tree_hist = ttk.Treeview(frame_hist_tabla, show="headings")
            self.tree_hist.grid(row=0, column=0, sticky="nsew")

            scrollbar_hist_y = ttk.Scrollbar(frame_hist_tabla, orient=VERTICAL, command=self.tree_hist.yview)
            scrollbar_hist_y.grid(row=0, column=1, sticky="ns")

            scrollbar_hist_x = ttk.Scrollbar(frame_hist_tabla, orient=HORIZONTAL, command=self.tree_hist.xview)
            scrollbar_hist_x.grid(row=1, column=0, sticky="ew")

            self.tree_hist.configure(
                yscrollcommand=scrollbar_hist_y.set,
                xscrollcommand=scrollbar_hist_x.set,
            )

            frame_hist_tabla.grid_rowconfigure(0, weight=1)
            frame_hist_tabla.grid_columnconfigure(0, weight=1)

            self.cargar_historial()

            self.tab_usuarios = Frame(self.notebook)
            self.notebook.add(self.tab_usuarios, text="   Gestión de Usuarios   ")

            frame_usu_top = Frame(self.tab_usuarios, bg="#e9ecef", padx=10, pady=10)
            frame_usu_top.pack(fill=X)
            Button(
                frame_usu_top,
                text="Actualizar Lista",
                bg="#28a745",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.cargar_usuarios_admin,
            ).pack(side=LEFT, padx=5)

            frame_usu_tabla = Frame(self.tab_usuarios)
            frame_usu_tabla.pack(fill=BOTH, expand=True, padx=10, pady=10)

            self.tree_usu = ttk.Treeview(frame_usu_tabla, show="headings")
            self.tree_usu.grid(row=0, column=0, sticky="nsew")
            self.tree_usu.bind("<<TreeviewSelect>>", self.seleccionar_fila_usuario)

            scrollbar_usu_y = ttk.Scrollbar(frame_usu_tabla, orient=VERTICAL, command=self.tree_usu.yview)
            scrollbar_usu_y.grid(row=0, column=1, sticky="ns")

            scrollbar_usu_x = ttk.Scrollbar(frame_usu_tabla, orient=HORIZONTAL, command=self.tree_usu.xview)
            scrollbar_usu_x.grid(row=1, column=0, sticky="ew")

            self.tree_usu.configure(
                yscrollcommand=scrollbar_usu_y.set, xscrollcommand=scrollbar_usu_x.set
            )

            frame_usu_tabla.grid_rowconfigure(0, weight=1)
            frame_usu_tabla.grid_columnconfigure(0, weight=1)

            frame_usu_form = LabelFrame(
                self.tab_usuarios,
                text=" Administrar Usuarios ",
                font=("Arial", 10, "bold"),
                padx=10,
                pady=10,
            )
            frame_usu_form.pack(fill=X, padx=10, pady=10)

            container_usu_inputs = Frame(frame_usu_form)
            container_usu_inputs.pack(fill=X, pady=5)

            self.entries_usu = {}
            campos_usu = ["nombre", "apellido", "usuario", "contrasena"]
            for col in campos_usu:
                f = Frame(container_usu_inputs)
                f.pack(side=LEFT, padx=5, expand=True, fill=X)
                Label(f, text=col.capitalize(), font=("Arial", 9)).pack(anchor=W)
                e = Entry(f, font=("Arial", 10), show="*" if col == "contrasena" else "")
                e.pack(fill=X)
                self.entries_usu[col] = e

            frame_usu_botones = Frame(frame_usu_form)
            frame_usu_botones.pack(fill=X, pady=5)
            Button(
                frame_usu_botones,
                text="Agregar Usuario",
                bg="#17a2b8",
                fg="white",
                width=15,
                command=self.admin_agregar_usuario,
            ).pack(side=LEFT, padx=5)
            Button(
                frame_usu_botones,
                text="Modificar Seleccionado",
                bg="#ffc107",
                fg="black",
                width=18,
                command=self.admin_modificar_usuario,
            ).pack(side=LEFT, padx=5)
            Button(
                frame_usu_botones,
                text="Eliminar Seleccionado",
                bg="#dc3545",
                fg="white",
                width=18,
                command=self.admin_eliminar_usuario,
            ).pack(side=LEFT, padx=5)
            Button(
                frame_usu_botones,
                text="Limpiar Campos",
                bg="#6c757d",
                fg="white",
                width=15,
                command=self.admin_limpiar_campos,
            ).pack(side=LEFT, padx=5)

            self.cargar_usuarios_admin()

            # Pestaña exclusiva de modelos eliminados (borrado lógico)
            self.tab_eliminados = Frame(self.notebook)
            self.notebook.add(self.tab_eliminados, text="   Modelos Eliminados   ")

            frame_elim_top = Frame(self.tab_eliminados, bg="#e9ecef", padx=10, pady=10)
            frame_elim_top.pack(fill=X)

            Button(
                frame_elim_top,
                text="Actualizar Lista",
                bg="#28a745",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.cargar_modelos_eliminados,
            ).pack(side=LEFT, padx=5)

            Button(
                frame_elim_top,
                text="📤 Exportar CSV",
                bg="#20c997",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.exportar_eliminados_csv,
            ).pack(side=LEFT, padx=5)

            Button(
                frame_elim_top,
                text="↺ Restaurar Modelo",
                bg="#007bff",
                fg="white",
                font=("Arial", 10, "bold"),
                command=self.restaurar_modelo_seleccionado,
            ).pack(side=LEFT, padx=5)

            Label(
                frame_elim_top,
                text="* Los registros aquí listados fueron retirados del inventario activo.",
                bg="#e9ecef",
                fg="#555555",
                font=("Arial", 9, "italic"),
            ).pack(side=LEFT, padx=15)

            frame_elim_tabla = Frame(self.tab_eliminados)
            frame_elim_tabla.pack(fill=BOTH, expand=True, padx=10, pady=10)

            self.tree_eliminados = ttk.Treeview(frame_elim_tabla, show="headings")
            self.tree_eliminados.grid(row=0, column=0, sticky="nsew")

            # Color rojo característico del estado "Dañado" (igual que en el inventario activo)
            self.tree_eliminados.tag_configure("Dañado", background="#ff1504", foreground="#000000")

            scrollbar_elim_y = ttk.Scrollbar(frame_elim_tabla, orient=VERTICAL, command=self.tree_eliminados.yview)
            scrollbar_elim_y.grid(row=0, column=1, sticky="ns")

            scrollbar_elim_x = ttk.Scrollbar(frame_elim_tabla, orient=HORIZONTAL, command=self.tree_eliminados.xview)
            scrollbar_elim_x.grid(row=1, column=0, sticky="ew")

            self.tree_eliminados.configure(
                yscrollcommand=scrollbar_elim_y.set,
                xscrollcommand=scrollbar_elim_x.set,
            )

            frame_elim_tabla.grid_rowconfigure(0, weight=1)
            frame_elim_tabla.grid_columnconfigure(0, weight=1)

            self.cargar_modelos_eliminados()

        # Controles superiores de la pestaña de inventario (Selector de tablas, filtros, barra de búsqueda)
        frame_superior = Frame(self.tab_inventario, bg="#e9ecef", padx=10, pady=10)
        frame_superior.pack(fill=X)

        Label(frame_superior, text="Tabla:", bg="#e9ecef", font=("Arial", 10, "bold")).pack(side=LEFT, padx=5)
        self.combo_tablas = ttk.Combobox(
            frame_superior,
            values=["marcas", "modelos", "productos", "proveedores"],
            state="readonly",
            font=("Arial", 10),
            width=15,
        )
        self.combo_tablas.pack(side=LEFT, padx=5)
        self.combo_tablas.set("marcas")
        self.combo_tablas.bind("<<ComboboxSelected>>", lambda e: self.cambiar_tabla())

        Button(
            frame_superior,
            text="Refrescar",
            bg="#28a745",
            fg="white",
            command=self.cargar_datos,
        ).pack(side=LEFT, padx=5)

        Button(
            frame_superior,
            text="🔍 Filtrar por Categoría...",
            bg="#17a2b8",
            fg="white",
            font=("Arial", 9, "bold"),
            command=self.abrir_ventana_filtrar,
        ).pack(side=LEFT, padx=10)

        self.label_filtro_activo = Label(
            frame_superior,
            text="",
            font=("Arial", 9, "italic"),
            bg="#e9ecef",
            fg="#d9534f",
        )
        self.label_filtro_activo.pack(side=LEFT, padx=5)

        # --- Frame contenedor para el filtro exclusivo de Stock Bajo (Productos) ---
        self.frame_stock_bajo = Frame(frame_superior, bg="#e9ecef")
        Label(self.frame_stock_bajo, text="Stock Bajo <=", bg="#e9ecef", font=("Arial", 9, "bold")).pack(side=LEFT, padx=2)
        self.entry_stock_limite = Entry(self.frame_stock_bajo, font=("Arial", 10), width=6)
        self.entry_stock_limite.pack(side=LEFT, padx=2)
        self.entry_stock_limite.insert(0, "10") # Valor predeterminado de ejemplo
        Button(
            self.frame_stock_bajo,
            text="Aplicar",
            bg="#ffc107",
            fg="black",
            font=("Arial", 8, "bold"),
            command=self.aplicar_stock_bajo,
        ).pack(side=LEFT, padx=2)
        Button(
            self.frame_stock_bajo,
            text="Quitar",
            bg="#dc3545",
            fg="white",
            font=("Arial", 8, "bold"),
            command=self.quitar_stock_bajo,
        ).pack(side=LEFT, padx=2)
        # -------------------------------------------------------------------------------

        self.frame_ajuste_stock = Frame(frame_superior, bg="#e9ecef")
        Button(
            self.frame_ajuste_stock,
            text="➕ Entrada",
            bg="#28a745",
            fg="white",
            font=("Arial", 9, "bold"),
            command=lambda: self.abrir_modal_ajuste_stock("entrada"),
        ).pack(side=LEFT, padx=3)
        Button(
            self.frame_ajuste_stock,
            text="➖ Salida",
            bg="#dc3545",
            fg="white",
            font=("Arial", 9, "bold"),
            command=lambda: self.abrir_modal_ajuste_stock("salida"),
        ).pack(side=LEFT, padx=3)

        Label(
            frame_superior,
            text="Buscar:",
            bg="#e9ecef",
            font=("Arial", 10, "bold"),
        ).pack(side=LEFT, padx=(10, 5))
        self.entry_buscar = Entry(frame_superior, font=("Arial", 10), width=20)
        self.entry_buscar.pack(side=LEFT, padx=5)
        self.entry_buscar.bind("<KeyRelease>", self.filtrar_datos)

        Button(
            frame_superior,
            text="Limpiar",
            bg="#6c757d",
            fg="white",
            command=self.limpiar_busqueda,
        ).pack(side=LEFT, padx=5)

        Button(
            frame_superior,
            text="📘 Protocolos",
            bg="#6f42c1",
            fg="white",
            font=("Arial", 9, "bold"),
            command=self.mostrar_protocolos,
        ).pack(side=LEFT, padx=5)

        self.label_contador = Label(
            frame_superior,
            text="",
            font=("Arial", 10, "bold"),
            bg="#e9ecef",
            fg="#0056b3",
        )

        Button(
            frame_superior,
            text="Cerrar Sesión",
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.cerrar_sesion,
        ).pack(side=RIGHT, padx=5)

        # Tabla visual (Treeview) para mostrar los registros de inventario
        frame_tabla = Frame(self.tab_inventario)
        frame_tabla.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(frame_tabla, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        # Configuración de colores condicionales por estado del equipo y stock bajo
        self.tree.tag_configure("Asignado", background="#0FF50F", foreground="#000000")
        self.tree.tag_configure("Dañado", background="#ff1504", foreground="#000000")
        self.tree.tag_configure("stock_bajo", background="#ffcccc", foreground="#990000")

        scrollbar_inv_y = ttk.Scrollbar(frame_tabla, orient=VERTICAL, command=self.tree.yview)
        scrollbar_inv_y.grid(row=0, column=1, sticky="ns")

        scrollbar_inv_x = ttk.Scrollbar(frame_tabla, orient=HORIZONTAL, command=self.tree.xview)
        scrollbar_inv_x.grid(row=1, column=0, sticky="ew")

        self.tree.configure(
            yscrollcommand=scrollbar_inv_y.set, xscrollcommand=scrollbar_inv_x.set
        )

        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.seleccionar_fila)
        self.tree.bind("<Double-1>", self.mostrar_ficha_detallada)

        # Formulario de entrada dinámica para agregar, modificar o eliminar registros
        self.frame_form = LabelFrame(
            self.tab_inventario,
            text=" Gestión de Registros ",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10,
        )
        self.frame_form.pack(fill=X, padx=10, pady=10)

        self.container_inputs = Frame(self.frame_form)
        self.container_inputs.pack(fill=X, pady=5)

        # Campos dinámicos condicionales según el estado (Dañado, Asignado, Disponible, Lote)
        self.frame_nota_especial = Frame(self.frame_form, bg="#fff3cd", padx=5, pady=5)
        Label(
            self.frame_nota_especial,
            text="Motivo de Daño:",
            font=("Arial", 9, "bold"),
            bg="#fff3cd",
            fg="#856404",
        ).pack(anchor=W)
        self.entry_nota_especial = Entry(self.frame_nota_especial, font=("Arial", 10), width=50)
        self.entry_nota_especial.pack(fill=X, pady=2)

        self.frame_cliente_especial = Frame(self.frame_form, bg="#d1ecf1", padx=5, pady=5)
        Label(
            self.frame_cliente_especial,
            text="Datos del Asignado:",
            font=("Arial", 9, "bold"),
            bg="#d1ecf1",
            fg="#0c5460",
        ).pack(anchor=W)
        self.entry_cliente_especial = Entry(self.frame_cliente_especial, font=("Arial", 10), width=50)
        self.entry_cliente_especial.pack(fill=X, pady=2)

        self.frame_disponible_especial = Frame(self.frame_form, bg="#d4edda", padx=5, pady=5)
        Label(
            self.frame_disponible_especial,
            text="Nota de Disponible:",
            font=("Arial", 9, "bold"),
            bg="#d4edda",
            fg="#155724",
        ).pack(anchor=W)
        self.entry_disponible_especial = Entry(self.frame_disponible_especial, font=("Arial", 10), width=50)
        self.entry_disponible_especial.pack(fill=X, pady=2)

        self.frame_lote_especial = Frame(self.frame_form, bg="#e2f0d9", padx=5, pady=5)
        Label(
            self.frame_lote_especial,
            text="Número de Lote:",
            font=("Arial", 9, "bold"),
            bg="#e2f0d9",
            fg="#385723",
        ).pack(anchor=W)
        self.entry_lote_especial = Entry(self.frame_lote_especial, font=("Arial", 10), width=50)
        self.entry_lote_especial.pack(fill=X, pady=2)

        # Botones de acción del formulario de inventario
        frame_botones = Frame(self.frame_form)
        frame_botones.pack(fill=X, pady=5)

        Button(
            frame_botones,
            text="Agregar Nuevo",
            bg="#17a2b8",
            fg="white",
            width=15,
            command=self.agregar_registro,
        ).pack(side=LEFT, padx=5)
        Button(
            frame_botones,
            text="Modificar Seleccionado",
            bg="#ffc107",
            fg="black",
            width=18,
            command=self.modificar_registro,
        ).pack(side=LEFT, padx=5)
        Button(
            frame_botones,
            text="📋 Duplicar Seleccionado",
            bg="#6f42c1",
            fg="white",
            font=("Arial", 9, "bold"),
            width=20,
            command=self.duplicar_registro,
        ).pack(side=LEFT, padx=5)
        Button(
            frame_botones,
            text="Eliminar Seleccionado",
            bg="#dc3545",
            fg="white",
            width=18,
            command=self.eliminar_registro,
        ).pack(side=LEFT, padx=5)
        Button(
            frame_botones,
            text="Limpiar Campos",
            bg="#6c757d",
            fg="white",
            width=15,
            command=self.limpiar_campos,
        ).pack(side=LEFT, padx=5)

        Button(
            frame_botones,
            text="📤 Exportar CSV",
            bg="#20c997",
            fg="white",
            font=("Arial", 9, "bold"),
            width=18,
            command=self.exportar_csv,
        ).pack(side=LEFT, padx=5)

        Button(
            frame_botones,
            text="📥 Importar CSV",
            bg="#fd7e14",
            fg="white",
            font=("Arial", 9, "bold"),
            width=18,
            command=self.importar_csv,
        ).pack(side=LEFT, padx=5)

        self.cambiar_tabla()

    def exportar_csv(self):
        """Exporta a CSV compatible con Excel los registros visibles en la tabla actual."""
        columnas = list(self.tree["columns"]) if self.tree else []
        filas = self.tree.get_children("") if self.tree else ()
        if not columnas or not filas:
            messagebox.showwarning(
                "Sin datos",
                "No hay registros visibles para exportar. Cargue o filtre la tabla primero.",
            )
            return

        tabla_actual = self.combo_tablas.get()
        nombre_sugerido = f"{tabla_actual}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        ruta_archivo = filedialog.asksaveasfilename(
            title="Guardar exportación CSV",
            defaultextension=".csv",
            initialfile=nombre_sugerido,
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
        )
        if not ruta_archivo:
            return

        try:
            # utf-8-sig agrega el BOM que Excel necesita para mostrar bien los acentos
            with open(ruta_archivo, "w", newline="", encoding="utf-8-sig") as archivo:
                escritor = csv.writer(archivo, delimiter=";")
                escritor.writerow([str(columna) for columna in columnas])
                for item in filas:
                    valores = self.tree.item(item, "values")
                    escritor.writerow(
                        ["" if valor is None else str(valor) for valor in valores]
                    )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo CSV:\n{e}")
            return

        self.app.registrar_log(
            f"Exportó la tabla '{tabla_actual}' a CSV ({len(filas)} registros): {ruta_archivo}"
        )
        messagebox.showinfo(
            "Exportación completada",
            f"Se exportaron {len(filas)} registros de '{tabla_actual}' a:\n{ruta_archivo}",
        )

    # --- FUNCIONALIDAD: IMPORTACIÓN DESDE CSV ---
    # Campos condicionales del formulario de "modelos": columna -> (entrada especial, marco especial).
    # Solo se exigen cuando su marco está visible en pantalla.
    COLUMNAS_ESPECIALES_MODELOS = {
        "nota_dano": ("entry_nota_especial", "frame_nota_especial"),
        "nota_disponible": ("entry_disponible_especial", "frame_disponible_especial"),
        "nota_asignado": ("entry_cliente_especial", "frame_cliente_especial"),
        "lote": ("entry_lote_especial", "frame_lote_especial"),
    }

    # Campos que el sistema permite dejar en blanco sin bloquear el guardado
    CAMPOS_PERMITIDOS_EN_BLANCO = {"nota_dano", "nota_asignado"}

    def _validar_campos_en_blanco(self, tabla_actual, datos):
        """Devuelve (errores, columnas_vacias) para los campos del formulario sin datos.

        Compara el valor final que se va a guardar, de modo que los campos
        condicionales de 'modelos' solo se exigen cuando su marco está visible.
        """
        errores = []
        columnas_vacias = []
        especiales = self.COLUMNAS_ESPECIALES_MODELOS if tabla_actual == "modelos" else {}

        for columna, valor in datos.items():
            if columna in especiales:
                continue  # Los campos con entrada dirigida se validan aparte
            if columna in self.CAMPOS_PERMITIDOS_EN_BLANCO:
                continue  # Campo autorizado para quedar en blanco
            if valor is None or str(valor).strip() == "":
                errores.append(f"• {columna}: no puede quedar en blanco.")
                columnas_vacias.append(columna)

        if tabla_actual == "modelos":
            for columna, (attr_entrada, attr_marco) in especiales.items():
                if columna in self.CAMPOS_PERMITIDOS_EN_BLANCO:
                    continue  # Campo con permiso explícito de quedar vacío
                marco = getattr(self, attr_marco, None)
                if marco is None or marco.winfo_manager() == "":
                    continue  # Campo condicional oculto: no se exige en este estado
                texto = datos.get(columna)
                if texto is None or str(texto).strip() == "":
                    errores.append(f"• {columna}: no puede quedar en blanco.")
                    columnas_vacias.append(columna)

        return errores, columnas_vacias

    def _enfocar_campo_vacio(self, columnas):
        """Posiciona el cursor en el primer campo en blanco detectado (usa la entrada dirigida si existe)."""
        if not columnas:
            return
        especial = self.COLUMNAS_ESPECIALES_MODELOS.get(columnas[0])
        if especial:
            entrada = getattr(self, especial[0], None)
            if entrada is not None:
                try:
                    entrada.focus_set()
                    entrada.select_range(0, END)
                    return
                except Exception:
                    pass
        self._enfocar_campo(columnas[0])

    def _existe_registro_igual(self, tabla_actual, datos, cursor, id_excluir=None):
        """Comprueba si la tabla ya contiene una fila con TODOS los valores idénticos.

        Devuelve el ID de la fila coincidente o None. La comparación tolera valores
        NULL en ambas filas. Solo lectura; no modifica la base de datos.
        """
        condiciones = []
        parametros = []
        for col, val in datos.items():
            condiciones.append(f"(`{col}` = %s OR (%s IS NULL AND `{col}` IS NULL))")
            parametros.extend([val, val])

        if tabla_actual == "modelos":
            condiciones.append("(eliminado = 0 OR eliminado IS NULL)")
        if id_excluir is not None:
            condiciones.append("`id` <> %s")
            parametros.append(id_excluir)

        consulta = (
            f"SELECT `id` FROM {tabla_actual} WHERE "
            + " AND ".join(condiciones)
            + " LIMIT 1"
        )
        cursor.execute(consulta, tuple(parametros))
        fila = cursor.fetchone()
        return fila[0] if fila else None

    def importar_csv(self):
        """Importa registros desde un CSV a la tabla activa.

        La primera fila debe contener los nombres de las columnas. El delimitador
        se detecta automáticamente (';' o ','). Se importan las filas válidas y se
        informan las rechazadas por campos vacíos, números inválidos o duplicados.
        """
        tabla_actual = self.combo_tablas.get()
        tablas_permitidas = {"marcas", "modelos", "productos", "proveedores"}
        if tabla_actual not in tablas_permitidas:
            messagebox.showerror(
                "Error", "La tabla seleccionada no es válida para importar."
            )
            return

        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar archivo CSV para importar",
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
        )
        if not ruta_archivo:
            return

        # Lectura tolerante a UTF-8 con/sin BOM y, como respaldo, latin-1
        contenido = None
        try:
            for codificacion in ("utf-8-sig", "latin-1"):
                try:
                    with open(ruta_archivo, "r", encoding=codificacion, newline="") as archivo:
                        contenido = archivo.read()
                    break
                except UnicodeDecodeError:
                    continue
            if contenido is None:
                raise ValueError("No se pudo leer el archivo con una codificación compatible.")

            try:
                delimitador = csv.Sniffer().sniff(contenido[:4096], delimiters=";,").delimiter
            except csv.Error:
                delimitador = ";"

            lector = csv.reader(io.StringIO(contenido), delimiter=delimitador)
            filas_csv = [f for f in lector if any(str(c).strip() for c in f)]
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el archivo CSV:\n{e}")
            return

        if not filas_csv:
            messagebox.showwarning("Sin datos", "El archivo CSV está vacío.")
            return

        encabezados = [str(c).strip().lower() for c in filas_csv[0]]
        columnas_formulario = list(self.entries_inventario.keys())
        permitidas = {c.lower(): c for c in columnas_formulario}

        desconocidas = [h for h in encabezados if h not in permitidas]
        if desconocidas:
            messagebox.showerror(
                "Encabezados no válidos",
                f"El CSV contiene columnas que no existen en la tabla '{tabla_actual}':\n• "
                + "\n• ".join(desconocidas)
                + "\n\nLa primera fila debe contener los nombres de las columnas.",
            )
            return

        permitidas_blanco = {c.lower() for c in self.CAMPOS_PERMITIDOS_EN_BLANCO}
        requeridas = [c for c in columnas_formulario if c.lower() not in permitidas_blanco]
        faltantes = [c for c in requeridas if c.lower() not in encabezados]
        if faltantes:
            messagebox.showerror(
                "Faltan columnas",
                "El CSV no contiene las siguientes columnas obligatorias:\n• "
                + "\n• ".join(faltantes),
            )
            return

        importados = 0
        rechazadas = []
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            for numero, fila in enumerate(filas_csv[1:], start=2):
                datos = {col: None for col in columnas_formulario}
                for pos, encabezado in enumerate(encabezados):
                    columna = permitidas[encabezado]
                    valor = fila[pos].strip() if pos < len(fila) else ""
                    datos[columna] = valor if valor != "" else None

                errores_blanco, _ = self._validar_campos_en_blanco(tabla_actual, datos)
                if errores_blanco:
                    rechazadas.append((numero, errores_blanco))
                    continue

                datos, errores_num, _ = self.validar_campos_numericos(datos)
                if errores_num:
                    rechazadas.append((numero, errores_num))
                    continue

                id_existente = self._existe_registro_igual(tabla_actual, datos, cursor)
                if id_existente is not None:
                    rechazadas.append(
                        (numero, [f"Ya existe un registro idéntico (ID: {id_existente})."])
                    )
                    continue

                cols = list(datos.keys())
                vals = list(datos.values())
                cols_sql = ", ".join([f"`{c}`" for c in cols])
                placeholders = ", ".join(["%s"] * len(vals))
                cursor.execute(
                    f"INSERT INTO {tabla_actual} ({cols_sql}) VALUES ({placeholders})",
                    tuple(vals),
                )
                conexion.commit()
                importados += 1
        except Exception as e:
            messagebox.showerror("Error", f"Error durante la importación:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

        if importados:
            self.quitar_filtro_avanzado(recargar=False)
        self.cargar_datos()

        self.registrar_log(
            f"Importó {importados} registros a '{tabla_actual}' desde CSV: {ruta_archivo}"
            + (f" ({len(rechazadas)} rechazadas)" if rechazadas else "")
        )

        resumen = f"Se importaron {importados} registros en '{tabla_actual}'."
        if rechazadas:
            detalle = []
            for numero, errores in rechazadas[:15]:
                detalle.append(f"Fila {numero}: " + " ".join(errores))
            if len(rechazadas) > 15:
                detalle.append(f"... y {len(rechazadas) - 15} fila(s) más.")
            messagebox.showwarning(
                "Importación completada con rechazos",
                resumen
                + f"\n\nFilas rechazadas: {len(rechazadas)}\n\n"
                + "\n".join(detalle),
            )
        else:
            messagebox.showinfo("Importación completada", resumen)

    def abrir_modal_ajuste_stock(self, tipo):
        """Abre una ventana emergente para registrar una entrada o salida de stock."""
        if tipo not in ("entrada", "salida"):
            messagebox.showerror("Error", "El tipo de ajuste de stock no es válido.")
            return
        if self.combo_tablas.get() != "productos":
            messagebox.showwarning(
                "Advertencia",
                "El ajuste rápido de stock solo aplica para la tabla 'productos'.",
            )
            return

        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning(
                "Advertencia", "Seleccione un producto de la tabla para realizar el ajuste."
            )
            return

        id_registro = seleccion[0]
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute("DESCRIBE productos")
            columnas = [fila[0] for fila in cursor.fetchall()]
            col_stock = self._nombre_columna_stock(columnas)
            if not col_stock:
                messagebox.showerror(
                    "Error", "No se encontró una columna de stock en 'productos'."
                )
                return

            cursor.execute("SELECT * FROM productos WHERE id = %s", (id_registro,))
            registro = cursor.fetchone()
            if not registro:
                messagebox.showerror("Error", "No se encontró el producto seleccionado.")
                return

            indices = {col.lower(): indice for indice, col in enumerate(columnas)}
            valor_stock = registro[indices[col_stock.lower()]]
            stock_actual = float(valor_stock) if valor_stock is not None else 0.0
            nombre_producto = f"ID #{id_registro}"
            for candidata in ("nombre", "producto", "descripcion", "item", "articulo"):
                indice = indices.get(candidata)
                if indice is not None and registro[indice]:
                    nombre_producto = str(registro[indice])
                    break
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar el producto:\n{e}")
            return
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

        es_entrada = tipo == "entrada"
        titulo = "Registrar Entrada de Stock" if es_entrada else "Registrar Salida de Stock"
        color = "#28a745" if es_entrada else "#dc3545"
        ventana = Toplevel(self.root)
        ventana.title(titulo)
        ventana.geometry("380x280")
        self.centrar_ventana(ventana, 380, 280)
        ventana.grab_set()

        frame = Frame(ventana, padx=20, pady=20, bg="#ffffff")
        frame.pack(fill=BOTH, expand=True)
        Label(
            frame, text=titulo.upper(), font=("Arial", 12, "bold"), bg="#ffffff", fg=color
        ).pack(pady=(0, 10))
        Label(
            frame,
            text=f"Producto: {nombre_producto}",
            font=("Arial", 10, "bold"),
            bg="#ffffff",
            anchor="w",
        ).pack(fill=X, pady=2)
        stock_mostrado = int(stock_actual) if stock_actual.is_integer() else stock_actual
        Label(
            frame,
            text=f"Stock Actual: {stock_mostrado}",
            font=("Arial", 10),
            bg="#ffffff",
            fg="#555555",
            anchor="w",
        ).pack(fill=X, pady=2)
        Label(
            frame,
            text=f"Cantidad a {'Ingresar' if es_entrada else 'Retirar'}:",
            font=("Arial", 10, "bold"),
            bg="#ffffff",
            anchor="w",
        ).pack(fill=X, pady=(10, 2))
        entry_cantidad = Entry(frame, font=("Arial", 11), width=15)
        entry_cantidad.pack(fill=X, pady=2)
        entry_cantidad.focus_set()

        comando = lambda: self.procesar_ajuste_stock(
            ventana, tipo, id_registro, stock_actual, entry_cantidad, col_stock, nombre_producto
        )
        entry_cantidad.bind("<Return>", lambda evento: comando())
        Button(
            frame,
            text="Confirmar Operación",
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            command=comando,
        ).pack(fill=X, pady=15)

    def procesar_ajuste_stock(
        self, ventana, tipo, id_registro, stock_actual, entry_cantidad, col_stock, nombre_producto
    ):
        """Valida la cantidad y actualiza el stock del producto."""
        cant_str = entry_cantidad.get().strip()
        try:
            cantidad = float(cant_str)
            if cantidad <= 0:
                messagebox.showwarning(
                    "Advertencia", "La cantidad debe ser un número mayor a 0."
                )
                return
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingrese un número válido.")
            return

        es_entrada = tipo == "entrada"
        if not es_entrada and cantidad > stock_actual:
            messagebox.showerror(
                "Error de Stock Insuficiente",
                f"No es posible retirar {cantidad} unidades.\n"
                f"El stock actual disponible es: {stock_actual}",
            )
            return

        nuevo_stock = stock_actual + cantidad if es_entrada else stock_actual - cantidad
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                f"UPDATE productos SET `{col_stock}` = %s WHERE id = %s",
                (nuevo_stock, id_registro),
            )
            conexion.commit()
            self.registrar_log(
                f"Ajuste de stock ({tipo.upper()}): {cantidad} unidades para producto "
                f"'{nombre_producto}' (Stock anterior: {stock_actual}, Nuevo stock: {nuevo_stock})"
            )
            stock_mostrado = int(nuevo_stock) if nuevo_stock.is_integer() else nuevo_stock
            messagebox.showinfo(
                "Éxito",
                f"Operación realizada correctamente.\n\nNuevo Stock: {stock_mostrado}",
            )
            ventana.destroy()
            self.cargar_datos()
        except Exception as e:
            messagebox.showerror(
                "Error", f"No se pudo actualizar el stock en la base de datos:\n{e}"
            )
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    # --- MÉTODO PARA ORDENAR COLUMNAS AL HACER CLIC EN LOS ENCABEZADOS ---
    @staticmethod
    def _clave_orden(valor):
        """Genera una clave de ordenamiento que no falla al mezclar números y texto."""
        texto = "" if valor is None else str(valor).strip()
        try:
            return (0, float(texto))
        except ValueError:
            return (1, texto.lower())

    def ordenar_columna(self, columna, reverse):
        """Ordena de forma ascendente o descendente los elementos de la tabla al hacer clic en una columna."""
        try:
            filas = [(self.tree.set(child, columna), child) for child in self.tree.get_children('')]
        except Exception:
            return

        filas.sort(key=lambda x: self._clave_orden(x[0]), reverse=reverse)

        for index, (val, child) in enumerate(filas):
            self.tree.move(child, '', index)

        self.tree.heading(columna, command=lambda: self.ordenar_columna(columna, not reverse))

    # --- Lógica del filtro de stock bajo ---
    def aplicar_stock_bajo(self):
        """Valida y activa el filtro de stock bajo para la tabla de productos."""
        if self.combo_tablas.get() != "productos":
            messagebox.showwarning("Advertencia", "El filtro de stock bajo solo está disponible para la tabla 'productos'.")
            return
        
        limite_str = self.entry_stock_limite.get().strip()
        if not limite_str.isdigit():
            messagebox.showerror("Error", "Por favor, ingrese una cantidad numérica válida.")
            return
        
        self.cantidad_stock_limite = int(limite_str)
        self.filtro_stock_bajo_activo = True
        self.cargar_datos()

    def quitar_stock_bajo(self):
        """Desactiva el filtro de stock bajo."""
        self.filtro_stock_bajo_activo = False
        self.cargar_datos()

    def abrir_ventana_filtrar(self):
        """Abre la ventana flotante que permite aplicar filtros avanzados por categorías o campos del inventario."""
        tabla_actual = self.combo_tablas.get()
        es_modelos = tabla_actual == "modelos"
        alto_ventana = 620 if es_modelos else 300

        self.ventana_filtro_ref = Toplevel(self.root)
        self.ventana_filtro_ref.title(f"Filtrar {tabla_actual.capitalize()}")
        self.ventana_filtro_ref.geometry(f"400x{alto_ventana}")
        self.centrar_ventana(self.ventana_filtro_ref, 400, alto_ventana)
        self.ventana_filtro_ref.grab_set()

        if es_modelos:
            canvas = Canvas(self.ventana_filtro_ref, bg="#ffffff", highlightthickness=0)
            scrollbar = ttk.Scrollbar(self.ventana_filtro_ref, orient=VERTICAL, command=canvas.yview)
            frame = Frame(canvas, padx=15, pady=15, bg="#ffffff")
            
            frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side=LEFT, fill=BOTH, expand=True)
            scrollbar.pack(side=RIGHT, fill=Y)
        else:
            frame = Frame(self.ventana_filtro_ref, padx=15, pady=15, bg="#ffffff")
            frame.pack(fill=BOTH, expand=True)

        Label(
            frame,
            text=f"Filtrar registros de [{tabla_actual.upper()}]",
            font=("Arial", 11, "bold"),
            bg="#ffffff",
            fg="#333333",
        ).pack(pady=5)

        if not es_modelos:
            Label(
                frame, text="Seleccione la Categoría (Columna):", bg="#ffffff", anchor="w"
            ).pack(fill=X, pady=(5, 0))
            self.combo_columna_filtro = ttk.Combobox(
                frame, state="readonly", font=("Arial", 10)
            )
            self.combo_columna_filtro.pack(fill=X, pady=5)

            Label(
                frame, text="Seleccione el Contenido a Buscar:", bg="#ffffff", anchor="w"
            ).pack(fill=X, pady=(5, 0))
            self.combo_valor_filtro = ttk.Combobox(
                frame, state="readonly", font=("Arial", 10)
            )
            self.combo_valor_filtro.pack(fill=X, pady=5)

            try:
                conexion = self.conectar_db()
                cursor = conexion.cursor()
                cursor.execute(f"DESCRIBE {tabla_actual}")
                cols = [
                    row[0]
                    for row in cursor.fetchall()
                    if row[0].lower() != "id" and not self.es_columna_foranea(row[0])
                ]
                conexion.close()
                self.combo_columna_filtro["values"] = cols
                if cols:
                    self.combo_columna_filtro.set(cols[0])
                    self.actualizar_valores_filtro(cols[0], tabla_actual)
            except Exception as e:
                print(f"Error al cargar columnas para filtro: {e}")

            self.combo_columna_filtro.bind(
                "<<ComboboxSelected>>",
                lambda e: self.actualizar_valores_filtro(
                    self.combo_columna_filtro.get(), tabla_actual
                ),
            )
        else:
            frame_modelo_avanzado = LabelFrame(
                frame,
                text=" Filtro Avanzado Modelos ",
                font=("Arial", 9, "bold"),
                bg="#ffffff",
                padx=8,
                pady=8,
            )
            frame_modelo_avanzado.pack(fill=X, pady=(5, 0))

            Label(frame_modelo_avanzado, text="Marca:", bg="#ffffff", anchor="w").pack(fill=X)
            self.combo_marca_filtro = ttk.Combobox(
                frame_modelo_avanzado, state="readonly", font=("Arial", 10)
            )
            self.combo_marca_filtro.pack(fill=X, pady=2)
            self.combo_marca_filtro.bind("<<ComboboxSelected>>", self.actualizar_modelos_filtro)

            Label(frame_modelo_avanzado, text="Modelo:", bg="#ffffff", anchor="w").pack(fill=X, pady=(5, 0))
            self.combo_modelo_filtro = ttk.Combobox(
                frame_modelo_avanzado, state="readonly", font=("Arial", 10)
            )
            self.combo_modelo_filtro.pack(fill=X, pady=2)

            Label(frame_modelo_avanzado, text="Lote:", bg="#ffffff", anchor="w").pack(fill=X, pady=(5, 0))
            self.combo_lote_filtro = ttk.Combobox(
                frame_modelo_avanzado, state="readonly", font=("Arial", 10)
            )
            self.combo_lote_filtro.pack(fill=X, pady=2)

            Label(frame_modelo_avanzado, text="Estado de Almacén:", bg="#ffffff", anchor="w").pack(fill=X, pady=(5, 0))
            self.combo_estado_filtro = ttk.Combobox(
                frame_modelo_avanzado, state="readonly", font=("Arial", 10)
            )
            self.combo_estado_filtro.pack(fill=X, pady=2)

            Label(frame_modelo_avanzado, text="Tipo :", bg="#ffffff", anchor="w").pack(fill=X, pady=(5, 0))
            self.combo_tipo_filtro = ttk.Combobox(
                frame_modelo_avanzado, state="readonly", font=("Arial", 10)
            )
            self.combo_tipo_filtro.pack(fill=X, pady=2)

            Label(frame_modelo_avanzado, text="Fecha (Ej: YYYY-MM-DD o parcial):", bg="#ffffff", anchor="w").pack(fill=X, pady=(5, 0))
            self.entry_fecha_filtro = Entry(
                frame_modelo_avanzado, font=("Arial", 10)
            )
            self.entry_fecha_filtro.pack(fill=X, pady=2)
            if self.filtro_fecha_activo:
                self.entry_fecha_filtro.insert(0, self.filtro_fecha_activo)

            self.cargar_opciones_filtro_modelos()

        btn_frame = Frame(frame, bg="#ffffff")
        btn_frame.pack(fill=X, pady=15)

        Button(
            btn_frame,
            text="Aplicar Filtro",
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.aplicar_filtro_avanzado,
        ).pack(side=LEFT, expand=True, fill=X, padx=2)
        
        Button(
            btn_frame,
            text="Quitar Filtro",
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.quitar_filtro_avanzado,
        ).pack(side=LEFT, expand=True, fill=X, padx=2)
        
        self.ventana_filtro_ref.protocol("WM_DELETE_WINDOW", self.cerrar_ventana_filtro)

    def cerrar_ventana_filtro(self):
        """Destruye y limpia las referencias asociadas a la ventana de filtros."""
        self.ventana_filtro_ref = None
        self.combo_marca_filtro = None
        self.combo_modelo_filtro = None
        self.combo_lote_filtro = None
        self.combo_estado_filtro = None
        self.combo_tipo_filtro = None
        for w in self.root.winfo_children():
            if isinstance(w, Toplevel) and w.title().startswith("Filtrar"):
                w.destroy()

    def _normalizar_valores(self, valores_raw):
        """Elimina duplicados ignorando diferencias de mayúsculas/minúsculas y espacios sobrantes."""
        vistos = {}
        for val in valores_raw:
            if val is not None:
                s = str(val).strip()
                if s != "":
                    s_limpio = " ".join(s.split())
                    clave_lower = s_limpio.lower()
                    if clave_lower not in vistos:
                        vistos[clave_lower] = s_limpio
        return sorted(list(vistos.values()), key=lambda x: x.lower())

    def cargar_opciones_filtro_modelos(self):
        """Carga y normaliza los valores únicos para los menús desplegables del filtro avanzado de modelos."""
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute("DESCRIBE modelos")
            cols_modelo = [row[0] for row in cursor.fetchall()]

            if self.combo_marca_filtro and self.combo_marca_filtro.winfo_exists():
                if "marca" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `marca` FROM modelos WHERE `marca` IS NOT NULL AND TRIM(`marca`) <> ''")
                    marcas_raw = [row[0] for row in cursor.fetchall()]
                    marcas = self._normalizar_valores(marcas_raw)
                    self.combo_marca_filtro["values"] = ["(Todas)"] + marcas
                else:
                    self.combo_marca_filtro["values"] = ["(Todas)"]
                
                if self.filtro_marca_activa:
                    self.combo_marca_filtro.set(self.filtro_marca_activa)
                else:
                    self.combo_marca_filtro.set("(Todas)")

            if self.combo_lote_filtro and self.combo_lote_filtro.winfo_exists():
                if "lote" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `lote` FROM modelos WHERE `lote` IS NOT NULL AND TRIM(`lote`) <> ''")
                    lotes_raw = [row[0] for row in cursor.fetchall()]
                    lotes = self._normalizar_valores(lotes_raw)
                    self.combo_lote_filtro["values"] = ["(Todos)"] + lotes
                else:
                    self.combo_lote_filtro["values"] = ["(Todos)"]
                
                if self.filtro_lote_activo:
                    self.combo_lote_filtro.set(self.filtro_lote_activo)
                else:
                    self.combo_lote_filtro.set("(Todos)")

            if self.combo_estado_filtro and self.combo_estado_filtro.winfo_exists():
                if "estado_de_almacen" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `estado_de_almacen` FROM modelos WHERE `estado_de_almacen` IS NOT NULL AND TRIM(`estado_de_almacen`) <> ''")
                    estados_raw = [row[0] for row in cursor.fetchall()]
                    estados = self._normalizar_valores(estados_raw)
                    self.combo_estado_filtro["values"] = ["(Todos)"] + estados
                else:
                    self.combo_estado_filtro["values"] = ["(Todos)"]
                
                if self.filtro_estado_activo:
                    self.combo_estado_filtro.set(self.filtro_estado_activo)
                else:
                    self.combo_estado_filtro.set("(Todos)")

            posible_tipo = None
            for c in ["tipo", "tipo_movimiento", "categoria", "operacion"]:
                if c in cols_modelo:
                    posible_tipo = c
                    break

            self.col_tipo_db = posible_tipo
            if self.combo_tipo_filtro and self.combo_tipo_filtro.winfo_exists():
                if posible_tipo:
                    cursor.execute(f"SELECT DISTINCT `{posible_tipo}` FROM modelos WHERE `{posible_tipo}` IS NOT NULL AND TRIM(`{posible_tipo}`) <> ''")
                    tipos_raw = [row[0] for row in cursor.fetchall()]
                    tipos = self._normalizar_valores(tipos_raw)
                    self.combo_tipo_filtro["values"] = ["(Todos)"] + tipos
                else:
                    self.combo_tipo_filtro["values"] = ["(Todos)"]

                if self.filtro_tipo_activo:
                    self.combo_tipo_filtro.set(self.filtro_tipo_activo)
                else:
                    self.combo_tipo_filtro.set("(Todos)")

            conexion.close()
            self.actualizar_modelos_filtro()
        except Exception as e:
            print(f"Error al cargar opciones de filtro para modelos: {e}")

    def actualizar_modelos_filtro(self, event=None):
        """Actualiza la lista de modelos disponibles en los filtros según la marca seleccionada."""
        if not self.combo_modelo_filtro or not self.combo_modelo_filtro.winfo_exists():
            return

        marca = self.combo_marca_filtro.get().strip() if self.combo_marca_filtro else "(Todas)"
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            
            cursor.execute("DESCRIBE modelos")
            cols_modelo = [row[0] for row in cursor.fetchall()]
            col_nom = "modelo" if "modelo" in cols_modelo else ("nombre" if "nombre" in cols_modelo else cols_modelo[1])
            self.col_nombre_modelo_db = col_nom

            if marca and marca != "(Todas)":
                cursor.execute(
                    f"SELECT DISTINCT `{col_nom}` FROM modelos WHERE TRIM(`marca`) = %s AND `{col_nom}` IS NOT NULL AND TRIM(`{col_nom}`) <> ''",
                    (marca,),
                )
            else:
                cursor.execute(
                    f"SELECT DISTINCT `{col_nom}` FROM modelos WHERE `{col_nom}` IS NOT NULL AND TRIM(`{col_nom}`) <> ''"
                )

            modelos_raw = [row[0] for row in cursor.fetchall()]
            modelos = self._normalizar_valores(modelos_raw)
            conexion.close()

            self.combo_modelo_filtro["values"] = ["(Todos)"] + modelos
            if self.filtro_modelo_activo in modelos:
                self.combo_modelo_filtro.set(self.filtro_modelo_activo)
            else:
                self.combo_modelo_filtro.set("(Todos)")
        except Exception as e:
            print(f"Error al actualizar modelos para filtro: {e}")

    def actualizar_valores_filtro(self, columna, tabla):
        """Actualiza los valores de la lista de contenidos al cambiar de columna en el filtro básico."""
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                f"SELECT DISTINCT `{columna}` FROM {tabla} WHERE `{columna}` IS NOT NULL"
            )
            valores_raw = [row[0] for row in cursor.fetchall()]
            valores = self._normalizar_valores(valores_raw)
            conexion.close()
            if hasattr(self, "combo_valor_filtro") and self.combo_valor_filtro.winfo_exists():
                self.combo_valor_filtro["values"] = valores
                if valores:
                    self.combo_valor_filtro.set(valores[0])
                else:
                    self.combo_valor_filtro.set("")
        except Exception as e:
            print(f"Error al obtener valores únicos: {e}")

    def aplicar_filtro_avanzado(self):
        """Guarda los criterios seleccionados en el filtro avanzado y recarga los datos en pantalla."""
        tabla_actual = self.combo_tablas.get()

        if tabla_actual == "modelos":
            marca = self.combo_marca_filtro.get().strip() if self.combo_marca_filtro else "(Todas)"
            modelo = self.combo_modelo_filtro.get().strip() if self.combo_modelo_filtro else "(Todos)"
            lote = self.combo_lote_filtro.get().strip() if self.combo_lote_filtro else "(Todos)"
            estado = self.combo_estado_filtro.get().strip() if self.combo_estado_filtro else "(Todos)"
            tipo = self.combo_tipo_filtro.get().strip() if self.combo_tipo_filtro else "(Todos)"
            fecha = self.entry_fecha_filtro.get().strip() if hasattr(self, "entry_fecha_filtro") else ""

            tiene_marca = marca and marca != "(Todas)"
            tiene_modelo = modelo and modelo != "(Todos)"
            tiene_lote = lote and lote != "(Todos)"
            tiene_estado = estado and estado != "(Todos)"
            tiene_tipo = tipo and tipo != "(Todos)"
            tiene_fecha = bool(fecha)

            if not (tiene_marca or tiene_modelo or tiene_lote or tiene_estado or tiene_tipo or tiene_fecha):
                messagebox.showwarning("Advertencia", "Seleccione al menos un criterio de filtro válido.")
                return

            self.filtro_marca_activa = marca if tiene_marca else None
            self.filtro_modelo_activo = modelo if tiene_modelo else None
            self.filtro_lote_activo = lote if tiene_lote else None
            self.filtro_estado_activo = estado if tiene_estado else None
            self.filtro_tipo_activo = tipo if tiene_tipo else None
            self.filtro_fecha_activo = fecha if tiene_fecha else None

            partes = []
            if tiene_marca: partes.append(f"Marca: {marca}")
            if tiene_modelo: partes.append(f"Modelo: {modelo}")
            if tiene_lote: partes.append(f"Lote: {lote}")
            if tiene_estado: partes.append(f"Estado: {estado}")
            if tiene_tipo: partes.append(f"Tipo: {tipo}")
            if tiene_fecha: partes.append(f"Fecha: {fecha}")

            self.label_filtro_activo.config(text=f"[Filtro: {' y '.join(partes)}]")
            self.filtro_columna_activo = None
            self.filtro_valor_activo = None
        else:
            col = self.combo_columna_filtro.get()
            val = self.combo_valor_filtro.get()
            if not col or not val:
                messagebox.showwarning("Advertencia", "Seleccione una columna y un valor válido.")
                return

            self.filtro_columna_activo = col
            self.filtro_valor_activo = val
            self.filtro_marca_activa = None
            self.filtro_modelo_activo = None
            self.filtro_lote_activo = None
            self.filtro_estado_activo = None
            self.filtro_tipo_activo = None
            self.filtro_fecha_activo = None
            self.label_filtro_activo.config(text=f"[Filtro: {col} = {val}]")

        self.cerrar_ventana_filtro()
        self.cargar_datos()

    def quitar_filtro_avanzado(self, recargar=True):
        """Resetea todos los filtros aplicados y vuelve a cargar todos los registros."""
        self.filtro_columna_activo = None
        self.filtro_valor_activo = None
        self.filtro_marca_activa = None
        self.filtro_modelo_activo = None
        self.filtro_lote_activo = None
        self.filtro_estado_activo = None
        self.filtro_tipo_activo = None
        self.filtro_fecha_activo = None
        if self.label_filtro_activo:
            self.label_filtro_activo.config(text="")
        self.cerrar_ventana_filtro()
        if recargar:
            self.cargar_datos()

    def es_columna_foranea(self, nombre_col):
        """Verifica si una columna representa una clave foránea o columna oculta para omitirla en las vistas principales."""
        n = nombre_col.lower()
        return (
            (n != "id" and ("id_" in n or n.endswith("_id")))
            or n in ("eliminado", "motivo_eliminacion")
        )

    def _obtener_columnas_visibles(self, cursor, tabla):
        """Filtra y devuelve las columnas que deben mostrarse visualmente en la tabla (Treeview)."""
        cursor.execute(f"DESCRIBE {tabla}")
        todas = [row[0] for row in cursor.fetchall()]
        visibles = []
        indices = []
        idx_id_real = None
        for idx, col in enumerate(todas):
            c_low = col.lower()
            if c_low == "id":
                idx_id_real = idx
            if self.es_columna_foranea(col):
                continue
            visibles.append(col)
            indices.append(idx)
        return todas, visibles, indices, idx_id_real

    def cambiar_tabla(self):
        """Se ejecuta al cambiar de tabla en el menú superior, rediseñando los inputs y recargando los datos."""
        self.quitar_filtro_avanzado(recargar=False)
        if hasattr(self, "entry_buscar") and self.entry_buscar:
            self.entry_buscar.delete(0, END)

        # Restablecer filtro de stock bajo al cambiar de tabla
        self.filtro_stock_bajo_activo = False

        for widget in self.container_inputs.winfo_children():
            widget.destroy()

        self.entries_inventario = {}
        self.meta_columnas = {}
        tabla_actual = self.combo_tablas.get()

        if tabla_actual == "modelos":
            self.label_contador.pack(side=LEFT, padx=15)
        else:
            self.label_contador.pack_forget()
            self.label_contador.config(text="")

        if tabla_actual == "productos":
            self.frame_stock_bajo.pack(side=LEFT, padx=10)
            if self.frame_ajuste_stock:
                self.frame_ajuste_stock.pack(side=LEFT, padx=5)
        else:
            self.frame_stock_bajo.pack_forget()
            if self.frame_ajuste_stock:
                self.frame_ajuste_stock.pack_forget()

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"DESCRIBE {tabla_actual}")
            columnas = cursor.fetchall()

            for col in columnas:
                nombre_col = col[0]
                # Guardar metadatos de cada columna para la validación numérica
                self.meta_columnas[nombre_col] = {
                    "tipo": str(col[1]),
                    "nulo": str(col[2]).upper() == "YES",
                    "default": col[4],
                }
                if nombre_col.lower() == "id" or self.es_columna_foranea(nombre_col):
                    continue

                f = Frame(self.container_inputs)
                f.pack(side=LEFT, padx=5, expand=True, fill=X)
                Label(f, text=nombre_col.capitalize(), font=("Arial", 9)).pack(anchor=W)

                if nombre_col.lower() == "estado_de_almacen":
                    e = ttk.Combobox(
                        f,
                        values=["Disponible", "Asignado", "Dañado"],
                        state="readonly",
                        font=("Arial", 10),
                    )
                else:
                    e = Entry(f, font=("Arial", 10))

                e.pack(fill=X)
                self.entries_inventario[nombre_col] = e

            if self.frame_nota_especial:
                self.frame_nota_especial.pack_forget()
            if self.frame_cliente_especial:
                self.frame_cliente_especial.pack_forget()
            if self.frame_disponible_especial:
                self.frame_disponible_especial.pack_forget()
            if self.frame_lote_especial:
                self.frame_lote_especial.pack_forget()

            if tabla_actual == "modelos":
                if "estado_de_almacen" in self.entries_inventario:
                    self.entries_inventario["estado_de_almacen"].bind(
                        "<<ComboboxSelected>>", self.verificar_estado_especial
                    )
                if self.frame_lote_especial:
                    self.frame_lote_especial.pack(fill=X, pady=2)

        except Exception as e:
            print(f"Error al cambiar tabla y generar inputs: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

        self.cargar_datos()

    def verificar_estado_especial(self, event=None):
        """Muestra u oculta campos adicionales del formulario según el estado seleccionado (Dañado, Asignado, etc.)."""
        if "estado_de_almacen" not in self.entries_inventario:
            return
        estado = self.entries_inventario["estado_de_almacen"].get().strip().title()

        if self.frame_nota_especial:
            self.frame_nota_especial.pack_forget()
        if self.frame_cliente_especial:
            self.frame_cliente_especial.pack_forget()
        if self.frame_disponible_especial:
            self.frame_disponible_especial.pack_forget()

        if estado == "Dañado":
            if self.frame_nota_especial:
                self.frame_nota_especial.pack(fill=X, pady=2)
        elif estado == "Asignado":
            if self.frame_cliente_especial:
                self.frame_cliente_especial.pack(fill=X, pady=2)
        elif estado == "Disponible":
            if self.frame_disponible_especial:
                self.frame_disponible_especial.pack(fill=X, pady=2)

    @staticmethod
    def _indice_columna(columnas, nombre):
        """Devuelve el índice (sin distinguir mayúsculas) de una columna o None si no existe."""
        for i, col in enumerate(columnas):
            if str(col).lower() == nombre:
                return i
        return None

    @staticmethod
    def _nombre_columna_stock(columnas):
        """Busca el nombre real de la columna que almacena el stock."""
        candidatas = ("stock", "cantidad", "existencia", "inventory", "unidades")
        for col in columnas:
            if str(col).lower() in candidatas:
                return col
        return None

    def _calcular_tag(self, fila, todas, tabla_actual):
        """Determina la etiqueta de color de una fila según su estado y su stock."""
        tag = ""
        idx_estado = self._indice_columna(todas, "estado_de_almacen")
        if idx_estado is not None and idx_estado < len(fila):
            estado = fila[idx_estado]
            if estado == "Asignado":
                tag = "Asignado"
            elif estado == "Dañado":
                tag = "Dañado"

        if tabla_actual == "productos" and self.filtro_stock_bajo_activo:
            col_stock = self._nombre_columna_stock(todas)
            if col_stock is not None:
                idx_stock = todas.index(col_stock)
                try:
                    val_stock = float(fila[idx_stock]) if fila[idx_stock] is not None else 0.0
                    if val_stock <= self.cantidad_stock_limite:
                        tag = "stock_bajo"
                except (ValueError, TypeError):
                    pass
        return tag

    def _construir_condiciones(self, tabla_actual, cursor):
        """Construye las condiciones SQL de los filtros activos para la tabla indicada."""
        condiciones = []
        parametros = []

        if tabla_actual == "modelos":
            condiciones.append("(eliminado = 0 OR eliminado IS NULL)")
            if self.filtro_marca_activa:
                condiciones.append("marca = %s")
                parametros.append(self.filtro_marca_activa)
            if self.filtro_modelo_activo:
                col_modelo = getattr(self, "col_nombre_modelo_db", None)
                if not col_modelo:
                    cursor.execute("DESCRIBE modelos")
                    cols_modelo = [row[0] for row in cursor.fetchall()]
                    if "modelo" in cols_modelo:
                        col_modelo = "modelo"
                    elif "nombre" in cols_modelo:
                        col_modelo = "nombre"
                    else:
                        col_modelo = cols_modelo[1]
                    self.col_nombre_modelo_db = col_modelo
                condiciones.append(f"`{col_modelo}` = %s")
                parametros.append(self.filtro_modelo_activo)
            if self.filtro_lote_activo:
                condiciones.append("lote = %s")
                parametros.append(self.filtro_lote_activo)
            if self.filtro_estado_activo:
                condiciones.append("estado_de_almacen = %s")
                parametros.append(self.filtro_estado_activo)
            if self.filtro_tipo_activo and self.col_tipo_db:
                condiciones.append(f"`{self.col_tipo_db}` = %s")
                parametros.append(self.filtro_tipo_activo)
            if self.filtro_fecha_activo:
                cursor.execute("DESCRIBE modelos")
                cols_desc = [row[0] for row in cursor.fetchall()]
                col_fecha_encontrada = None
                for fc in ["fecha", "fecha_movimiento", "created_at", "fecha_ingreso"]:
                    if fc in cols_desc:
                        col_fecha_encontrada = fc
                        break
                if col_fecha_encontrada:
                    condiciones.append(f"`{col_fecha_encontrada}` LIKE %s")
                    parametros.append(f"%{self.filtro_fecha_activo}%")
        elif self.filtro_columna_activo and self.filtro_valor_activo:
            condiciones.append(f"`{self.filtro_columna_activo}` = %s")
            parametros.append(self.filtro_valor_activo)

        return condiciones, parametros

    def _configurar_columnas_tree(self, visibles):
        """Configura las columnas y los encabezados ordenables del Treeview principal."""
        self.tree["columns"] = visibles
        for col in visibles:
            self.tree.heading(col, text=col.upper(), command=lambda c=col: self.ordenar_columna(c, False))
            ancho = 90 if str(col).lower() == "modelos" else 120
            self.tree.column(col, width=ancho, anchor=W)

    def _insertar_fila_tree(self, fila, todas, visibles, indices, idx_id_real, numero_visual, tabla_actual):
        """Inserta una fila de la base de datos en el Treeview principal."""
        tag = self._calcular_tag(fila, todas, tabla_actual)
        id_real = fila[idx_id_real] if idx_id_real is not None and idx_id_real < len(fila) else numero_visual

        fila_lista = list(fila)
        if idx_id_real is not None and idx_id_real < len(fila_lista):
            fila_lista[idx_id_real] = numero_visual  # ID visual secuencial

        fila_filtrada = tuple(fila_lista[i] for i in indices)
        self.tree.insert("", END, iid=str(id_real), values=fila_filtrada, tags=(tag,))

    def _agregar_contador_modelos_marcas(self, cursor, filas, todas, visibles, indices):
        """Agrega a la tabla 'marcas' una columna virtual con la cantidad de modelos activos por marca."""
        if "modelos" in [str(c).lower() for c in visibles]:
            return filas, todas, visibles, indices

        cursor.execute(
            "SELECT UPPER(REPLACE(REPLACE(TRIM(marca), ' ', ''), '-', '')) AS clave, COUNT(*) "
            "FROM modelos WHERE (eliminado = 0 OR eliminado IS NULL) GROUP BY clave"
        )
        conteos = {clave: total for clave, total in cursor.fetchall() if clave}

        idx_nombre = self._indice_columna(todas, "nombre")
        filas_con_conteo = []
        for fila in filas:
            fila_lista = list(fila)
            clave = ""
            if (
                idx_nombre is not None
                and idx_nombre < len(fila_lista)
                and fila_lista[idx_nombre] is not None
            ):
                clave = (
                    "".join(str(fila_lista[idx_nombre]).split())
                    .replace("-", "")
                    .upper()
                )
            fila_lista.append(conteos.get(clave, 0))
            filas_con_conteo.append(tuple(fila_lista))

        todas = list(todas) + ["modelos"]
        visibles = list(visibles) + ["modelos"]
        indices = list(indices) + [len(todas) - 1]
        return filas_con_conteo, todas, visibles, indices

    def cargar_datos(self):
        """Consulta la base de datos aplicando filtros activos y llena la tabla visual (Treeview)."""
        for i in self.tree.get_children():
            self.tree.delete(i)

        tabla_actual = self.combo_tablas.get()
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            condiciones, parametros = self._construir_condiciones(tabla_actual, cursor)
            query = f"SELECT * FROM {tabla_actual}"
            if condiciones:
                query += " WHERE " + " AND ".join(condiciones)

            cursor.execute(query, tuple(parametros) if parametros else None)
            filas = cursor.fetchall()

            todas, visibles, indices, idx_id_real = self._obtener_columnas_visibles(cursor, tabla_actual)
            if tabla_actual == "marcas":
                filas, todas, visibles, indices = self._agregar_contador_modelos_marcas(
                    cursor, filas, todas, visibles, indices
                )
            self._configurar_columnas_tree(visibles)

            for idx, fila in enumerate(filas):
                self._insertar_fila_tree(
                    fila, todas, visibles, indices, idx_id_real, idx + 1, tabla_actual
                )

            if tabla_actual == "modelos" and self.label_contador:
                self.label_contador.config(text=f"Total: {len(filas)}")

            if tabla_actual == "modelos" and self.combo_marca_filtro and self.combo_marca_filtro.winfo_exists():
                self.cargar_opciones_filtro_modelos()

        except Exception as e:
            print(f"Error al cargar datos en tabla {tabla_actual}: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def filtrar_datos(self, event=None):
        """Filtra en tiempo real la tabla aplicando los filtros activos y el texto de búsqueda."""
        termino = self.entry_buscar.get().strip().lower()
        tabla_actual = self.combo_tablas.get()

        for i in self.tree.get_children():
            self.tree.delete(i)

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            # Se respetan los filtros avanzados activos, igual que en cargar_datos()
            condiciones, parametros = self._construir_condiciones(tabla_actual, cursor)
            query = f"SELECT * FROM {tabla_actual}"
            if condiciones:
                query += " WHERE " + " AND ".join(condiciones)

            cursor.execute(query, tuple(parametros) if parametros else None)
            filas = cursor.fetchall()

            todas, visibles, indices, idx_id_real = self._obtener_columnas_visibles(cursor, tabla_actual)
            if tabla_actual == "marcas":
                filas, todas, visibles, indices = self._agregar_contador_modelos_marcas(
                    cursor, filas, todas, visibles, indices
                )
            self._configurar_columnas_tree(visibles)

            contador = 0
            for fila in filas:
                texto_fila = " ".join(str(val) for val in fila if val is not None).lower()
                if termino and termino not in texto_fila:
                    continue
                contador += 1
                self._insertar_fila_tree(
                    fila, todas, visibles, indices, idx_id_real, contador, tabla_actual
                )

            if tabla_actual == "modelos" and self.label_contador:
                self.label_contador.config(text=f"Total: {contador}")

        except Exception as e:
            print(f"Error al filtrar datos: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def limpiar_busqueda(self):
        """Limpia el campo de búsqueda rápida y recarga la tabla completa."""
        if hasattr(self, "entry_buscar"):
            self.entry_buscar.delete(0, END)
        self.cargar_datos()

    def seleccionar_fila(self, event):
        """Rellena automáticamente el formulario con los datos de la fila seleccionada en la tabla."""
        seleccion = self.tree.selection()
        if not seleccion:
            return
        item = self.tree.item(seleccion)
        valores = item["values"]
        tabla_actual = self.combo_tablas.get()

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            _, columnas_visibles, _, _ = self._obtener_columnas_visibles(cursor, tabla_actual)
            cursor.execute(f"DESCRIBE {tabla_actual}")
            todas_cols = [row[0] for row in cursor.fetchall()]

            col_val_map = {col: valores[i] for i, col in enumerate(columnas_visibles)}
            for col, widget in self.entries_inventario.items():
                if col in col_val_map:
                    val = str(col_val_map[col]) if col_val_map[col] is not None else ""
                    if isinstance(widget, ttk.Combobox):
                        widget.set(val)
                    else:
                        widget.delete(0, END)
                        widget.insert(0, val)

            if tabla_actual == "modelos":
                idx_map = {col: i for i, col in enumerate(todas_cols)}
                cursor.execute("SELECT * FROM modelos WHERE id = %s", (seleccion[0],))
                fila_db = cursor.fetchone()

                if fila_db:
                    if "nota_dano" in idx_map and self.entry_nota_especial:
                        self.entry_nota_especial.delete(0, END)
                        val = fila_db[idx_map["nota_dano"]]
                        if val:
                            self.entry_nota_especial.insert(0, str(val))

                    if "nota_disponible" in idx_map and self.entry_disponible_especial:
                        self.entry_disponible_especial.delete(0, END)
                        val = fila_db[idx_map["nota_disponible"]]
                        if val:
                            self.entry_disponible_especial.insert(0, str(val))

                    if "lote" in idx_map and self.entry_lote_especial:
                        self.entry_lote_especial.delete(0, END)
                        val = fila_db[idx_map["lote"]]
                        if val:
                            self.entry_lote_especial.insert(0, str(val))

                    if "nota_asignado" in idx_map and self.entry_cliente_especial:
                        self.entry_cliente_especial.delete(0, END)
                        val = fila_db[idx_map["nota_asignado"]]
                        if val:
                            self.entry_cliente_especial.insert(0, str(val))

            self.verificar_estado_especial()
            self._marcar_campos_invalidos([])
        except Exception as e:
            print(f"Error al seleccionar fila: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def mostrar_ficha_detallada(self, event):
        """Muestra todos los campos del registro al hacer doble clic en una fila."""
        id_registro = self.tree.identify_row(event.y)
        if not id_registro:
            return

        self.tree.selection_set(id_registro)
        self.tree.focus(id_registro)
        tabla_actual = self.combo_tablas.get()
        if tabla_actual not in {"marcas", "modelos", "productos", "proveedores"}:
            messagebox.showerror("Error", "La tabla seleccionada no es válida.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"DESCRIBE `{tabla_actual}`")
            columnas = [fila[0] for fila in cursor.fetchall()]
            cursor.execute(
                f"SELECT * FROM `{tabla_actual}` WHERE `id` = %s", (id_registro,)
            )
            registro = cursor.fetchone()
            if not registro:
                messagebox.showwarning(
                    "Registro no encontrado",
                    "El registro seleccionado ya no existe en la base de datos.",
                )
                return
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la ficha:\n{e}")
            return
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

        ventana = Toplevel(self.root)
        ventana.title(f"Ficha detallada - {tabla_actual.capitalize()} #{id_registro}")
        ventana.geometry("560x500")
        self.centrar_ventana(ventana, 560, 500)
        ventana.transient(self.root)
        ventana.grab_set()

        contenedor = Frame(ventana, padx=12, pady=12)
        contenedor.pack(fill=BOTH, expand=True)
        Label(
            contenedor,
            text=f"DETALLE DEL REGISTRO #{id_registro}",
            font=("Arial", 12, "bold"),
        ).pack(fill=X, pady=(0, 10))
        marco_lista = Frame(contenedor)
        marco_lista.pack(fill=BOTH, expand=True)
        lienzo = Canvas(marco_lista, highlightthickness=0)
        barra = ttk.Scrollbar(marco_lista, orient=VERTICAL, command=lienzo.yview)
        marco_campos = Frame(lienzo)
        marco_campos.bind(
            "<Configure>",
            lambda evento: lienzo.configure(scrollregion=lienzo.bbox("all")),
        )
        lienzo.create_window((0, 0), window=marco_campos, anchor="nw")
        lienzo.configure(yscrollcommand=barra.set)
        lienzo.pack(side=LEFT, fill=BOTH, expand=True)
        barra.pack(side=RIGHT, fill=Y)

        for indice, columna in enumerate(columnas):
            valor = registro[indice] if indice < len(registro) else None
            fila = Frame(marco_campos, padx=5, pady=5)
            fila.pack(fill=X, expand=True)
            Label(
                fila,
                text=f"{columna.capitalize()}:",
                font=("Arial", 9, "bold"),
                width=18,
                anchor="nw",
            ).pack(side=LEFT, anchor="nw")
            Label(
                fila,
                text="—" if valor is None or str(valor) == "" else str(valor),
                font=("Arial", 9),
                justify=LEFT,
                anchor="nw",
                wraplength=390,
            ).pack(side=LEFT, fill=X, expand=True, anchor="nw")
        Button(contenedor, text="Cerrar", command=ventana.destroy).pack(
            fill=X, pady=(10, 0)
        )

    # ------------------------------------------------------------------
    # Validación estricta de campos numéricos
    # ------------------------------------------------------------------
    RANGOS_ENTEROS = {
        "tinyint": (-128, 127),
        "smallint": (-32768, 32767),
        "mediumint": (-8388608, 8388607),
        "int": (-2147483648, 2147483647),
        "integer": (-2147483648, 2147483647),
        "bigint": (-9223372036854775808, 9223372036854775807),
    }
    RANGOS_ENTEROS_SIN_SIGNO = {
        "tinyint": (0, 255),
        "smallint": (0, 65535),
        "mediumint": (0, 16777215),
        "int": (0, 4294967295),
        "integer": (0, 4294967295),
        "bigint": (0, 18446744073709551615),
    }

    @classmethod
    def _regla_numerica(cls, tipo_sql):
        """Interpreta el tipo SQL de una columna y devuelve su regla de validación."""
        tipo = str(tipo_sql).lower().strip()
        if not tipo:
            return None

        sin_signo = "unsigned" in tipo
        tipo = tipo.replace("unsigned", " ").replace("zerofill", " ").strip()

        base = re.match(r"([a-z]+)", tipo)
        if not base:
            return None
        base = base.group(1)

        if base in cls.RANGOS_ENTEROS:
            if sin_signo:
                minimo, maximo = cls.RANGOS_ENTEROS_SIN_SIGNO[base]
            else:
                minimo, maximo = cls.RANGOS_ENTEROS[base]
            return {"clase": "entero", "min": minimo, "max": maximo}

        if base in ("decimal", "numeric"):
            coincidencia = re.search(r"\(\s*(\d+)\s*(?:,\s*(\d+)\s*)?\)", tipo)
            precision = int(coincidencia.group(1)) if coincidencia else 10
            escala = int(coincidencia.group(2)) if coincidencia and coincidencia.group(2) else 0
            return {
                "clase": "decimal",
                "precision": precision,
                "escala": escala,
                "sin_signo": sin_signo,
            }

        if base in ("float", "double", "real"):
            return {"clase": "flotante", "sin_signo": sin_signo}

        if base == "bit":
            return {"clase": "bit"}

        return None

    def validar_campos_numericos(self, datos):
        """Valida y normaliza los valores numéricos antes de enviarlos a MySQL.

        Devuelve una tupla (datos_normalizados, errores, columnas_invalidas).
        No abre conexión ni modifica la base de datos.
        """
        datos_normalizados = dict(datos)
        errores = []
        columnas_invalidas = []

        for columna, widget in self.entries_inventario.items():
            if isinstance(widget, ttk.Combobox):
                continue

            metadatos = self.meta_columnas.get(columna, {})
            regla = self._regla_numerica(metadatos.get("tipo", ""))
            if not regla:
                continue

            valor = datos.get(columna)
            valor_texto = "" if valor is None else str(valor).strip()

            if valor_texto == "":
                if not metadatos.get("nulo", True) and metadatos.get("default") is None:
                    errores.append(
                        f"• {columna}: es un campo obligatorio y no puede quedar vacío."
                    )
                    columnas_invalidas.append(columna)
                continue

            mensaje_error = None

            if regla["clase"] == "entero":
                if not re.fullmatch(r"[+-]?\d+", valor_texto):
                    mensaje_error = "debe ser un número entero (sin decimales)"
                else:
                    numero = int(valor_texto)
                    if numero < regla["min"] or numero > regla["max"]:
                        mensaje_error = (
                            f"está fuera de rango (permitido: {regla['min']} a {regla['max']})"
                        )
                    else:
                        datos_normalizados[columna] = numero

            elif regla["clase"] == "decimal":
                texto = valor_texto.replace(",", ".")
                if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", texto):
                    mensaje_error = "debe ser un número decimal válido (ejemplo: 1250.50)"
                else:
                    parte_entera, _, parte_decimal = texto.lstrip("+-").partition(".")
                    enteros_permitidos = regla["precision"] - regla["escala"]
                    if regla.get("sin_signo") and texto.startswith("-"):
                        mensaje_error = "no admite valores negativos"
                    elif len(parte_entera.lstrip("0")) > enteros_permitidos:
                        mensaje_error = (
                            f"admite máximo {enteros_permitidos} dígitos enteros"
                        )
                    elif len(parte_decimal.rstrip("0")) > regla["escala"]:
                        mensaje_error = f"admite máximo {regla['escala']} decimales"
                    else:
                        signo = "-" if texto.startswith("-") else ""
                        normalizado = signo + parte_entera
                        if parte_decimal:
                            normalizado += "." + parte_decimal
                        datos_normalizados[columna] = normalizado

            elif regla["clase"] == "flotante":
                texto = valor_texto.replace(",", ".")
                if not re.fullmatch(
                    r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", texto
                ):
                    mensaje_error = "debe ser un número válido (entero o con decimales)"
                elif regla.get("sin_signo") and texto.startswith("-"):
                    mensaje_error = "no admite valores negativos"
                else:
                    datos_normalizados[columna] = texto

            elif regla["clase"] == "bit":
                if not re.fullmatch(r"[01]+", valor_texto):
                    mensaje_error = "solo admite ceros y unos (formato binario)"
                else:
                    datos_normalizados[columna] = valor_texto

            if mensaje_error:
                errores.append(f"• {columna}: {mensaje_error}.")
                columnas_invalidas.append(columna)

        return datos_normalizados, errores, columnas_invalidas

    def _marcar_campos_invalidos(self, columnas_invalidas):
        """Resalta en rojo los campos con error y restaura el color del resto."""
        for columna, widget in self.entries_inventario.items():
            if isinstance(widget, ttk.Combobox):
                continue
            try:
                widget.configure(
                    bg="#ffe0e0" if columna in columnas_invalidas else "white"
                )
            except Exception:
                pass

    def _enfocar_campo(self, columna):
        """Coloca el cursor y selecciona el contenido del primer campo inválido."""
        widget = self.entries_inventario.get(columna)
        if widget is None:
            return
        try:
            widget.focus_set()
            widget.select_range(0, END)
        except Exception:
            pass

    def agregar_registro(self):
        """Inserta un nuevo registro en la tabla activa de la base de datos con los datos del formulario."""
        tabla_actual = self.combo_tablas.get()
        datos = {}
        for col, widget in self.entries_inventario.items():
            val = widget.get().strip()
            datos[col] = val if val != "" else None

        if tabla_actual == "modelos":
            if self.entry_nota_especial:
                val_nota = self.entry_nota_especial.get().strip()
                datos["nota_dano"] = val_nota if val_nota != "" else None
            if self.entry_disponible_especial:
                val_disp = self.entry_disponible_especial.get().strip()
                datos["nota_disponible"] = val_disp if val_disp != "" else None
            if self.entry_lote_especial:
                val_lote = self.entry_lote_especial.get().strip()
                datos["lote"] = val_lote if val_lote != "" else None
            if self.entry_cliente_especial:
                val_asignado = self.entry_cliente_especial.get().strip()
                datos["nota_asignado"] = val_asignado if val_asignado != "" else None

        # Validación de campos en blanco: todo el formulario debe estar completo
        errores_blanco, campos_blanco = self._validar_campos_en_blanco(tabla_actual, datos)
        if errores_blanco:
            self._marcar_campos_invalidos(campos_blanco)
            messagebox.showwarning(
                "Campos incompletos",
                "No se guardó el registro: hay campos en blanco. "
                "Complete todos los campos del formulario:\n\n" + "\n".join(errores_blanco),
            )
            self._enfocar_campo_vacio(campos_blanco)
            return

        # Validación estricta de tipos numéricos antes de tocar la base de datos
        datos, errores, columnas_invalidas = self.validar_campos_numericos(datos)
        self._marcar_campos_invalidos(columnas_invalidas)
        if errores:
            messagebox.showwarning(
                "Datos numéricos inválidos",
                "Corrija los siguientes campos antes de guardar:\n\n"
                + "\n".join(errores),
            )
            self._enfocar_campo(columnas_invalidas[0])
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            # Bloqueo de registros idénticos en la misma tabla
            id_existente = self._existe_registro_igual(tabla_actual, datos, cursor)
            if id_existente is not None:
                messagebox.showwarning(
                    "Registro duplicado",
                    f"Ya existe un registro idéntico en la tabla '{tabla_actual}' "
                    f"(ID: {id_existente}). No se guardó ningún dato nuevo.",
                )
                return

            cols = list(datos.keys())
            vals = list(datos.values())
            placeholders = ", ".join(["%s"] * len(vals))
            cols_sql = ", ".join([f"`{c}`" for c in cols])

            sql = f"INSERT INTO {tabla_actual} ({cols_sql}) VALUES ({placeholders})"
            cursor.execute(sql, tuple(vals))
            conexion.commit()

            self.registrar_log(f"Agregó un nuevo registro en la tabla '{tabla_actual}'")
            messagebox.showinfo("Éxito", "Registro agregado correctamente.")
            self.limpiar_campos()

            self.quitar_filtro_avanzado()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo agregar el registro:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def modificar_registro(self):
        """Actualiza en la base de datos el registro seleccionado actualmente en la tabla."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un registro de la tabla.")
            return

        tabla_actual = self.combo_tablas.get()
        id_registro = seleccion[0]

        datos = {}
        for col, widget in self.entries_inventario.items():
            val = widget.get().strip()
            datos[col] = val if val != "" else None

        if tabla_actual == "modelos":
            if self.entry_nota_especial:
                val_nota = self.entry_nota_especial.get().strip()
                datos["nota_dano"] = val_nota if val_nota != "" else None
            if self.entry_disponible_especial:
                val_disp = self.entry_disponible_especial.get().strip()
                datos["nota_disponible"] = val_disp if val_disp != "" else None
            if self.entry_lote_especial:
                val_lote = self.entry_lote_especial.get().strip()
                datos["lote"] = val_lote if val_lote != "" else None
            if self.entry_cliente_especial:
                val_asignado = self.entry_cliente_especial.get().strip()
                datos["nota_asignado"] = val_asignado if val_asignado != "" else None

        # Validación de campos en blanco: todo el formulario debe estar completo
        errores_blanco, campos_blanco = self._validar_campos_en_blanco(tabla_actual, datos)
        if errores_blanco:
            self._marcar_campos_invalidos(campos_blanco)
            messagebox.showwarning(
                "Campos incompletos",
                "No se guardó el registro: hay campos en blanco. "
                "Complete todos los campos del formulario:\n\n" + "\n".join(errores_blanco),
            )
            self._enfocar_campo_vacio(campos_blanco)
            return

        # Validación estricta de tipos numéricos antes de tocar la base de datos
        datos, errores, columnas_invalidas = self.validar_campos_numericos(datos)
        self._marcar_campos_invalidos(columnas_invalidas)
        if errores:
            messagebox.showwarning(
                "Datos numéricos inválidos",
                "Corrija los siguientes campos antes de guardar:\n\n"
                + "\n".join(errores),
            )
            self._enfocar_campo(columnas_invalidas[0])
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            # Bloqueo si la edición produciría una fila idéntica a otra existente
            id_existente = self._existe_registro_igual(
                tabla_actual, datos, cursor, id_excluir=id_registro
            )
            if id_existente is not None:
                messagebox.showwarning(
                    "Registro duplicado",
                    f"Ya existe otro registro idéntico en la tabla '{tabla_actual}' "
                    f"(ID: {id_existente}). Modifique algún dato distintivo antes de guardar.",
                )
                return

            set_sql = ", ".join([f"`{c}` = %s" for c in datos.keys()])
            vals = list(datos.values())
            vals.append(id_registro)

            sql = f"UPDATE {tabla_actual} SET {set_sql} WHERE id = %s"
            cursor.execute(sql, tuple(vals))
            conexion.commit()

            self.registrar_log(f"Modificó el registro ID {id_registro} en '{tabla_actual}'")
            messagebox.showinfo("Éxito", "Registro modificado correctamente.")
            self.limpiar_campos()

            self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def duplicar_registro(self):
        """Carga los datos del registro seleccionado para crear una copia modificable."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning(
                "Advertencia", "Seleccione un registro de la tabla para duplicarlo."
            )
            return

        self.seleccionar_fila(None)
        self.tree.selection_remove(seleccion)
        tabla_actual = self.combo_tablas.get()
        messagebox.showinfo(
            "Registro cargado para duplicar",
            "Se cargaron los datos del registro en el formulario.\n\n"
            "Modifique los datos distintivos y presione 'Agregar Nuevo' "
            f"para guardar la copia en '{tabla_actual}'.",
        )

    def _obtener_datos_confirmacion(self, tabla, id_registro):
        """Obtiene el nombre descriptivo y datos de contexto del registro a eliminar (solo lectura).

        Devuelve (consulta_correcta, nombre, detalles). Si el registro no existe,
        consulta_correcta es True y nombre es None.
        """
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"DESCRIBE `{tabla}`")
            columnas = [fila[0] for fila in cursor.fetchall()]
            cursor.execute(f"SELECT * FROM `{tabla}` WHERE `id` = %s", (id_registro,))
            registro = cursor.fetchone()
            if not registro:
                return True, None, []

            indices = {col.lower(): i for i, col in enumerate(columnas)}

            nombre = None
            for candidata in (
                "nombre",
                "producto",
                "descripcion",
                "item",
                "articulo",
                "modelo",
                "marca",
                "empresa",
                "razon_social",
            ):
                indice = indices.get(candidata)
                if indice is not None and registro[indice] not in (None, ""):
                    nombre = str(registro[indice])
                    break
            if nombre is None:
                nombre = f"Registro #{id_registro} (sin nombre descriptivo)"

            detalles = []
            etiquetas_contexto = {
                "stock": "Stock",
                "estado_de_almacen": "Estado de almacén",
                "lote": "Lote",
                "contacto": "Contacto",
                "telefono": "Teléfono",
            }
            for etiqueta in ("stock", "estado_de_almacen", "lote", "contacto", "telefono"):
                indice = indices.get(etiqueta)
                if indice is not None and registro[indice] not in (None, ""):
                    detalles.append(
                        (
                            etiquetas_contexto.get(etiqueta, etiqueta.capitalize()),
                            registro[indice],
                        )
                    )
            return True, nombre, detalles[:3]
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar el registro:\n{e}")
            return False, None, []
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def _confirmar_eliminacion(self, tabla, id_registro, nombre, detalles):
        """Muestra una confirmación reforzada con los datos del registro y solicita motivo si es un modelo."""
        alto_ventana = 510 if tabla == "modelos" else 440
        ventana = Toplevel(self.root)
        ventana.title("Confirmar eliminación")
        ventana.geometry(f"500x{alto_ventana}")
        self.centrar_ventana(ventana, 500, alto_ventana)
        ventana.transient(self.root)
        ventana.resizable(False, False)
        ventana.grab_set()

        confirmado = {"valor": False, "motivo": ""}

        frame = Frame(ventana, padx=20, pady=15, bg="#ffffff")
        frame.pack(fill=BOTH, expand=True)

        Label(
            frame,
            text="⚠ CONFIRMAR ELIMINACIÓN",
            font=("Arial", 13, "bold"),
            bg="#ffffff",
            fg="#dc3545",
        ).pack(pady=(0, 6))

        texto_accion = (
            "Está a punto de retirar este modelo del inventario activo:"
            if tabla == "modelos"
            else "Está a punto de eliminar definitivamente el siguiente registro:"
        )
        Label(
            frame,
            text=texto_accion,
            font=("Arial", 10),
            bg="#ffffff",
            anchor="w",
        ).pack(fill=X)

        marco_datos = Frame(frame, bg="#f8d7da", padx=12, pady=8)
        marco_datos.pack(fill=X, pady=8)

        Label(
            marco_datos,
            text=f"Tabla: {tabla.capitalize()}",
            font=("Arial", 9, "bold"),
            bg="#f8d7da",
            fg="#721c24",
            anchor="w",
        ).pack(fill=X)
        Label(
            marco_datos,
            text=f"ID: {id_registro}",
            font=("Arial", 9, "bold"),
            bg="#f8d7da",
            fg="#721c24",
            anchor="w",
        ).pack(fill=X)
        Label(
            marco_datos,
            text="Artículo / Modelo:",
            font=("Arial", 9, "bold"),
            bg="#f8d7da",
            fg="#721c24",
            anchor="w",
        ).pack(fill=X, pady=(4, 0))
        Label(
            marco_datos,
            text=nombre,
            font=("Arial", 11, "bold"),
            bg="#f8d7da",
            fg="#721c24",
            anchor="w",
            justify=LEFT,
            wraplength=440,
        ).pack(fill=X, pady=(2, 4))

        for etiqueta, valor in detalles:
            Label(
                marco_datos,
                text=f"{etiqueta}: {valor}",
                font=("Arial", 9),
                bg="#f8d7da",
                fg="#721c24",
                anchor="w",
                justify=LEFT,
                wraplength=440,
            ).pack(fill=X)

        entry_motivo = None
        if tabla == "modelos":
            frame_motivo = Frame(frame, bg="#ffffff")
            frame_motivo.pack(fill=X, pady=(4, 8))
            Label(
                frame_motivo,
                text="Nota con el motivo de eliminación (Obligatorio):",
                font=("Arial", 9, "bold"),
                bg="#ffffff",
                fg="#333333",
                anchor="w",
            ).pack(fill=X)
            entry_motivo = Entry(frame_motivo, font=("Arial", 10))
            entry_motivo.pack(fill=X, pady=(2, 0))
            entry_motivo.focus_set()

        variable_confirmar = BooleanVar(value=False)

        def actualizar_boton(*args):
            motivo_texto = entry_motivo.get().strip() if entry_motivo else ""
            motivo_valido = True
            if tabla == "modelos":
                motivo_valido = len(motivo_texto) > 0
            boton_eliminar.config(
                state=NORMAL if (variable_confirmar.get() and motivo_valido) else DISABLED
            )

        if entry_motivo:
            entry_motivo.bind("<KeyRelease>", actualizar_boton)

        Checkbutton(
            frame,
            text="Confirmo que deseo eliminar este registro",
            variable=variable_confirmar,
            command=actualizar_boton,
            bg="#ffffff",
            anchor="w",
        ).pack(fill=X, pady=(4, 10))

        marco_botones = Frame(frame, bg="#ffffff")
        marco_botones.pack(fill=X, side=BOTTOM)

        texto_btn = "Eliminar modelo" if tabla == "modelos" else "Eliminar definitivamente"
        boton_eliminar = Button(
            marco_botones,
            text=texto_btn,
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            state=DISABLED,
            command=lambda: (
                confirmado.update(
                    valor=True,
                    motivo=entry_motivo.get().strip() if entry_motivo else "",
                ),
                ventana.destroy(),
            ),
        )
        boton_eliminar.pack(side=RIGHT, expand=True, fill=X, padx=(5, 0))

        Button(
            marco_botones,
            text="Cancelar",
            font=("Arial", 10),
            command=ventana.destroy,
        ).pack(side=LEFT, expand=True, fill=X, padx=(0, 5))

        ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)
        ventana.bind("<Escape>", lambda evento: ventana.destroy())
        self.root.wait_window(ventana)
        return confirmado["valor"], confirmado["motivo"]

    def eliminar_registro(self):
        """Elimina o da de baja el registro seleccionado tras confirmación y solicitud de motivo."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un registro de la tabla.")
            return

        tabla_actual = self.combo_tablas.get()
        tablas_permitidas = {"marcas", "modelos", "productos", "proveedores"}
        if tabla_actual not in tablas_permitidas:
            messagebox.showerror(
                "Error", "La tabla seleccionada no es válida para eliminar registros."
            )
            return

        id_registro = seleccion[0]

        consulta_ok, nombre, detalles = self._obtener_datos_confirmacion(
            tabla_actual, id_registro
        )
        if not consulta_ok:
            return
        if nombre is None:
            messagebox.showwarning(
                "Registro no encontrado",
                "El registro seleccionado ya no existe en la base de datos.",
            )
            self.cargar_datos()
            return

        confirmado, motivo = self._confirmar_eliminacion(
            tabla_actual, id_registro, nombre, detalles
        )
        if not confirmado:
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()

            if tabla_actual == "modelos":
                # Borrado lógico: se marca eliminado, se guarda la nota/motivo
                # y el estado cambia automáticamente a "Dañado"
                cursor.execute(
                    "UPDATE modelos SET eliminado = 1, motivo_eliminacion = %s, "
                    "estado_de_almacen = 'Dañado' WHERE id = %s",
                    (motivo, id_registro),
                )
                conexion.commit()

                self.registrar_log(
                    f"Eliminó el modelo ID {id_registro} ('{nombre}'). Motivo: {motivo}"
                )
                messagebox.showinfo(
                    "Modelo Eliminado",
                    f"El modelo '{nombre}' ha sido retirado del inventario activo y archivado.\n"
                    f"El administrador puede visualizarlo en la pestaña 'Modelos Eliminados'."
                )
            else:
                # Borrado físico para las demás tablas
                cursor.execute(f"DELETE FROM {tabla_actual} WHERE id = %s", (id_registro,))
                conexion.commit()

                self.registrar_log(
                    f"Eliminó el registro ID {id_registro} ('{nombre}') de '{tabla_actual}'"
                )
                messagebox.showinfo("Éxito", "Registro eliminado correctamente.")

            self.limpiar_campos()
            self.cargar_datos()
        except Exception as e:
            if getattr(e, "errno", None) == 1451 or "foreign key constraint" in str(e).lower():
                messagebox.showerror(
                    "No se puede eliminar",
                    "El registro está relacionado con otros datos del sistema.\n"
                    "Elimine o reasigne primero esos registros relacionados.",
                )
            else:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def limpiar_campos(self):
        """Limpia todos los campos de texto y combobox del formulario de inventario."""
        for widget in self.entries_inventario.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, END)
        if self.entry_nota_especial:
            self.entry_nota_especial.delete(0, END)
        if self.entry_cliente_especial:
            self.entry_cliente_especial.delete(0, END)
        if self.entry_disponible_especial:
            self.entry_disponible_especial.delete(0, END)
        if self.entry_lote_especial:
            self.entry_lote_especial.delete(0, END)
        self._marcar_campos_invalidos([])
        self.verificar_estado_especial()

    def cargar_modelos_eliminados(self):
        """Carga y muestra los modelos que han sido eliminados lógicamente (eliminado = 1)."""
        for i in self.tree_eliminados.get_children():
            self.tree_eliminados.delete(i)
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute("DESCRIBE modelos")
            cols_db = [r[0] for r in cursor.fetchall()]

            if "eliminado" not in cols_db:
                return

            cols_deseadas = ["id", "marca", "modelo", "estado_de_almacen", "lote", "motivo_eliminacion"]
            cols_existentes = [c for c in cols_deseadas if c in cols_db]

            titulos = {
                "id": "ID",
                "marca": "MARCA",
                "modelo": "MODELO",
                "estado_de_almacen": "ESTADO",
                "lote": "LOTE",
                "motivo_eliminacion": "MOTIVO DE ELIMINACIÓN",
            }
            encabezados = [titulos.get(c, c.upper()) for c in cols_existentes]
            self.tree_eliminados["columns"] = encabezados
            for col, nom_col in zip(encabezados, cols_existentes):
                self.tree_eliminados.heading(col, text=col)
                if nom_col == "motivo_eliminacion":
                    self.tree_eliminados.column(col, width=320, anchor=W)
                else:
                    self.tree_eliminados.column(col, width=120, anchor=W)

            cols_sql = ", ".join([f"`{c}`" for c in cols_existentes])
            cursor.execute(f"SELECT {cols_sql} FROM modelos WHERE eliminado = 1 ORDER BY id DESC")
            filas = cursor.fetchall()

            # Índice de la columna de estado para aplicar el color rojo de "Dañado"
            idx_estado = None
            if "estado_de_almacen" in cols_existentes:
                idx_estado = cols_existentes.index("estado_de_almacen")

            for idx, fila in enumerate(filas):
                id_real = fila[0]
                etiquetas = ()
                if (
                    idx_estado is not None
                    and idx_estado < len(fila)
                    and str(fila[idx_estado]).strip().lower() == "dañado"
                ):
                    etiquetas = ("Dañado",)
                self.tree_eliminados.insert(
                    "", END, iid=str(id_real), values=fila, tags=etiquetas
                )
        except Exception as e:
            print(f"Error al cargar modelos eliminados: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def exportar_eliminados_csv(self):
        """Exporta a CSV compatible con Excel los modelos eliminados visibles en la tabla."""
        columnas = list(self.tree_eliminados["columns"]) if self.tree_eliminados else []
        filas = self.tree_eliminados.get_children("") if self.tree_eliminados else ()
        if not columnas or not filas:
            messagebox.showwarning(
                "Sin datos",
                "No hay modelos eliminados para exportar. Pulse 'Actualizar Lista' primero.",
            )
            return

        nombre_sugerido = f"modelos_eliminados_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        ruta_archivo = filedialog.asksaveasfilename(
            title="Guardar exportación de modelos eliminados",
            defaultextension=".csv",
            initialfile=nombre_sugerido,
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
        )
        if not ruta_archivo:
            return

        try:
            # utf-8-sig agrega el BOM que Excel necesita para mostrar bien los acentos
            with open(ruta_archivo, "w", newline="", encoding="utf-8-sig") as archivo:
                escritor = csv.writer(archivo, delimiter=";")
                escritor.writerow([str(columna) for columna in columnas])
                for item in filas:
                    valores = self.tree_eliminados.item(item, "values")
                    escritor.writerow(
                        ["" if valor is None else str(valor) for valor in valores]
                    )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo CSV:\n{e}")
            return

        self.registrar_log(
            f"Exportó los modelos eliminados a CSV ({len(filas)} registros): {ruta_archivo}"
        )
        messagebox.showinfo(
            "Exportación completada",
            f"Se exportaron {len(filas)} modelos eliminados a:\n{ruta_archivo}",
        )

    ESTADOS_RESTAURACION = ("Disponible", "Asignado", "Dañado")

    def _pedir_estado_restauracion(self, id_registro, estado_actual):
        """Muestra un diálogo modal para elegir el estado del modelo al restaurarlo."""
        estados = self.ESTADOS_RESTAURACION
        if estado_actual not in estados:
            estado_actual = "Dañado"

        resultado = {"estado": None}
        cerrado = {"valor": False}
        dialogo = Toplevel(self.root)
        dialogo.title("Restaurar modelo")
        dialogo.configure(bg="#f4f6f8")
        dialogo.resizable(False, False)
        dialogo.transient(self.root)

        frame = Frame(dialogo, bg="#f4f6f8", padx=20, pady=16)
        frame.pack(fill=BOTH, expand=True)

        Label(
            frame,
            text=f"Modelo ID #{id_registro}",
            font=("Arial", 12, "bold"),
            bg="#f4f6f8",
            fg="#0b4f8a",
        ).pack(anchor=W)

        Label(
            frame,
            text="Seleccione el estado que tendrá el modelo al restaurarlo:",
            font=("Arial", 10),
            bg="#f4f6f8",
            fg="#334155",
            wraplength=360,
            justify=LEFT,
        ).pack(anchor=W, pady=(4, 10))

        variable_estado = StringVar(value=estado_actual)
        for estado in estados:
            Radiobutton(
                frame,
                text=estado,
                variable=variable_estado,
                value=estado,
                font=("Arial", 10),
                bg="#f4f6f8",
                activebackground="#f4f6f8",
            ).pack(anchor=W, pady=1)

        Label(
            frame,
            text=(
                "Si elige 'Asignado', complete los Datos del Asignado después de restaurar.\n"
                "Si elige 'Dañado', registre el motivo del daño en el inventario."
            ),
            font=("Arial", 9),
            bg="#f4f6f8",
            fg="#856404",
            wraplength=360,
            justify=LEFT,
        ).pack(anchor=W, pady=(10, 0))

        botones = Frame(frame, bg="#f4f6f8")
        botones.pack(fill=X, pady=(14, 0))

        def confirmar(event=None):
            if cerrado["valor"]:
                return
            cerrado["valor"] = True
            resultado["estado"] = variable_estado.get()
            dialogo.destroy()

        def cancelar(event=None):
            if cerrado["valor"]:
                return
            cerrado["valor"] = True
            dialogo.destroy()

        Button(
            botones,
            text="Cancelar",
            bg="#6c757d",
            fg="white",
            font=("Arial", 10),
            width=12,
            command=cancelar,
        ).pack(side=RIGHT, padx=(6, 0))
        Button(
            botones,
            text="Restaurar",
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            command=confirmar,
        ).pack(side=RIGHT)

        dialogo.bind("<Return>", confirmar)
        dialogo.bind("<Escape>", cancelar)
        dialogo.protocol("WM_DELETE_WINDOW", cancelar)

        dialogo.update_idletasks()
        try:
            x = self.root.winfo_rootx() + (self.root.winfo_width() - dialogo.winfo_width()) // 2
            y = self.root.winfo_rooty() + (self.root.winfo_height() - dialogo.winfo_height()) // 3
            dialogo.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        except Exception:
            pass

        dialogo.grab_set()
        dialogo.wait_window()
        return resultado["estado"]

    def restaurar_modelo_seleccionado(self):
        """Permite al administrador reactivar un modelo eliminado y elegir su nuevo estado."""
        seleccion = self.tree_eliminados.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un modelo de la lista para restaurarlo.")
            return

        id_registro = seleccion[0]

        estado_actual = "Dañado"
        try:
            columnas = list(self.tree_eliminados["columns"])
            if "ESTADO" in columnas:
                indice = columnas.index("ESTADO")
                valores = self.tree_eliminados.item(id_registro, "values")
                if indice < len(valores) and str(valores[indice]).strip():
                    estado_actual = str(valores[indice]).strip().title()
        except Exception:
            estado_actual = "Dañado"

        estado_elegido = self._pedir_estado_restauracion(id_registro, estado_actual)
        if estado_elegido is None:
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "UPDATE modelos SET eliminado = 0, motivo_eliminacion = NULL, "
                "estado_de_almacen = %s WHERE id = %s",
                (estado_elegido, id_registro),
            )
            conexion.commit()

            self.registrar_log(
                f"Restauró el modelo ID #{id_registro} con estado '{estado_elegido}' "
                "desde el panel de administración."
            )
            aviso = ""
            if estado_elegido == "Asignado":
                aviso = "\n\nRecuerde completar los Datos del Asignado en el inventario."
            elif estado_elegido == "Dañado":
                aviso = "\n\nRecuerde registrar el motivo del daño en el inventario."
            messagebox.showinfo(
                "Éxito",
                f"El modelo #{id_registro} ha sido restaurado con estado '{estado_elegido}'.{aviso}",
            )
            self.cargar_modelos_eliminados()
            self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo restaurar el modelo:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def cargar_historial(self):
        """Carga y muestra el historial de cambios del sistema en la pestaña del administrador."""
        for i in self.tree_hist.get_children():
            self.tree_hist.delete(i)
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id, fecha_hora, nombre, apellido, usuario, accion FROM historial_cambios ORDER BY id DESC"
            )
            columnas = ["ID", "FECHA / HORA", "NOMBRE", "APELLIDO", "USUARIO", "ACCIÓN"]
            self.tree_hist["columns"] = columnas
            for col in columnas:
                self.tree_hist.heading(col, text=col)
                self.tree_hist.column(col, width=130, anchor=W)
            for idx, fila in enumerate(cursor.fetchall()):
                self.tree_hist.insert("", END, iid=f"hist_{idx}", values=fila)
        except Exception as e:
            print(f"Error al cargar historial: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def exportar_historial_csv(self):
        """Exporta a CSV compatible con Excel el historial de cambios visible en la tabla."""
        columnas = list(self.tree_hist["columns"]) if self.tree_hist else []
        filas = self.tree_hist.get_children("") if self.tree_hist else ()
        if not columnas or not filas:
            messagebox.showwarning(
                "Sin datos",
                "No hay registros en el historial para exportar. Pulse 'Actualizar Historial' primero.",
            )
            return

        nombre_sugerido = f"historial_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        ruta_archivo = filedialog.asksaveasfilename(
            title="Guardar exportación del historial",
            defaultextension=".csv",
            initialfile=nombre_sugerido,
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
        )
        if not ruta_archivo:
            return

        try:
            # utf-8-sig agrega el BOM que Excel necesita para mostrar bien los acentos
            with open(ruta_archivo, "w", newline="", encoding="utf-8-sig") as archivo:
                escritor = csv.writer(archivo, delimiter=";")
                escritor.writerow([str(columna) for columna in columnas])
                for item in filas:
                    valores = self.tree_hist.item(item, "values")
                    escritor.writerow(
                        ["" if valor is None else str(valor) for valor in valores]
                    )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo CSV:\n{e}")
            return

        self.registrar_log(
            f"Exportó el historial de cambios a CSV ({len(filas)} registros): {ruta_archivo}"
        )
        messagebox.showinfo(
            "Exportación completada",
            f"Se exportaron {len(filas)} registros del historial a:\n{ruta_archivo}",
        )

    def cargar_usuarios_admin(self):
        """Carga la lista de usuarios registrados en el panel de administración."""
        for i in self.tree_usu.get_children():
            self.tree_usu.delete(i)
        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id, nombre, apellido, usuario, contrasena FROM usuarios"
            )
            columnas = ["ID", "NOMBRE", "APELLIDO", "USUARIO", "CONTRASEÑA"]
            self.tree_usu["columns"] = columnas
            for col in columnas:
                self.tree_usu.heading(col, text=col)
                self.tree_usu.column(col, width=150, anchor=W)
            for idx, fila in enumerate(cursor.fetchall()):
                self.tree_usu.insert("", END, iid=f"usu_{idx}", values=fila)
        except Exception as e:
            print(f"Error al cargar usuarios: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def seleccionar_fila_usuario(self, event):
        """Rellena los campos de administración de usuarios al hacer clic en un usuario de la tabla."""
        seleccion = self.tree_usu.selection()
        if seleccion:
            item = self.tree_usu.item(seleccion)
            valores = item["values"]
            campos = ["nombre", "apellido", "usuario", "contrasena"]
            for i, campo in enumerate(campos, start=1):
                if campo in self.entries_usu:
                    widget = self.entries_usu[campo]
                    widget.delete(0, END)
                    widget.insert(0, valores[i])

    def admin_agregar_usuario(self):
        """Agrega un nuevo usuario desde la pestaña de administración."""
        nombre = self.entries_usu["nombre"].get().strip()
        apellido = self.entries_usu["apellido"].get().strip()
        usuario = self.entries_usu["usuario"].get().strip()
        contrasena = self.entries_usu["contrasena"].get().strip()

        if not nombre or not apellido or not usuario or not contrasena:
            messagebox.showwarning("Advertencia", "Complete todos los campos de usuario.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            sql = "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nombre, apellido, usuario, contrasena))
            conexion.commit()
            self.registrar_log(f"Agregó el usuario administrador '@{usuario}'")
            messagebox.showinfo("Éxito", "Usuario agregado correctamente.")
            self.admin_limpiar_campos()
            self.cargar_usuarios_admin()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Error", "El nombre de usuario ya existe.")
            else:
                messagebox.showerror("Error", f"No se pudo agregar:\n{err}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def admin_modificar_usuario(self):
        """Modifica los datos de un usuario existente desde el panel de administración."""
        seleccion = self.tree_usu.selection()
        if not seleccion:
            messagebox.showwarning(
                "Advertencia", "Seleccione un usuario de la tabla para modificar."
            )
            return

        item = self.tree_usu.item(seleccion)
        id_usuario = item["values"][0]

        nombre = self.entries_usu["nombre"].get().strip()
        apellido = self.entries_usu["apellido"].get().strip()
        usuario = self.entries_usu["usuario"].get().strip()
        contrasena = self.entries_usu["contrasena"].get().strip()

        if not nombre or not apellido or not usuario or not contrasena:
            messagebox.showwarning("Advertencia", "Complete todos los campos.")
            return

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            sql = "UPDATE usuarios SET nombre = %s, apellido = %s, usuario = %s, contrasena = %s WHERE id = %s"
            cursor.execute(sql, (nombre, apellido, usuario, contrasena, id_usuario))
            conexion.commit()
            self.registrar_log(f"Modificó al usuario ID {id_usuario} ('@{usuario}')")
            messagebox.showinfo("Éxito", "Usuario modificado correctamente.")
            self.admin_limpiar_campos()
            self.cargar_usuarios_admin()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def admin_eliminar_usuario(self):
        """Elimina a un usuario seleccionado protegiendo al administrador principal ('faroca')."""
        seleccion = self.tree_usu.selection()
        if not seleccion:
            messagebox.showwarning(
                "Advertencia", "Seleccione un usuario de la tabla para eliminar."
            )
            return

        item = self.tree_usu.item(seleccion)
        id_usuario = item["values"][0]
        nombre_usu = item["values"][3]

        if nombre_usu == "faroca":
            messagebox.showerror(
                "Error", "No se puede eliminar al administrador principal 'faroca'."
            )
            return

        if messagebox.askyesno(
            "Confirmar",
            f"¿Está seguro de eliminar al usuario '@{nombre_usu}'?",
        ):
            conexion = None
            try:
                conexion = self.conectar_db()
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM usuarios WHERE id = %s", (id_usuario,))
                conexion.commit()
                self.registrar_log(f"Eliminó al usuario '@{nombre_usu}'")
                messagebox.showinfo("Éxito", "Usuario eliminado correctamente.")
                self.admin_limpiar_campos()
                self.cargar_usuarios_admin()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")
            finally:
                if conexion is not None:
                    try:
                        conexion.close()
                    except Exception:
                        pass

    def admin_limpiar_campos(self):
        """Limpia los campos de texto del formulario de administración de usuarios."""
        for entry in self.entries_usu.values():
            entry.delete(0, END)


# Punto de entrada principal de la aplicación
if __name__ == "__main__":
    root = Tk()
    app = SistemaInventario(root)
    root.mainloop()