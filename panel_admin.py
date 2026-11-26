from datetime import datetime
import csv
from tkinter import *
from tkinter import filedialog, messagebox, ttk
import mysql.connector
from conexion_db import conectar_db


class PanelAdmin:
    """Controla las pestañas administrativas exclusivas para el usuario administrador ('faroca')."""

    def __init__(self, app_principal, notebook):
        self.app = app_principal
        self.notebook = notebook

        self.tab_historial = None
        self.tree_hist = None
        self.tab_usuarios = None
        self.tree_usu = None
        self.entries_usu = {}

        # Nueva pestaña para modelos eliminados
        self.tab_eliminados = None
        self.tree_eliminados = None

    def construir_pestanas(self):
        """Crea las pestañas de Historial, Gestión de Usuarios y Modelos Eliminados en el Notebook."""
        self._construir_pestana_historial()
        self._construir_pestana_usuarios()
        self._construir_pestana_modelos_eliminados()

    def _construir_pestana_historial(self):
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

    def _construir_pestana_usuarios(self):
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

    def _construir_pestana_modelos_eliminados(self):
        """Pestaña exclusiva para que el administrador audite y restaure modelos eliminados lógicamente."""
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

    def cargar_modelos_eliminados(self):
        """Carga y muestra los modelos que han sido eliminados lógicamente (eliminado = 1)."""
        for i in self.tree_eliminados.get_children():
            self.tree_eliminados.delete(i)
        conexion = None
        try:
            conexion = conectar_db()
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

        self.app.registrar_log(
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
        dialogo = Toplevel(self.app.root)
        dialogo.title("Restaurar modelo")
        dialogo.configure(bg="#f4f6f8")
        dialogo.resizable(False, False)
        dialogo.transient(self.app.root)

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
            x = self.app.root.winfo_rootx() + (self.app.root.winfo_width() - dialogo.winfo_width()) // 2
            y = self.app.root.winfo_rooty() + (self.app.root.winfo_height() - dialogo.winfo_height()) // 3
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
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute(
                "UPDATE modelos SET eliminado = 0, motivo_eliminacion = NULL, "
                "estado_de_almacen = %s WHERE id = %s",
                (estado_elegido, id_registro),
            )
            conexion.commit()

            self.app.registrar_log(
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
            if hasattr(self.app, "panel_inventario") and self.app.panel_inventario:
                self.app.panel_inventario.cargar_datos()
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
            conexion = conectar_db()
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

        self.app.registrar_log(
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
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute("SELECT id, nombre, apellido, usuario, contrasena FROM usuarios")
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
            conexion = conectar_db()
            cursor = conexion.cursor()
            sql = "INSERT INTO usuarios (nombre, apellido, usuario, contrasena) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nombre, apellido, usuario, contrasena))
            conexion.commit()
            self.app.registrar_log(f"Agregó el usuario administrador '@{usuario}'")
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
            messagebox.showwarning("Advertencia", "Seleccione un usuario de la tabla para modificar.")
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
            conexion = conectar_db()
            cursor = conexion.cursor()
            sql = "UPDATE usuarios SET nombre = %s, apellido = %s, usuario = %s, contrasena = %s WHERE id = %s"
            cursor.execute(sql, (nombre, apellido, usuario, contrasena, id_usuario))
            conexion.commit()
            self.app.registrar_log(f"Modificó al usuario ID {id_usuario} ('@{usuario}')")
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
            messagebox.showwarning("Advertencia", "Seleccione un usuario de la tabla para eliminar.")
            return

        item = self.tree_usu.item(seleccion)
        id_usuario = item["values"][0]
        nombre_usu = item["values"][3]

        if nombre_usu == "faroca":
            messagebox.showerror("Error", "No se puede eliminar al administrador principal 'faroca'.")
            return

        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar al usuario '@{nombre_usu}'?"):
            conexion = None
            try:
                conexion = conectar_db()
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM usuarios WHERE id = %s", (id_usuario,))
                conexion.commit()
                self.app.registrar_log(f"Eliminó al usuario '@{nombre_usu}'")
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
