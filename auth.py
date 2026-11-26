from tkinter import *
from tkinter import messagebox
import mysql.connector
from conexion_db import CLAVE_ADMIN, conectar_db


class GestorAutenticacion:
    """Gestiona el inicio de sesión, registro de nuevos usuarios y recuperación de credenciales."""

    def __init__(self, app_principal):
        self.app = app_principal
        self.frame_login = None
        self.entry_usuario = None
        self.entry_pass = None

        self.ventana_rec = None
        self.rec_usuario_busq = None
        self.rec_nuevo_pas = None
        self.rec_admin_pass = None

        self.ventana_reg = None
        self.reg_nombre = None
        self.reg_apellido = None
        self.reg_usuario = None
        self.reg_pass = None
        self.reg_admin_pass = None

    def crear_pantalla_login(self):
        """Construye la interfaz gráfica de inicio de sesión."""
        self.app.root.title("Sistema de Inventario - Login")
        self.app.root.geometry("400x380")
        self.app.centrar_ventana(self.app.root, 400, 380)

        self.frame_login = Frame(self.app.root, bg="#ffffff", padx=20, pady=20)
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

        # Permitir iniciar sesión con Enter desde cualquier punto de la ventana
        self.app.root.bind("<Return>", self._on_enter_login)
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
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT nombre, apellido, usuario FROM usuarios WHERE LOWER(usuario) = LOWER(%s) AND contrasena = %s",
                (usuario_ingresado, contrasena),
            )
            resultado = cursor.fetchone()

            if resultado:
                nombre, apellido, usuario_real = resultado
                self.app.usuario_actual = usuario_real
                self.app.nombre_actual = nombre
                self.app.apellido_actual = apellido

                self.app.registrar_log("Inicio de sesión exitoso")
                self.app.root.unbind("<Return>")
                self.frame_login.destroy()
                self.app.abrir_panel_principal()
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
            self.app.registrar_log("Cierre de sesión")
            self.app.usuario_actual = None
            self.app.nombre_actual = None
            self.app.apellido_actual = None

            for widget in self.app.root.winfo_children():
                widget.destroy()

            self.crear_pantalla_login()

    def abrir_ventana_recuperar(self):
        """Abre la ventana flotante para restablecer la contraseña de un usuario validando con la clave de admin."""
        self.ventana_rec = Toplevel(self.app.root)
        self.ventana_rec.title("Recuperar Credenciales")
        self.ventana_rec.geometry("350x380")
        self.app.centrar_ventana(self.ventana_rec, 350, 380)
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

        if clave_admin != CLAVE_ADMIN:
            messagebox.showerror("Error", "Clave de administrador incorrecta.")
            return

        if not usuario_busq or not nuevo_pas:
            messagebox.showwarning("Advertencia", "Por favor, complete todos los campos.")
            return

        conexion = None
        try:
            conexion = conectar_db()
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

                self.app.registrar_log(f"Actualizó contraseña para el usuario '{usu_anterior}'.")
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

    def abrir_ventana_registro(self):
        """Abre la ventana flotante de registro para dar de alta a un nuevo usuario."""
        self.ventana_reg = Toplevel(self.app.root)
        self.ventana_reg.title("Registro de Usuario")
        self.ventana_reg.geometry("350x400")
        self.app.centrar_ventana(self.ventana_reg, 350, 400)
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

        if clave_admin != CLAVE_ADMIN:
            messagebox.showerror("Error", "Clave de administrador incorrecta.")
            return

        if not nombre or not apellido or not nuevo_usu or not nuevo_pas:
            messagebox.showwarning("Advertencia", "Complete todos los campos.")
            return

        conexion = None
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            sql = "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nombre, apellido, nuevo_usu, nuevo_pas))
            conexion.commit()

            self.app.registrar_log(f"Registro exitoso del usuario '@{nuevo_usu}'")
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
