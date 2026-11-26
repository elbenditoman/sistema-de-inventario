from datetime import datetime
import csv
import io
from tkinter import *
from tkinter import filedialog, messagebox, ttk
import re
from conexion_db import conectar_db
from filtros import GestorFiltros, clave_orden


class PanelInventario:
    """Gestiona la interfaz principal de inventario: Treeview, formularios dinámicos y operaciones CRUD."""

    def __init__(self, app_principal, notebook):
        self.app = app_principal
        self.notebook = notebook

        # Controles y referencias de la vista
        self.tab_inventario = None
        self.combo_tablas = None
        self.entry_buscar = None
        self.label_contador = None
        self.label_filtro_activo = None
        self.frame_stock_bajo = None
        self.entry_stock_limite = None

        # Controles para la funcionalidad: Ajuste Rápido de Stock (+ Entrada / - Salida)
        self.frame_ajuste_stock = None

        self.tree = None
        self.frame_form = None
        self.container_inputs = None

        # Entradas del formulario y campos especiales
        self.entries_inventario = {}
        # Metadatos de las columnas activas (tipo SQL, nulabilidad y valor por defecto)
        self.meta_columnas = {}
        self.frame_nota_especial = None
        self.entry_nota_especial = None
        self.frame_cliente_especial = None
        self.entry_cliente_especial = None
        self.frame_disponible_especial = None
        self.entry_disponible_especial = None
        self.frame_lote_especial = None
        self.entry_lote_especial = None

        # Variables de filtrado de stock bajo
        self.filtro_stock_bajo_activo = False
        self.cantidad_stock_limite = 0

        # Gestor de filtros avanzados
        self.gestor_filtros = GestorFiltros(self)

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
        self.col_nombre_modelo_db = None

    @property
    def root(self):
        return self.app.root

    # --- FUNCIONALIDAD: VENTANA DE PROTOCOLOS DE USO ---
    def mostrar_protocolos(self):
        """Abre una ventana modal con los protocolos de uso correcto de la aplicación."""
        ventana = Toplevel(self.app.root)
        ventana.title("Protocolos de Uso del Sistema de Inventario")
        ventana.geometry("760x620")
        self.centrar_ventana(ventana, 760, 620)
        ventana.transient(self.app.root)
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

    def centrar_ventana(self, ventana, ancho, alto):
        self.app.centrar_ventana(ventana, ancho, alto)

    def construir_pestana(self):
        """Construye la pestaña de inventario dentro del Notebook principal."""
        self.tab_inventario = Frame(self.notebook)
        self.notebook.add(self.tab_inventario, text="   Gestión de Inventario   ")

        # Barra superior con controles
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
            command=self.gestor_filtros.abrir_ventana_filtrar,
        ).pack(side=LEFT, padx=10)

        self.label_filtro_activo = Label(
            frame_superior,
            text="",
            font=("Arial", 9, "italic"),
            bg="#e9ecef",
            fg="#d9534f",
        )
        self.label_filtro_activo.pack(side=LEFT, padx=5)

        # Filtro exclusivo de Stock Bajo
        self.frame_stock_bajo = Frame(frame_superior, bg="#e9ecef")
        Label(self.frame_stock_bajo, text="Stock Bajo <=", bg="#e9ecef", font=("Arial", 9, "bold")).pack(side=LEFT, padx=2)
        self.entry_stock_limite = Entry(self.frame_stock_bajo, font=("Arial", 10), width=6)
        self.entry_stock_limite.pack(side=LEFT, padx=2)
        self.entry_stock_limite.insert(0, "10")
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

        # Sección de Ajuste Rápido de Stock (Entradas y Salidas en Productos)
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

        # Barra de búsqueda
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
            command=self.app.gestor_auth.cerrar_sesion,
        ).pack(side=RIGHT, padx=5)

        # Tabla visual (Treeview)
        frame_tabla = Frame(self.tab_inventario)
        frame_tabla.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(frame_tabla, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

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

        # Formulario dinámico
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

        # Campos especiales según estado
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

        # Botones de acción del formulario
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

    # --- FUNCIONALIDAD: EXPORTACIÓN A CSV COMPATIBLE CON EXCEL ---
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
            conexion = conectar_db()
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
            self.gestor_filtros.quitar_filtro_avanzado(recargar=False)
        self.cargar_datos()

        self.app.registrar_log(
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

    # --- FUNCIONALIDAD: AJUSTE RÁPIDO DE STOCK (+ ENTRADA / - SALIDA) ---
    def abrir_modal_ajuste_stock(self, tipo):
        """Abre una ventana emergente para registrar una entrada o salida rápida de stock."""
        if self.combo_tablas.get() != "productos":
            messagebox.showwarning("Advertencia", "El ajuste rápido de stock solo aplica para la tabla 'productos'.")
            return

        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un producto de la tabla para realizar el ajuste.")
            return

        id_registro = seleccion[0]
        item = self.tree.item(seleccion)
        valores = item["values"]

        conexion = None
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute("DESCRIBE productos")
            columnas_desc = [row[0] for row in cursor.fetchall()]

            col_stock = self._nombre_columna_stock(columnas_desc)
            if not col_stock:
                messagebox.showerror("Error", "No se encontró una columna de stock en la tabla 'productos'.")
                return

            cursor.execute(f"SELECT * FROM productos WHERE id = %s", (id_registro,))
            fila_db = cursor.fetchone()
            if not fila_db:
                messagebox.showerror("Error", "No se encontró el registro en la base de datos.")
                return

            idx_map = {col.lower(): i for i, col in enumerate(columnas_desc)}
            stock_actual = float(fila_db[idx_map[col_stock.lower()]]) if fila_db[idx_map[col_stock.lower()]] is not None else 0.0

            nombre_prod = f"ID #{id_registro}"
            for c_candidata in ["nombre", "producto", "descripcion", "item", "articulo"]:
                if c_candidata in idx_map and fila_db[idx_map[c_candidata]]:
                    nombre_prod = str(fila_db[idx_map[c_candidata]])
                    break

        except Exception as e:
            messagebox.showerror("Error", f"Error al consultar el producto:\n{e}")
            return
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

        es_entrada = tipo == "entrada"
        titulo = "Registrar Entrada de Stock" if es_entrada else "Registrar Salida de Stock"
        color_btn = "#28a745" if es_entrada else "#dc3545"

        ventana_modal = Toplevel(self.root)
        ventana_modal.title(titulo)
        ventana_modal.geometry("380x280")
        self.centrar_ventana(ventana_modal, 380, 280)
        ventana_modal.grab_set()

        frame = Frame(ventana_modal, padx=20, pady=20, bg="#ffffff")
        frame.pack(fill=BOTH, expand=True)

        Label(frame, text=titulo.upper(), font=("Arial", 12, "bold"), bg="#ffffff", fg=color_btn).pack(pady=(0, 10))

        Label(frame, text=f"Producto: {nombre_prod}", font=("Arial", 10, "bold"), bg="#ffffff", anchor="w").pack(fill=X, pady=2)
        Label(frame, text=f"Stock Actual: {int(stock_actual) if stock_actual.is_integer() else stock_actual}", font=("Arial", 10), bg="#ffffff", fg="#555555", anchor="w").pack(fill=X, pady=2)

        Label(frame, text=f"Cantidad a {'Ingresar' if es_entrada else 'Retirar'}:", font=("Arial", 10, "bold"), bg="#ffffff", anchor="w").pack(fill=X, pady=(10, 2))
        entry_cant = Entry(frame, font=("Arial", 11), width=15)
        entry_cant.pack(fill=X, pady=2)
        entry_cant.focus_set()

        entry_cant.bind("<Return>", lambda e: self.procesar_ajuste_stock(
            ventana_modal, tipo, id_registro, stock_actual, entry_cant, col_stock, nombre_prod
        ))

        btn_confirmar = Button(
            frame,
            text="Confirmar Operación",
            bg=color_btn,
            fg="white",
            font=("Arial", 10, "bold"),
            command=lambda: self.procesar_ajuste_stock(
                ventana_modal, tipo, id_registro, stock_actual, entry_cant, col_stock, nombre_prod
            ),
        )
        btn_confirmar.pack(fill=X, pady=15)

    def procesar_ajuste_stock(self, ventana_modal, tipo, id_registro, stock_actual, entry_cant, col_stock, nombre_prod):
        """Valida las cantidades y actualiza de forma segura el stock en MySQL."""
        cant_str = entry_cant.get().strip()
        try:
            cantidad = float(cant_str)
            if cantidad <= 0:
                messagebox.showwarning("Advertencia", "La cantidad debe ser un número mayor a 0.")
                return
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingrese un número válido.")
            return

        es_entrada = tipo == "entrada"
        if not es_entrada and cantidad > stock_actual:
            messagebox.showerror(
                "Error de Stock Insuficiente",
                f"No es posible retirar {cantidad} unidades.\nEl stock actual disponible es: {stock_actual}"
            )
            return

        nuevo_stock = stock_actual + cantidad if es_entrada else stock_actual - cantidad

        conexion = None
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            sql = f"UPDATE productos SET `{col_stock}` = %s WHERE id = %s"
            cursor.execute(sql, (nuevo_stock, id_registro))
            conexion.commit()

            accion_log = (
                f"Ajuste de stock ({tipo.upper()}): {cantidad} unidades para producto '{nombre_prod}' "
                f"(Stock anterior: {stock_actual}, Nuevo stock: {nuevo_stock})"
            )
            self.app.registrar_log(accion_log)

            messagebox.showinfo(
                "Éxito",
                f"Operación realizada correctamente.\n\nNuevo Stock: {int(nuevo_stock) if nuevo_stock.is_integer() else nuevo_stock}"
            )
            ventana_modal.destroy()
            self.cargar_datos()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo actualizar el stock en la base de datos:\n{e}")
        finally:
            if conexion is not None:
                try:
                    conexion.close()
                except Exception:
                    pass

    def ordenar_columna(self, columna, reverse):
        """Ordena de forma ascendente o descendente los elementos de la tabla al hacer clic en una columna."""
        try:
            filas = [(self.tree.set(child, columna), child) for child in self.tree.get_children('')]
        except Exception:
            return

        filas.sort(key=lambda x: clave_orden(x[0]), reverse=reverse)

        for index, (val, child) in enumerate(filas):
            self.tree.move(child, '', index)

        self.tree.heading(columna, command=lambda: self.ordenar_columna(columna, not reverse))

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
        self.gestor_filtros.quitar_filtro_avanzado(recargar=False)
        if self.entry_buscar:
            self.entry_buscar.delete(0, END)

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
            conexion = conectar_db()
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
        """Muestra u oculta campos adicionales del formulario según el estado seleccionado."""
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
        for i, col in enumerate(columnas):
            if str(col).lower() == nombre:
                return i
        return None

    @staticmethod
    def _nombre_columna_stock(columnas):
        candidatas = ("stock", "cantidad", "existencia", "inventory", "unidades")
        for col in columnas:
            if str(col).lower() in candidatas:
                return col
        return None

    def _calcular_tag(self, fila, todas, tabla_actual):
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
        self.tree["columns"] = visibles
        for col in visibles:
            self.tree.heading(col, text=col.upper(), command=lambda c=col: self.ordenar_columna(c, False))
            ancho = 90 if str(col).lower() == "modelos" else 120
            self.tree.column(col, width=ancho, anchor=W)

    def _insertar_fila_tree(self, fila, todas, visibles, indices, idx_id_real, numero_visual, tabla_actual):
        tag = self._calcular_tag(fila, todas, tabla_actual)
        id_real = fila[idx_id_real] if idx_id_real is not None and idx_id_real < len(fila) else numero_visual

        fila_lista = list(fila)
        if idx_id_real is not None and idx_id_real < len(fila_lista):
            fila_lista[idx_id_real] = numero_visual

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
            conexion = conectar_db()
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

            if tabla_actual == "modelos" and self.gestor_filtros.combo_marca_filtro and self.gestor_filtros.combo_marca_filtro.winfo_exists():
                self.gestor_filtros.cargar_opciones_filtro_modelos()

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
            conexion = conectar_db()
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
        if self.entry_buscar:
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
            conexion = conectar_db()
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
        tablas_permitidas = {"marcas", "modelos", "productos", "proveedores"}
        if tabla_actual not in tablas_permitidas:
            messagebox.showerror("Error", "La tabla seleccionada no es válida.")
            return

        conexion = None
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"DESCRIBE `{tabla_actual}`")
            columnas = [fila[0] for fila in cursor.fetchall()]
            cursor.execute(
                f"SELECT * FROM `{tabla_actual}` WHERE `id` = %s",
                (id_registro,),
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

    # --- FUNCIONALIDAD: BLOQUEO DE CAMPOS EN BLANCO Y REGISTROS IDÉNTICOS ---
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
            conexion = conectar_db()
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

            self.app.registrar_log(f"Agregó un nuevo registro en la tabla '{tabla_actual}'")
            messagebox.showinfo("Éxito", "Registro agregado correctamente.")
            self.limpiar_campos()
            self.gestor_filtros.quitar_filtro_avanzado()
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
            conexion = conectar_db()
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

            self.app.registrar_log(f"Modificó el registro ID {id_registro} en '{tabla_actual}'")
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
        """Copia todos los datos del registro seleccionado al formulario para facilitar crear uno nuevo similar."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, seleccione primero un registro de la tabla para duplicarlo."
            )
            return
        self.seleccionar_fila(None)
        self.tree.selection_remove(seleccion)
        tabla_actual = self.combo_tablas.get()
        messagebox.showinfo(
            "Registro Cargado para Duplicar",
            f"Se han cargado los datos del registro en el formulario.\n\n"
            f"• Modifique los datos distintivos (por ejemplo: modelo, lote, serie o stock).\n"
            f"• Luego presione el botón 'Agregar Nuevo' para guardar el nuevo registro en '{tabla_actual}'."
        )

    def _obtener_datos_confirmacion(self, tabla, id_registro):
        """Obtiene el nombre descriptivo y datos de contexto del registro a eliminar (solo lectura).

        Devuelve (consulta_correcta, nombre, detalles). Si el registro no existe,
        consulta_correcta es True y nombre es None.
        """
        conexion = None
        try:
            conexion = conectar_db()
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
            conexion = conectar_db()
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

                self.app.registrar_log(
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

                self.app.registrar_log(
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
