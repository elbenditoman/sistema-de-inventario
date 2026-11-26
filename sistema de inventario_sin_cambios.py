from datetime import datetime
import os
from tkinter import *
from tkinter import messagebox, ttk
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
        self.entry_usuario.bind("<Return>", lambda event: self.verificar_login())
        self.entry_pass.bind("<Return>", lambda event: self.verificar_login())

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

        self.cambiar_tabla()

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
        """Verifica si una columna representa una clave foránea para omitirla en las vistas principales."""
        n = nombre_col.lower()
        return n != "id" and ("id_" in n or n.endswith("_id"))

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
        tabla_actual = self.combo_tablas.get()

        if tabla_actual == "modelos":
            self.label_contador.pack(side=LEFT, padx=15)
        else:
            self.label_contador.pack_forget()
            self.label_contador.config(text="")

        if tabla_actual == "productos":
            self.frame_stock_bajo.pack(side=LEFT, padx=10)
        else:
            self.frame_stock_bajo.pack_forget()

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"DESCRIBE {tabla_actual}")
            columnas = cursor.fetchall()

            for col in columnas:
                nombre_col = col[0]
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
            self.tree.column(col, width=120, anchor=W)

    def _insertar_fila_tree(self, fila, todas, visibles, indices, idx_id_real, numero_visual, tabla_actual):
        """Inserta una fila de la base de datos en el Treeview principal."""
        tag = self._calcular_tag(fila, todas, tabla_actual)
        id_real = fila[idx_id_real] if idx_id_real is not None and idx_id_real < len(fila) else numero_visual

        fila_lista = list(fila)
        if idx_id_real is not None and idx_id_real < len(fila_lista):
            fila_lista[idx_id_real] = numero_visual  # ID visual secuencial

        fila_filtrada = tuple(fila_lista[i] for i in indices)
        self.tree.insert("", END, iid=str(id_real), values=fila_filtrada, tags=(tag,))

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
        except Exception as e:
            print(f"Error al seleccionar fila: {e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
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

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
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

        conexion = None
        try:
            conexion = self.conectar_db()
            cursor = conexion.cursor()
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

    def eliminar_registro(self):
        """Elimina de la base de datos el registro seleccionado tras una confirmación."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un registro de la tabla.")
            return

        tabla_actual = self.combo_tablas.get()
        id_registro = seleccion[0]

        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este registro?"):
            conexion = None
            try:
                conexion = self.conectar_db()
                cursor = conexion.cursor()
                cursor.execute(f"DELETE FROM {tabla_actual} WHERE id = %s", (id_registro,))
                conexion.commit()

                self.registrar_log(f"Eliminó el registro ID {id_registro} de '{tabla_actual}'")
                messagebox.showinfo("Éxito", "Registro eliminado correctamente.")
                self.limpiar_campos()

                self.cargar_datos()
            except Exception as e:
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
        self.verificar_estado_especial()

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