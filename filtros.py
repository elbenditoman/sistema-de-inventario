from tkinter import *
from tkinter import messagebox, ttk
from conexion_db import conectar_db


def normalizar_valores(valores_raw):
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


def clave_orden(valor):
    """Genera una clave de ordenamiento que no falla al mezclar números y texto."""
    texto = "" if valor is None else str(valor).strip()
    try:
        return (0, float(texto))
    except ValueError:
        return (1, texto.lower())


class GestorFiltros:
    """Administra la ventana emergente de filtros avanzados y la aplicación de criterios sobre el inventario."""

    def __init__(self, app_principal):
        self.app = app_principal
        self.ventana_filtro_ref = None
        self.combo_marca_filtro = None
        self.combo_modelo_filtro = None
        self.combo_lote_filtro = None
        self.combo_estado_filtro = None
        self.combo_tipo_filtro = None
        self.combo_columna_filtro = None
        self.combo_valor_filtro = None
        self.entry_fecha_filtro = None

    def abrir_ventana_filtrar(self):
        """Abre la ventana flotante que permite aplicar filtros avanzados por categorías o campos del inventario."""
        tabla_actual = self.app.combo_tablas.get()
        es_modelos = tabla_actual == "modelos"
        alto_ventana = 620 if es_modelos else 300

        self.ventana_filtro_ref = Toplevel(self.app.root)
        self.ventana_filtro_ref.title(f"Filtrar {tabla_actual.capitalize()}")
        self.ventana_filtro_ref.geometry(f"400x{alto_ventana}")
        self.app.centrar_ventana(self.ventana_filtro_ref, 400, alto_ventana)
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
                conexion = conectar_db()
                cursor = conexion.cursor()
                cursor.execute(f"DESCRIBE {tabla_actual}")
                cols = [
                    row[0]
                    for row in cursor.fetchall()
                    if row[0].lower() != "id" and not self.app.es_columna_foranea(row[0])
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
            self.entry_fecha_filtro = Entry(frame_modelo_avanzado, font=("Arial", 10))
            self.entry_fecha_filtro.pack(fill=X, pady=2)
            if self.app.filtro_fecha_activo:
                self.entry_fecha_filtro.insert(0, self.app.filtro_fecha_activo)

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
        for w in self.app.root.winfo_children():
            if isinstance(w, Toplevel) and w.title().startswith("Filtrar"):
                w.destroy()

    def cargar_opciones_filtro_modelos(self):
        """Carga y normaliza los valores únicos para los menús desplegables del filtro avanzado de modelos."""
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute("DESCRIBE modelos")
            cols_modelo = [row[0] for row in cursor.fetchall()]

            if self.combo_marca_filtro and self.combo_marca_filtro.winfo_exists():
                if "marca" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `marca` FROM modelos WHERE `marca` IS NOT NULL AND TRIM(`marca`) <> ''")
                    marcas_raw = [row[0] for row in cursor.fetchall()]
                    marcas = normalizar_valores(marcas_raw)
                    self.combo_marca_filtro["values"] = ["(Todas)"] + marcas
                else:
                    self.combo_marca_filtro["values"] = ["(Todas)"]

                if self.app.filtro_marca_activa:
                    self.combo_marca_filtro.set(self.app.filtro_marca_activa)
                else:
                    self.combo_marca_filtro.set("(Todas)")

            if self.combo_lote_filtro and self.combo_lote_filtro.winfo_exists():
                if "lote" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `lote` FROM modelos WHERE `lote` IS NOT NULL AND TRIM(`lote`) <> ''")
                    lotes_raw = [row[0] for row in cursor.fetchall()]
                    lotes = normalizar_valores(lotes_raw)
                    self.combo_lote_filtro["values"] = ["(Todos)"] + lotes
                else:
                    self.combo_lote_filtro["values"] = ["(Todos)"]

                if self.app.filtro_lote_activo:
                    self.combo_lote_filtro.set(self.app.filtro_lote_activo)
                else:
                    self.combo_lote_filtro.set("(Todos)")

            if self.combo_estado_filtro and self.combo_estado_filtro.winfo_exists():
                if "estado_de_almacen" in cols_modelo:
                    cursor.execute("SELECT DISTINCT `estado_de_almacen` FROM modelos WHERE `estado_de_almacen` IS NOT NULL AND TRIM(`estado_de_almacen`) <> ''")
                    estados_raw = [row[0] for row in cursor.fetchall()]
                    estados = normalizar_valores(estados_raw)
                    self.combo_estado_filtro["values"] = ["(Todos)"] + estados
                else:
                    self.combo_estado_filtro["values"] = ["(Todos)"]

                if self.app.filtro_estado_activo:
                    self.combo_estado_filtro.set(self.app.filtro_estado_activo)
                else:
                    self.combo_estado_filtro.set("(Todos)")

            posible_tipo = None
            for c in ["tipo", "tipo_movimiento", "categoria", "operacion"]:
                if c in cols_modelo:
                    posible_tipo = c
                    break

            self.app.col_tipo_db = posible_tipo
            if self.combo_tipo_filtro and self.combo_tipo_filtro.winfo_exists():
                if posible_tipo:
                    cursor.execute(f"SELECT DISTINCT `{posible_tipo}` FROM modelos WHERE `{posible_tipo}` IS NOT NULL AND TRIM(`{posible_tipo}`) <> ''")
                    tipos_raw = [row[0] for row in cursor.fetchall()]
                    tipos = normalizar_valores(tipos_raw)
                    self.combo_tipo_filtro["values"] = ["(Todos)"] + tipos
                else:
                    self.combo_tipo_filtro["values"] = ["(Todos)"]

                if self.app.filtro_tipo_activo:
                    self.combo_tipo_filtro.set(self.app.filtro_tipo_activo)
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
            conexion = conectar_db()
            cursor = conexion.cursor()

            cursor.execute("DESCRIBE modelos")
            cols_modelo = [row[0] for row in cursor.fetchall()]
            col_nom = "modelo" if "modelo" in cols_modelo else ("nombre" if "nombre" in cols_modelo else cols_modelo[1])
            self.app.col_nombre_modelo_db = col_nom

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
            modelos = normalizar_valores(modelos_raw)
            conexion.close()

            self.combo_modelo_filtro["values"] = ["(Todos)"] + modelos
            if self.app.filtro_modelo_activo in modelos:
                self.combo_modelo_filtro.set(self.app.filtro_modelo_activo)
            else:
                self.combo_modelo_filtro.set("(Todos)")
        except Exception as e:
            print(f"Error al actualizar modelos para filtro: {e}")

    def actualizar_valores_filtro(self, columna, tabla):
        """Actualiza los valores de la lista de contenidos al cambiar de columna en el filtro básico."""
        try:
            conexion = conectar_db()
            cursor = conexion.cursor()
            cursor.execute(f"SELECT DISTINCT `{columna}` FROM {tabla} WHERE `{columna}` IS NOT NULL")
            valores_raw = [row[0] for row in cursor.fetchall()]
            valores = normalizar_valores(valores_raw)
            conexion.close()
            if self.combo_valor_filtro and self.combo_valor_filtro.winfo_exists():
                self.combo_valor_filtro["values"] = valores
                if valores:
                    self.combo_valor_filtro.set(valores[0])
                else:
                    self.combo_valor_filtro.set("")
        except Exception as e:
            print(f"Error al obtener valores únicos: {e}")

    def aplicar_filtro_avanzado(self):
        """Guarda los criterios seleccionados en el filtro avanzado y recarga los datos en pantalla."""
        tabla_actual = self.app.combo_tablas.get()

        if tabla_actual == "modelos":
            marca = self.combo_marca_filtro.get().strip() if self.combo_marca_filtro else "(Todas)"
            modelo = self.combo_modelo_filtro.get().strip() if self.combo_modelo_filtro else "(Todos)"
            lote = self.combo_lote_filtro.get().strip() if self.combo_lote_filtro else "(Todos)"
            estado = self.combo_estado_filtro.get().strip() if self.combo_estado_filtro else "(Todos)"
            tipo = self.combo_tipo_filtro.get().strip() if self.combo_tipo_filtro else "(Todos)"
            fecha = self.entry_fecha_filtro.get().strip() if self.entry_fecha_filtro else ""

            tiene_marca = marca and marca != "(Todas)"
            tiene_modelo = modelo and modelo != "(Todos)"
            tiene_lote = lote and lote != "(Todos)"
            tiene_estado = estado and estado != "(Todos)"
            tiene_tipo = tipo and tipo != "(Todos)"
            tiene_fecha = bool(fecha)

            if not (tiene_marca or tiene_modelo or tiene_lote or tiene_estado or tiene_tipo or tiene_fecha):
                messagebox.showwarning("Advertencia", "Seleccione al menos un criterio de filtro válido.")
                return

            self.app.filtro_marca_activa = marca if tiene_marca else None
            self.app.filtro_modelo_activo = modelo if tiene_modelo else None
            self.app.filtro_lote_activo = lote if tiene_lote else None
            self.app.filtro_estado_activo = estado if tiene_estado else None
            self.app.filtro_tipo_activo = tipo if tiene_tipo else None
            self.app.filtro_fecha_activo = fecha if tiene_fecha else None

            partes = []
            if tiene_marca: partes.append(f"Marca: {marca}")
            if tiene_modelo: partes.append(f"Modelo: {modelo}")
            if tiene_lote: partes.append(f"Lote: {lote}")
            if tiene_estado: partes.append(f"Estado: {estado}")
            if tiene_tipo: partes.append(f"Tipo: {tipo}")
            if tiene_fecha: partes.append(f"Fecha: {fecha}")

            self.app.label_filtro_activo.config(text=f"[Filtro: {' y '.join(partes)}]")
            self.app.filtro_columna_activo = None
            self.app.filtro_valor_activo = None
        else:
            col = self.combo_columna_filtro.get()
            val = self.combo_valor_filtro.get()
            if not col or not val:
                messagebox.showwarning("Advertencia", "Seleccione una columna y un valor válido.")
                return

            self.app.filtro_columna_activo = col
            self.app.filtro_valor_activo = val
            self.app.filtro_marca_activa = None
            self.app.filtro_modelo_activo = None
            self.app.filtro_lote_activo = None
            self.app.filtro_estado_activo = None
            self.app.filtro_tipo_activo = None
            self.app.filtro_fecha_activo = None
            self.app.label_filtro_activo.config(text=f"[Filtro: {col} = {val}]")

        self.cerrar_ventana_filtro()
        self.app.cargar_datos()

    def quitar_filtro_avanzado(self, recargar=True):
        """Resetea todos los filtros aplicados y vuelve a cargar todos los registros."""
        self.app.filtro_columna_activo = None
        self.app.filtro_valor_activo = None
        self.app.filtro_marca_activa = None
        self.app.filtro_modelo_activo = None
        self.app.filtro_lote_activo = None
        self.app.filtro_estado_activo = None
        self.app.filtro_tipo_activo = None
        self.app.filtro_fecha_activo = None
        if self.app.label_filtro_activo:
            self.app.label_filtro_activo.config(text="")
        self.cerrar_ventana_filtro()
        if recargar:
            self.app.cargar_datos()
