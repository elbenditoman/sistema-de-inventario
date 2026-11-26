# Memoria del Sistema - Inventario (Python & Tkinter)

## 1. Estado Actual de la Aplicación
* **Fase Actual:** Desarrollo y Refactorización Modular.
* **Módulos Activos:** 
  * `main.py`: Punto de entrada y orquestador central de la aplicación.
  * `auth.py`: Control de acceso (Login), registro de usuarios y recuperación de credenciales.
  * `inventario_view.py`: Gestión visual de inventario (Treeview, campos adaptativos dinámicos, alertas visuales, operaciones CRUD, exportación a CSV compatible con Excel y bloqueo de campos en blanco / registros idénticos al guardar).
  * `filtros.py`: Ventana modal de filtros avanzados multicriterio para modelos y ordenamiento de columnas.
  * `panel_admin.py`: Panel administrativo exclusivo para el usuario `faroca` (Historial de auditoría, gestión de usuarios, pestaña "Modelos Eliminados" con color rojo para los modelos en estado Dañado y restauración de modelos con selección de estado: Disponible, Asignado o Dañado).
  * `conexion_db.py`: Conexión centralizada a la base de datos y sistema dual de registro de auditoría.
  * `sistema de inventario.py`: Versión monolítica sincronizada con la aplicación modular, incluidas la ventana de Protocolos de uso, la validación numérica estricta, el borrado con confirmación reforzada y los mensajes del ajuste de stock.
  * `sistema de inventario_sin_cambios.py`: Copia del monolítico sin las funciones recientes (ajuste de stock, duplicar y ficha detallada), conservada como referencia.
* **Dependencias / Stack Tecnológico:** 
  * Python (3.10+)
  * Tkinter (Librería nativa de interfaz gráfica)
  * MySQL / `mysql.connector` (Base de datos centralizada con consultas parametrizadas, protegida contra modificaciones no autorizadas)
  * *Nota estricta:* No se permiten librerías externas adicionales sin aprobación previa y explícita.

---

## 2. Cambios Realizados Recientemente
*(Registro de los últimos avances aplicados al sistema en orden cronológico inverso)*

### [Fecha: 13/11/2026] - Historia completa del proyecto documentada
* **Descripción:** A solicitud del usuario se creó `HISTORIA_DEL_PROYECTO.md`, un documento que recopila la cronología completa del desarrollo de más antiguo a más reciente (03/11/2026 a 12/11/2026). Incluye datos generales y stack, arquitectura de archivos, tabla resumen de hitos, cronología detallada paso a paso con los archivos afectados, estado actual, funcionalidades completadas, notas de seguridad y una sección final de **17 lecciones aprendidas** derivadas de hechos reales del proyecto. El contenido se elaboró exclusivamente a partir de `memory.md` y de la estructura real del proyecto, sin inventar información.
* **Archivos Creados / Modificados:**
  * `HISTORIA_DEL_PROYECTO.md` (nuevo)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La creación del documento no abrió conexión ni ejecutó consultas.
* **Estado de validación:** Documento de solo lectura; no requiere pruebas funcionales. Se verificó que el archivo existe y que contiene las ocho fechas registradas en la memoria.

### [Fecha: 12/11/2026] - Prueba visual de la restauración con selección de estado superada
* **Descripción:** Se verificó en ejecución real la restauración de modelos con elección de estado. Se crearon las copias temporales `test_main.py` (idéntica a `main.py` salvo el import de `test_panel_admin`) y `test_panel_admin.py` (hash idéntico a `panel_admin.py`). El usuario inició sesión como `faroca`, archivó el modelo ID 14 ('CDT') con el motivo "F" (quedó en estado Dañado y apareció en rojo en Modelos Eliminados), pulsó **↺ Restaurar Modelo**, el diálogo modal mostró las tres opciones con la actual preseleccionada, eligió **Disponible** y confirmó con el botón Restaurar. La aplicación mostró el mensaje de éxito, el modelo desapareció de la lista de eliminados y volvió al inventario activo con el estado elegido; la auditoría registró ambos eventos.
* **Archivos Modificados / Eliminados:**
  * `test_main.py` y `test_panel_admin.py` (copias temporales eliminadas tras la validación, junto con sus `.pyc` de `__pycache__`)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Solo el flujo normal de la aplicación: el modelo ID 14 se archivó (`eliminado = 1`, `motivo_eliminacion = 'F'`, estado Dañado) y se restauró (`eliminado = 0`, `motivo_eliminacion = NULL`, `estado_de_almacen = 'Disponible'`). Estado final verificado con `SELECT`: 0 modelos archivados y el ID 14 activo en Disponible. Sin cambios de esquema.
* **Estado de validación:** Sintaxis verificada con `py_compile` en los siete módulos y en las copias. Auditoría: registro #783 (eliminación del ID 14, motivo "F") y #784 (restauración con estado 'Disponible'). **Prueba visual superada y confirmada.**

### [Fecha: 11/11/2026] - Restauración con selección de estado integrada y eliminación de las copias test
* **Descripción:** Se analizaron las copias de prueba antes de retirarlas. `test_main.py` resultó **idéntico** a `main.py` salvo por el import del panel (`test_panel_admin` en lugar de `panel_admin`), por lo que no aportaba funcionalidad. La única función nueva estaba en `test_panel_admin.py`: **restauración de modelos con elección de estado**. Se integró en las dos versiones definitivas. En `panel_admin.py` y en `sistema de inventario.py` se añadió la constante de clase `ESTADOS_RESTAURACION = ("Disponible", "Asignado", "Dañado")` y el método `_pedir_estado_restauracion(id_registro, estado_actual)`, un diálogo modal `Toplevel` centrado con botones de opción, aviso contextual, cierre con `Esc`/botón Cancelar, confirmación con `Enter`, botón **Restaurar** y bloqueo mediante `grab_set`. Se reescribió `restaurar_modelo_seleccionado()` para detectar el estado actual desde la tabla, pedir el nuevo estado, ejecutar un único `UPDATE modelos SET eliminado = 0, motivo_eliminacion = NULL, estado_de_almacen = %s WHERE id = %s`, registrar en auditoría el estado elegido, mostrar un aviso para completar los Datos del Asignado o el motivo del daño y recargar la lista de eliminados y el inventario. En el monolítico se adaptaron las llamadas (`self.root`, `self.registrar_log`, `self.conectar_db` y `self.cargar_datos`) y en el modular se conservó `self.app.root`, `self.app.registrar_log` y `self.app.panel_inventario.cargar_datos`. Finalmente se eliminaron las dos copias de prueba y sus cachés.
* **Archivos Modificados / Eliminados:**
  * `panel_admin.py` (constante, método `_pedir_estado_restauracion` y `restaurar_modelo_seleccionado` reescrito)
  * `sistema de inventario.py` (la misma funcionalidad adaptada al monolítico)
  * `test_main.py` y `test_panel_admin.py` (eliminados tras la integración, junto con sus `.pyc`)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios ni conexiones durante el desarrollo. El `UPDATE` con `estado_de_almacen` solo se ejecuta cuando el usuario pulsa **Restaurar** dentro de la aplicación; no se modificó el esquema ni se ejecutaron consultas en esta sesión.
* **Estado de validación:** Sintaxis verificada con `py_compile` en los siete módulos sin errores. Comprobación estática en ambas versiones: 1 constante `ESTADOS_RESTAURACION`, 1 definición de `_pedir_estado_restauracion`, 1 llamada desde `restaurar_modelo_seleccionado`, 1 bloque de `Radiobutton`, cierre con `Escape`, `UPDATE` con `estado_de_almacen = %s` y mensaje "restaurado con estado". No quedan referencias a `test_panel_admin` ni a `test_main` en ningún módulo, y no quedan archivos `test_*.py` ni cachés `test_*.pyc`. **Pendiente la prueba visual del usuario en la aplicación.**

### [Fecha: 10/11/2026] - Manual de usuario reconstruido con imágenes explicativas
* **Descripción:** Se detectó que `MANUAL_DE_USUARIO.md` ya no estaba presente en el proyecto (había sido creado el 09/11/2026). A solicitud del usuario se reconstruyó el manual completo en español, orientado al usuario final, con 17 secciones y 428 líneas: introducción, requisitos, acceso (login, Enter, registro y recuperación), pantalla principal, tablas/búsqueda/filtros, CRUD, ajuste de stock, importación/exportación CSV, panel de administrador, colores y estados, ventana de Protocolos, atajos de teclado, validaciones, solución de problemas, buenas prácticas y glosario. Se generaron **8 imágenes PNG explicativas** en `manual_img/` (acceso, pantalla principal, CRUD, stock, CSV, admin, estados y atajos), creadas como esquemas ilustrativos mediante HTML + Chrome en modo headless, sin librerías externas y sin ejecutar la aplicación ni tocar la base de datos. Las fuentes HTML quedaron en `manual_img/fuentes/` para futuras ediciones.
* **Archivos Creados / Modificados:**
  * `MANUAL_DE_USUARIO.md` (reconstruido)
  * `manual_img/01_acceso.png` a `08_atajos.png` (8 imágenes)
  * `manual_img/fuentes/*.html` (fuentes editables de las imágenes)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. No se abrió conexión ni se ejecutó la aplicación; las imágenes se generaron desde HTML local.
* **Estado de validación:** Se verificaron los 8 enlaces de imagen del manual (todos existen y tienen contenido) y se revisaron visualmente varias imágenes renderizadas. El manual incluye las funciones recientes: Enter global, ventana de Protocolos y columna MODELOS.

### [Fecha: 10/11/2026] - Atajo Enter global en el login, registro y recuperación (modular y monolítico)
* **Descripción:** Se amplió la función de la tecla **Enter** en ambas versiones de la aplicación. En el login, `<Return>` quedó enlazado a la ventana raíz mediante `_on_enter_login()`, de modo que inicia sesión desde cualquier widget (campo Usuario, Contraseña o botones) y no solo desde los campos de texto. Se añadió `focus_set()` en el campo Usuario para escribir directamente al abrir la ventana y se eliminaron los dos enlaces individuales de los `Entry` para evitar la doble ejecución; el manejador devuelve `"break"`. Al iniciar sesión correctamente se ejecuta `unbind("<Return>")` sobre la raíz para que el atajo no interfiera con el inventario. En las ventanas de **Registrar Nuevo Usuario** y **Recuperar Contraseña** se añadieron `_on_enter_registro()` y `_on_enter_recuperar()` enlazados a sus respectivos `Toplevel`, con foco automático en el primer campo, para enviar el formulario con Enter.
* **Archivos Modificados / Eliminados:**
  * `auth.py` (enlace global del login, tres manejadores y foco automático)
  * `sistema de inventario.py` (los mismos cambios adaptados a `self.root`)
  * `memory.md` (Memoria del sistema)
  * `test_auth.py`, `test_main.py`, `test_sistema_inventario.py` (copias temporales eliminadas, incluidas sus cachés)
* **Estado de la Base de Datos:** Sin cambios ni consultas ejecutadas durante el desarrollo.
* **Estado de validación:** Sintaxis verificada con `py_compile` en los siete módulos. Comprobación estática en ambas versiones: 0 enlaces `<Return>` individuales en los campos del login, 1 enlace global, 1 `unbind` al entrar, 1 enlace en cada diálogo, los tres manejadores definidos y todos devuelven `"break"`. **El usuario probó la función en ejecución real y confirmó que funciona (10/11/2026).**

### [Fecha: 10/11/2026] - Datos de prueba temporales insertados en las tablas del inventario
* **Descripción:** A solicitud explícita del usuario y con autorización previa ("Autorizar como temporales"), se insertaron datos ficticios para poder probar el desplazamiento de las tablas. Se añadieron 15 filas en `marcas` (`ZZ_PRUEBA_MARCA_01` a `_15`), 15 en `productos` (`ZZ_PRUEBA_PRODUCTO_01` a `_15`), 15 en `modelos` (`ZZ_PRUEBA_MODELO_01` a `_15`, seriales `ZZP-0001` a `ZZP-0015`, estado Disponible), 15 en `proveedores` (`ZZ_PRUEBA_PROVEEDOR_01` a `_15`) y 6 en `usuarios` (`zz_prueba01` a `zz_prueba06`, contraseña `Prueba2026`). Como el usuario indicó que 15 filas no bastaban para probar la barra, se añadieron después 100 filas más en cada tabla de inventario (`_100` a `_199` / seriales `ZZP-0100` a `ZZP-0199`) y 50 usuarios más (`zz_prueba050` a `zz_prueba099`). Todo se ejecutó en transacciones independientes con `commit` y `rollback` automático ante error. No se modificó ni eliminó ningún registro existente ni el esquema.
* **Archivos Creados / Modificados:**
  * `respaldo_datos_prueba_20261110.txt` (respaldo previo de las cinco tablas afectadas)
  * `_limpiar_datos_prueba.py` (script de limpieza de los datos temporales)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Solo inserciones. Conteos después de ambas cargas: `marcas` 4→119, `modelos` 29→144, `productos` 13→128, `proveedores` 1→116, `usuarios` 6→62. IDs creados en la primera carga: marcas 6-20, productos 14-28, modelos 43-57, proveedores 2-16, usuarios 7-12; en la segunda carga se añadieron 100 marcas, 100 productos, 100 modelos, 100 proveedores y 50 usuarios adicionales. Sin cambios de esquema y sin afectar filas reales.
* **Estado de validación:** Verificación con `SELECT` (solo lectura) de los conteos y de los modelos/usuarios de prueba. Los datos son identificables por el prefijo `ZZ_PRUEBA_` / `zz_prueba`. **Limpieza ejecutada el 10/11/2026 a pedido del usuario:** se eliminaron 115 modelos, 115 productos, 115 proveedores, 115 marcas y 56 usuarios de prueba, en una transacción confirmada; los conteos volvieron al estado original (`marcas` 4, `modelos` 29, `productos` 13, `proveedores` 1, `usuarios` 6). Después se borraron `_limpiar_datos_prueba.py` y `respaldo_datos_prueba_20261110.txt`.

### [Fecha: 10/11/2026] - Ventana de Protocolos de uso integrada en el monolítico y sincronización final
* **Descripción:** Se portó a `sistema de inventario.py` la funcionalidad **Protocolos** que existía únicamente en el modular. Se añadió el método `mostrar_protocolos()` (ventana modal `Toplevel` de 760x620 centrada, título "Protocolos de Uso del Sistema de Inventario", área de texto de solo lectura con barra de desplazamiento, botón **Cerrar** y cierre con la tecla **Esc**) con las 11 secciones del modular (acceso y seguridad, antes de operar, registro de datos, asignación de modelos y notas, modificación, eliminación, control de stock, importación CSV, exportación CSV, administración e incidentes y respaldos). Se añadió el botón morado **"📘 Protocolos"** (`#6f42c1`) en la barra superior, entre "Limpiar" y el contador. Además se alinearon los mensajes de `procesar_ajuste_stock()` con el modular: aviso específico cuando la cantidad es menor o igual a cero, error de formato diferenciado, título "Error de Stock Insuficiente" con salto de línea, mensaje de éxito "Operación realizada correctamente" y error de base de datos más descriptivo. No se duplicó el guard `tipo in ("entrada", "salida")` porque el monolítico ya lo tenía y era el modular el que carecía de él.
* **Archivos Modificados / Eliminados:**
  * `sistema de inventario.py` (método `mostrar_protocolos`, botón y mensajes de ajuste de stock)
  * `test_sistema_inventario.py` (copia temporal de staging, eliminada tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La ventana de protocolos solo muestra texto y no abre conexión ni ejecuta consultas. Los ajustes de stock solo cambian mensajes; la consulta `UPDATE` parametrizada ya existente no se modificó.
* **Estado de validación:** Sintaxis verificada con `py_compile` en los siete módulos. En la copia temporal se comprobó estáticamente la existencia del método, el botón y su `command`, las 11 secciones, el cierre con `Esc` y la igualdad del método con el del modular tras adaptar `self.app.root` a `self.root`. La copia fue aprobada por el usuario y el archivo definitivo quedó con **hash SHA-256 idéntico** al de la copia probada (`DA20648C...E875`); la temporal se eliminó y no quedan archivos `test_*.py` en el proyecto.

### [Fecha: 09/11/2026] - Contador de modelos por marca replicado en el monolítico
* **Descripción:** Se replicó en `sistema de inventario.py` la columna virtual **MODELOS** de la tabla marcas, con el mismo método `_agregar_contador_modelos_marcas()`, las llamadas en `cargar_datos` y `filtrar_datos`, el ancho de columna de 90 px y el conteo de modelos activos normalizando mayúsculas, espacios y guiones (por ejemplo, `TP-LINK` y `TP LINK`). El método quedó idéntico al integrado previamente en el modular.
* **Archivos Modificados / Eliminados:**
  * `sistema de inventario.py` (método, llamadas y ancho de columna)
  * `test_sistema_inventario.py` (copia temporal eliminada tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. Solo consultas `SELECT` de lectura.
* **Estado de validación:** Sintaxis verificada con `py_compile`; prueba con conexión real que comparó la suma de contadores con el total de modelos activos (MERCUSYS 6, TP LINK 8, C DATA 4, HUAWEI 9; total 27) y confirmó que se excluye el modelo archivado ID 32. El usuario probó la copia temporal y confirmó que funciona. El archivo definitivo quedó con hash idéntico a la copia probada.

### [Fecha: 09/11/2026] - Contador de modelos por marca en la tabla marcas
* **Descripción:** Se agregó a la tabla **marcas** una columna virtual **MODELOS** que muestra cuántos modelos activos existen en la tabla `modelos` para cada marca. El conteo se calcula con una consulta de solo lectura agrupada por el nombre de la marca normalizado (mayúsculas, sin espacios ni guiones), de modo que variantes como `TP-LINK` y `TP LINK` se contabilizan juntas. Se añadió el método `_agregar_contador_modelos_marcas()` y su llamada en `cargar_datos` y `filtrar_datos`; la columna se agrega al final del Treeview, se puede ordenar y se incluye al exportar CSV. El ancho de la columna se fijó en 90 px.
* **Verificación de datos (solo lectura):** MERCUSYS 6, TP LINK 8, C DATA 4 y HUAWEI 10; la suma (28) coincide con el total de modelos activos.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (nuevo método, llamadas en carga/filtrado y ancho de columna)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `MANUAL_DE_USUARIO.md` (descripción de la columna MODELOS)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. Solo se ejecutaron consultas `SELECT` de lectura; no se modificó el esquema ni los datos.
* **Estado de validación:** Sintaxis verificada con `py_compile`; prueba con conexión real que comprobó las columnas, los índices, los conteos por marca, la suma total y la idempotencia del método. El usuario probó la copia temporal y confirmó que funciona. El archivo definitivo quedó con hash idéntico a la copia probada.

### [Fecha: 09/11/2026] - Sección de asignación de modelos y notas en la ventana de protocolos
* **Descripción:** Se agregó a la ventana de protocolos la sección **"4. ASIGNACIÓN DE MODELOS Y NOTAS"** y se renumeraron las secciones siguientes (ahora son 11 en total). La sección indica que, cuando un modelo esté en estado **Asignado**, se deben completar siempre los **Datos del Asignado**; que si la asignación es de la empresa **FAROCA** se escriba primero el nombre de la empresa y luego el de la persona (ejemplo: `FAROCA - Juan Pérez`); que en los demás casos se registre la persona o área responsable; y que se recomienda usar las notas del modelo (**Motivo de Daño**, **Nota de Disponible** y **Datos del Asignado**) de forma clara y actualizada para facilitar la trazabilidad.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (texto de la ventana de protocolos)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `MANUAL_DE_USUARIO.md` (reglas de asignación y notas)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios; solo se modificó texto de interfaz.
* **Estado de validación:** Sintaxis verificada con `py_compile`; comprobación de las 11 secciones y del contenido clave (Asignado, FAROCA, Datos del Asignado y notas). El usuario revisó la sección en la copia temporal y autorizó la integración. El archivo definitivo quedó con hash idéntico a la copia probada.

### [Fecha: 09/11/2026] - Ventana de protocolos de uso integrada en inventario_view.py
* **Descripción:** Se añadió el botón **"📘 Protocolos"** (morado #6f42c1) en la barra superior del inventario y el método `mostrar_protocolos()` en `PanelInventario`. Abre una ventana modal (`Toplevel`) centrada de 760x620 con el título "Protocolos de Uso del Sistema de Inventario", un área de texto de solo lectura con barra de desplazamiento, botón **Cerrar** y cierre con la tecla **Esc**. El contenido incluye diez secciones: acceso y seguridad, antes de operar, registro de datos, modificación, eliminación, control de stock, importación CSV, exportación CSV, administración e incidentes y respaldos. Está disponible para todos los usuarios durante la sesión.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (botón y método `mostrar_protocolos`)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `MANUAL_DE_USUARIO.md` (se menciona el botón de protocolos)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La ventana solo muestra texto y no abre conexión ni ejecuta consultas.
* **Estado de validación:** Sintaxis verificada con `py_compile`; comprobación estática de la existencia del método, el botón, el comando asociado, las diez secciones y el cierre con Esc. El usuario probó la copia temporal y confirmó que funciona correctamente. El archivo definitivo quedó con hash idéntico a la copia probada.

### [Fecha: 09/11/2026] - Manual de usuario creado
* **Descripción:** Se creó `MANUAL_DE_USUARIO.md`, un manual en español orientado al usuario final. Explica el inicio de sesión, registro y recuperación de contraseña, el uso de las pestañas, la gestión de las cuatro tablas, búsqueda y filtros, stock bajo, ajuste rápido de stock, ficha detallada, alta/modificación/duplicado/eliminación con motivo, importación y exportación CSV, panel de administrador (historial, usuarios y modelos eliminados), validaciones, solución de problemas y recomendaciones. El contenido se redactó tomando como base las pantallas y botones reales del código.
* **Archivos Creados / Modificados:**
  * `MANUAL_DE_USUARIO.md` (nuevo)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La creación del manual no abrió conexión ni ejecutó consultas.
* **Estado de validación:** Documento de solo lectura; no requiere pruebas funcionales.

### [Fecha: 09/11/2026] - Sincronización del monolítico con las funciones del modular
* **Descripción:** Se incorporaron en `sistema de inventario.py` todas las funcionalidades que ya existían en la versión modular y que faltaban en el monolítico: (1) validación de **campos en blanco** en `agregar_registro` y `modificar_registro`, con resaltado de campos y enfoque del primero vacío; (2) bloqueo de **registros idénticos/duplicados** antes del INSERT/UPDATE, excluyendo la propia fila en la modificación y comparando solo modelos activos; (3) cambio automático a **"Dañado"** al archivar un modelo en el mismo `UPDATE` del borrado lógico; (4) botones **"📤 Exportar CSV"** y métodos `exportar_historial_csv()` y `exportar_eliminados_csv()` en las pestañas administrativas, con `utf-8-sig`, delimitador `;`, nombre sugerido y auditoría; (5) color **rojo de "Dañado"** en la pestaña Modelos Eliminados; (6) protección en `cambiar_tabla` para no operar sobre `frame_ajuste_stock` si no existe. Los auxiliares `COLUMNAS_ESPECIALES_MODELOS`, `CAMPOS_PERMITIDOS_EN_BLANCO`, `_validar_campos_en_blanco`, `_enfocar_campo_vacio` y `_existe_registro_igual` ya habían sido portados al integrar la importación CSV.
* **Archivos Modificados / Eliminados:**
  * `sistema de inventario.py` (validaciones, duplicados, archivado a Dañado, exportaciones administrativas, color rojo y robustez)
  * `test_sistema_inventario.py` (copia temporal de staging, eliminada tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** La integración no modificó datos. Durante la prueba del usuario, las operaciones que este ejecutó (por ejemplo, archivar un modelo) sí aplicaron los cambios esperados en MySQL; el archivado deja el modelo en estado Dañado.
* **Estado de validación:** Sintaxis verificada con `py_compile`; pruebas automatizadas con objetos simulados superadas (blancos normales y condicionales, duplicados con NULL/filtro de activos/exclusión de ID, exportación CSV real con BOM, delimitador `;`, comillas y auditoría). El usuario probó la copia temporal y confirmó que funciona correctamente. El archivo definitivo quedó con **hash idéntico** a la copia probada y la temporal fue eliminada.

### [Fecha: 09/11/2026] - Importación CSV integrada y limpieza de copias temporales
* **Descripción:** Se integró en los archivos definitivos la funcionalidad "📥 Importar CSV" que existía únicamente en las copias temporales de prueba. En `inventario_view.py` se añadieron la importación estándar `io`, el botón "📥 Importar CSV" (naranja #fd7e14) junto a "📤 Exportar CSV" y el método `importar_csv()`. En `sistema de inventario.py` se aplicó lo mismo y, además, se portaron los auxiliares que el método requiere y que aún no existían en el monolítico: atributos `COLUMNAS_ESPECIALES_MODELOS` y `CAMPOS_PERMITIDOS_EN_BLANCO`, y métodos `_validar_campos_en_blanco`, `_enfocar_campo_vacio` y `_existe_registro_igual`. La importación lee CSV con delimitador automático (`;` o `,`), codificación tolerante (`utf-8-sig` y respaldo `latin-1`), valida encabezados/columnas obligatorias, campos en blanco, tipos numéricos y duplicados, informa filas rechazadas y registra la operación en auditoría.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (import `io`, botón y método `importar_csv`)
  * `sistema de inventario.py` (import `io`, botón, método `importar_csv` y auxiliares de validación)
  * `test_inventario_view.py`, `test_main.py`, `test_sistema_inventario.py` (eliminados)
  * `test_papelera\` y `__pycache__\` (eliminados)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios durante la integración ni la limpieza. El método solo ejecuta `INSERT` cuando el usuario lo utiliza desde la aplicación; en esta sesión no se abrió ninguna conexión ni se ejecutó consulta alguna.
* **Estado de validación:** Sintaxis verificada con `py_compile` en los siete módulos tras la integración y tras la limpieza. El `importar_csv()` integrado quedó **idéntico** al de las copias probadas en ambos archivos. Se comprobó que no hay referencias externas a los archivos de prueba y que todas las funciones/atributos requeridos existen en `PanelInventario` y `SistemaInventario`. **El usuario probó la importación con un CSV real y confirmó que funciona correctamente (validación visual superada el 09/11/2026).**

### [Fecha: 06/11/2026] - Exportación CSV en Historial de Cambios y Modelos Eliminados integrada en panel_admin.py
* **Descripción:** Se añadió la exportación a CSV en las dos pestañas administrativas, usando el mismo patrón aprobado del inventario. En "Historial de Cambios" se agregó el botón "📤 Exportar CSV" (verde #20c997) junto a "Actualizar Historial" y el método `exportar_historial_csv()`; en "Modelos Eliminados" se agregó el mismo botón junto a "Actualizar Lista" y el método `exportar_eliminados_csv()`. Ambos exportan exactamente las columnas y filas visibles del respectivo Treeview, con delimitador `;`, codificación `utf-8-sig` (BOM), nombre sugerido `historial_AAAAMMDD_HHMM.csv` / `modelos_eliminados_AAAAMMDD_HHMM.csv`, diálogo "Guardar como", registro en auditoría y avisos controlados si no hay datos o falla la escritura. Se añadieron las importaciones estándar `csv`, `filedialog` y `datetime`.
* **Archivos Modificados / Eliminados:**
  * `panel_admin.py` (importaciones, botones y métodos de exportación en ambas pestañas)
  * `test_panel_admin.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. Las exportaciones solo leen lo ya cargado en pantalla y escriben archivos locales; lo único que se registra es la anotación de auditoría.
* **Estado de validación:** Sintaxis verificada con `py_compile`; pruebas automatizadas con Treeview simulado de ambas exportaciones (BOM, delimitador `;`, encabezados, cantidad de filas, escape de punto y coma, auditoría y aviso "Sin datos") superadas; el módulo definitivo quedó con hash idéntico a la copia probada. Integración aprobada por el usuario.

### [Fecha: 06/11/2026] - Color rojo de "Dañado" en la pestaña Modelos Eliminados integrado en panel_admin.py
* **Descripción:** Se añadió a la pestaña "Modelos Eliminados" el mismo color rojo que usa el inventario activo para el estado Dañado (`background="#ff1504"`, `foreground="#000000"`). En `_construir_pestana_modelos_eliminados` se configuró el tag `Dañado` del `tree_eliminados`, y en `cargar_modelos_eliminados` se ubica el índice de la columna `estado_de_almacen` y se inserta cada fila con `tags=("Dañado",)` cuando su estado es Dañado. Las filas con otros estados permanecen sin color. Integración aprobada por el usuario tras la prueba en copia temporal.
* **Archivos Modificados / Eliminados:**
  * `panel_admin.py` (tag de color y asignación de etiquetas al cargar la lista)
  * `test_panel_admin.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios; el color se calcula en la interfaz a partir del estado leído.
* **Estado de validación:** Sintaxis verificada con `py_compile`; el módulo definitivo quedó con hash idéntico a la copia probada (el usuario la validó visualmente con el modelo archivado ID 17, estado Dañado).

### [Fecha: 06/11/2026] - Corrección retroactiva del estado de modelos archivados (verificado, sin cambios netos)
* **Descripción:** Se intentó alinear los modelos archivados con la regla "archivado = Dañado". Se guardó respaldo en `respaldo_modelos_archivados_20261106.txt`. Al ejecutar la corrección, el `UPDATE` afectó 0 filas: entre la consulta inicial (7 archivados con `Disponible`) y la ejecución, el usuario restauró 6 modelos desde la app, y el único archivado restante (ID 17 'MINI ADSS') ya tenía estado `Dañado`. Estado final verificado: 27 activos (20 Disponible, 4 Asignado, 3 Dañado) y 1 archivado (ID 17, Dañado).
* **Archivos Modificados / Eliminados:**
  * `respaldo_modelos_archivados_20261106.txt` (nuevo, respaldo previo)
  * `_corregir_archivados.py`, `_consulta_archivados.py`, `_estado_actual.py` (scripts temporales eliminados)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios netos. El `UPDATE` de corrección no modificó filas porque el estado ya era correcto.
* **Estado de validación:** Verificación con `SELECT` (solo lectura) del estado por agrupación y de los archivados.

### [Fecha: 06/11/2026] - Cambio automático a "Dañado" al archivar un modelo integrado en inventario_view.py
* **Descripción:** Se modificó `eliminar_registro()` en `inventario_view.py` para que, al archivar un modelo (borrado lógico), el mismo `UPDATE` marque `eliminado = 1`, guarde el `motivo_eliminacion` y cambie automáticamente `estado_de_almacen = 'Dañado'`. Todo ocurre en una única consulta y transacción: si falla, el modelo no se archiva ni cambia de estado. Las demás tablas (borrado físico) no se modificaron. Nota: la restauración desde el panel administrativo no revierte el estado (queda `Dañado`), salvo que se solicite lo contrario.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (consulta de borrado lógico de modelos)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni datos durante el desarrollo. El efecto en datos ocurre solo cuando el usuario elimina un modelo desde la aplicación.
* **Estado de validación:** Sintaxis verificada con `py_compile`; el módulo integrado quedó con hash idéntico a la copia de prueba. Integración aprobada explícitamente por el usuario, quien indicó que ya estaba validada.

### [Fecha: 06/11/2026] - Asignación aleatoria de lotes 1-5 en todos los modelos (solicitado por el usuario)
* **Descripción:** A solicitud explícita del usuario y con autorización previa ("Permite"), se asignó un número de lote aleatorio entre 1 y 5 a los 28 modelos de la tabla, sobrescribiendo también los lotes existentes que no seguían la regla (IDs 40 y 41 tenían `'12'`). Se guardó respaldo previo en `respaldo_modelos_lotes_20261106.txt` (id y lote anteriores) y se ejecutó en una única transacción con `rollback` automático ante error. No se modificó ninguna otra columna.
* **Archivos Modificados / Eliminados:**
  * `respaldo_modelos_lotes_20261106.txt` (nuevo, respaldo de los lotes anteriores)
  * `_actualizar_lotes.py` y `_analisis_lotes.py` (scripts temporales eliminados)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** 28 filas de `modelos` con `lote` actualizado a valores aleatorios de `'1'` a `'5'`. Sin cambios de esquema.
* **Estado de validación:** Verificación posterior con `SELECT`: los 28 registros quedaron con lote entre 1 y 5 (comprobación automática superada). Se puede revertir con el respaldo guardado.

### [Fecha: 06/11/2026] - Carga de fechas aleatorias y estado Disponible en modelos sin fecha (solicitado por el usuario)
* **Descripción:** A solicitud explícita del usuario y con autorización previa ("Permite"), se actualizaron los modelos que no tenían fecha real: se asignó una fecha aleatoria entre el 01/10/2026 y el 30/11/2026 (formato DD/MM/AAAA) a los 26 registros sin fecha, tratando como "sin fecha" los valores NULL, vacíos y el texto literal `'None'`. Además se asignó `estado_de_almacen = 'Disponible'` solo donde el estado estaba vacío/NULL (11 filas), conservando los estados `Asignado` (4) y `Dañado` (3). **No se tocaron** los IDs 12 (`14/10/2026`) y 17 (`14/10/2025`), que ya tenían fecha. Todo se ejecutó en una única transacción con `rollback` automático ante error y con respaldo previo en `respaldo_modelos_20261106.txt` (id, fecha y estado anteriores).
* **Archivos Modificados / Eliminados:**
  * `respaldo_modelos_20261106.txt` (nuevo, respaldo de los valores anteriores para revertir)
  * `_actualizar_fechas_modelos.py` y `_analisis_fechas.py` (scripts temporales eliminados)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** 26 filas de `modelos` con `fecha_movimiento` actualizada a fechas aleatorias de octubre/noviembre de 2026; 11 filas con `estado_de_almacen` cambiado de vacío a `'Disponible'`. La fecha real de los IDs 12 y 17 quedó intacta. No se modificó el esquema.
* **Estado de validación:** Verificación posterior mediante `SELECT`: los 28 modelos tienen ahora fecha; las fechas aleatorias quedan dentro del rango solicitado; los estados `Asignado` y `Dañado` se conservaron. Se puede revertir usando el respaldo guardado.

### [Fecha: 06/11/2026] - Verificación del bloqueo de duplicados frente al campo serial (sin cambios de código)
* **Descripción:** El usuario precisó la regla de duplicados: se permite guardar cuando la fila coincide en todos los campos y solo cambia el `serial`; se bloquea únicamente si la fila es idéntica incluyendo el serial. Se consultó el esquema real (solo lectura, `DESCRIBE`) y se confirmó que `serial` es `varchar(45)` en la tabla `modelos` y está visible en el formulario (no se oculta como clave foránea). Por ello, la comparación actual (`_existe_registro_igual`) ya incluye el serial y cumple la regla sin necesidad de cambios. Se verificó en vivo con lecturas sobre el modelo ID 4 (serial `TP-0.250`): serial distinto → permitido; fila totalmente idéntica → bloqueada (ID 4); edición de la propia fila sin cambios → permitida.
* **Archivos Modificados / Eliminados:**
  * `memory.md` (Memoria del sistema)
  * `_describir_tablas.py` y `_verificar_serial.py` (scripts temporales de consulta/verificación eliminados)
* **Estado de la Base de Datos:** Sin cambios. Todas las consultas fueron de solo lectura (`DESCRIBE` y `SELECT`); no se ejecutó INSERT, UPDATE ni DELETE.
* **Estado de validación:** Regla comprobada contra datos reales; el código definitivo no requirió modificaciones.

### [Fecha: 06/11/2026] - Bloqueo de campos en blanco y registros idénticos integrado en inventario_view.py
* **Descripción:** Se implementó en `inventario_view.py` (módulo utilizado por `main.py`) el bloqueo del guardado con datos en blanco y de registros idénticos, aplicado en `agregar_registro` y `modificar_registro`. Reglas: (1) `Campos incompletos` — ningún campo del formulario de las tablas marcas, productos, proveedores ni los campos generales de modelos puede quedar en blanco; el aviso lista los campos, los resalta en rojo y posiciona el cursor en el primero; (2) los campos condicionales de modelos (`lote`, `nota_disponible`, `nota_dano`, `nota_asignado`) solo se exigen cuando su marco está visible en pantalla según el estado de almacén; (3) por decisión del usuario, "Motivo de Daño" (`nota_dano`) y "Datos del Asignado" (`nota_asignado`) pueden quedar en blanco sin bloquear (constante `CAMPOS_PERMITIDOS_EN_BLANCO`); (4) `Registro duplicado` — antes de INSERT/UPDATE se ejecuta una consulta de solo lectura (`SELECT ... LIMIT 1`) que compara TODOS los valores de la fila con la tabla, tolerando NULL en ambas filas; en modificación se excluye la propia fila editada (guardar sin cambios sigue funcionando) y en modelos solo se comparan filas activas (`eliminado = 0` o NULL). Métodos nuevos: `COLUMNAS_ESPECIALES_MODELOS` (atributo de clase), `CAMPOS_PERMITIDOS_EN_BLANCO`, `_validar_campos_en_blanco`, `_enfocar_campo_vacio` y `_existe_registro_igual`. El guardado aborta antes de escribir cualquier dato y la validación de blancos ocurre antes de abrir la conexión.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (nuevos atributos y métodos, validación de blancos y bloqueo de duplicados en agregar/modificar)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni de datos. La comprobación de duplicados y la validación solo leen; los bloqueos ocurren antes del INSERT/UPDATE y la validación de blancos antes de abrir la conexión.
* **Estado de validación:** El usuario probó la funcionalidad en las copias temporales y la aprobó (con el ajuste posterior de permitir blancos en nota_dano y nota_asignado). Sintaxis verificada con `py_compile`; prueba lógica automatizada con objetos simulados (blancos en tabla normal, condicionales de modelos visibles/ocultos, SQL de duplicados con tolerancia a NULL, exclusión de ID y filtro de activos) superada; el módulo integrado quedó con hash idéntico a la copia probada. Copias temporales eliminadas y proyecto ordenado.

### [Fecha: 06/11/2026] - Exportación a CSV integrada en el módulo modular usado por main.py
* **Descripción:** Se replicó en `inventario_view.py` (módulo que utiliza `main.py`) la exportación a CSV ya probada en el monolítico. Cambios aplicados: importaciones estándar `csv`, `from tkinter import filedialog, messagebox, ttk` (ampliada) y `from datetime import datetime`; botón "📤 Exportar CSV" (verde #20c997) en la fila de acciones junto a "Limpiar Campos"; método `exportar_csv()` en la clase `PanelInventario`, verificado idéntico al del monolítico. La exportación vuelca exactamente las columnas y filas visibles del Treeview (respeta filtros avanzados, stock bajo, búsqueda y orden de columnas), con delimitador `;`, codificación `utf-8-sig` (BOM), nombre sugerido `tabla_AAAAMMDD_HHMM.csv`, diálogo "Guardar como", registro en auditoría y avisos controlados. El usuario probó el flujo en las copias temporales y aprobó la integración.
* **Archivos Modificados / Eliminados:**
  * `inventario_view.py` (importaciones, botón de exportación y método `exportar_csv`)
  * `test_inventario_view.py` y `test_main.py` (copias temporales eliminadas tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni de datos. La exportación solo lee los datos ya cargados en la interfaz y escribe un archivo local; únicamente se genera la anotación de auditoría de la exportación.
* **Estado de validación:** El usuario probó la funcionalidad en las copias temporales (`test_main.py` + `test_inventario_view.py`) y aprobó la integración. Sintaxis verificada con `py_compile`; el método integrado se comparó con la copia probada y es idéntico. Copias temporales eliminadas, proyecto ordenado.

### [Fecha: 05/11/2026] - Verificación en vivo de la aplicación modular (main.py)
* **Descripción:** Se comprobó que la aplicación modular ya contenía la misma funcionalidad que el monolito: comparación normalizada de los métodos `_confirmar_eliminacion`, `eliminar_registro`, `cargar_modelos_eliminados` y `restaurar_modelo_seleccionado` entre `inventario_view.py` / `panel_admin.py` y `sistema de inventario.py` (resultado: idénticos), por lo que no fue necesario aplicar cambios de código. Se ejecutó `main.py` con login real (`faroca`), se borró lógicamente el modelo ID 19 con motivo y se restauró desde la pestaña "Modelos Eliminados".
* **Archivos Modificados:**
  * `memory.md` (Memoria del sistema) — sin cambios de código en esta verificación
* **Estado de la Base de Datos:** Sin cambios netos. Durante la prueba el modelo ID 19 se archivó (`eliminado = 1`, motivo "prueba modular") y se restauró (`eliminado = 0`, motivo `NULL`). Queda 1 registro archivado (ID 13 'ADSS'), igual que antes de la prueba.
* **Estado de validación:** La app modular mostró 25 modelos activos, excluyendo el archivado; tras el borrado quedó en 24 y el registro pasó a `eliminado = 1`. La pestaña "Modelos Eliminados" no se refresca automáticamente tras el borrado (requiere pulsar "Actualizar Lista", comportamiento existente también en el monolito); al actualizar listó los IDs 19 y 13. La restauración devolvió el modelo a la vista (25 filas) y la auditoría registró "Restauró el modelo ID #19 desde el panel de administración". `py_compile` sin errores en los seis módulos y en el monolito.

### [Fecha: 05/11/2026] - Borrado lógico con motivo y pestaña "Modelos Eliminados" integrados en el monolítico
* **Descripción:** Se replicó en `sistema de inventario.py` la misma funcionalidad de la versión modular: eliminación de modelos con nota/motivo obligatorio y pestaña administrativa "Modelos Eliminados" con restauración. Cambios aplicados: `inicializar_sistema_usuarios` añade las columnas `eliminado` (TINYINT(1) DEFAULT 0) y `motivo_eliminacion` (TEXT) a la tabla `modelos`; `es_columna_foranea` oculta ambas columnas en la tabla y en el formulario; `_construir_condiciones` añade `(eliminado = 0 OR eliminado IS NULL)` para mostrar solo modelos activos; `_confirmar_eliminacion` ahora devuelve (confirmado, motivo), incluye el campo "Nota con el motivo de eliminación (Obligatorio)" y mantiene el botón deshabilitado hasta marcar la casilla y escribir el motivo; `eliminar_registro` ejecuta `UPDATE modelos SET eliminado = 1, motivo_eliminacion = %s` para modelos y `DELETE` físico para las demás tablas, con auditoría del motivo; se añadió la pestaña "Modelos Eliminados" (con "Actualizar Lista" y "↺ Restaurar Modelo") y los métodos `cargar_modelos_eliminados` y `restaurar_modelo_seleccionado`, que adaptan las llamadas a `self.conectar_db()`.
* **Archivos Modificados:**
  * `sistema de inventario.py` (columnas, columnas ocultas, filtro de activos, confirmación con motivo, borrado lógico, pestaña y métodos de restauración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Al ejecutar la aplicación se crearon las columnas `eliminado` (`tinyint(1)`, default 0) y `motivo_eliminacion` (`text`) en `modelos`. Durante la prueba en vivo se archivó realmente el modelo ID 19 ('CDT') con el motivo "x" y después se restauró desde la propia pestaña 'Modelos Eliminados', quedando activo de nuevo; el modelo ID 13 ('ADSS') ya estaba archivado antes de esta prueba. También se ejecutó un `UPDATE` de prueba dentro de una transacción que se revirtió (`rollback`), sin dejar cambios.
* **Estado de validación:** Sintaxis verificada con `py_compile`. Los métodos de inventario se incorporaron extrayéndolos del módulo modular ya probado (`inventario_view.py`). Se probaron con conexión simulada la carga de modelos eliminados (encabezados, filas y consulta `WHERE eliminado = 1`), la restauración (`UPDATE ... eliminado = 0`, confirmación, auditoría y recarga de la tabla), el borrado lógico con motivo y el borrado físico de las demás tablas, además del ocultamiento de las columnas de control. Finalmente se ejecutó la aplicación real: arrancó sin errores, creó las columnas y registró en la auditoría "Eliminó el modelo ID 19 ('CDT'). Motivo: x", dejando 24 modelos activos de 26; la consulta de la pestaña 'Modelos Eliminados' devuelve correctamente los IDs 19 y 13 con sus motivos. La restauración se probó en vivo con la aplicación real: inicio de sesión como `faroca`, la pestaña listaba los IDs 19 y 13, se seleccionó el 19 y se ejecutó '↺ Restaurar Modelo', que devolvió el modelo a `eliminado = 0` / `motivo_eliminacion = NULL`, lo retiró de la pestaña (quedó solo el ID 13) y registró en la auditoría "Restauró el modelo ID #19 desde el panel de administración".

### [Fecha: 05/11/2026] - Exportación a CSV integrada en el monolítico
* **Descripción:** Se incorporó en `sistema de inventario.py` la exportación de la tabla visible a formato CSV compatible con Excel, usando exclusivamente los módulos estándar `csv` y `tkinter.filedialog`. Se añadió el botón "📤 Exportar CSV" (verde #20c997) en la fila de acciones del inventario, junto a "Limpiar Campos", y el método `exportar_csv()` en la clase `SistemaInventario`. La exportación vuelca exactamente las columnas y filas visibles del Treeview, de modo que respeta los filtros avanzados, el filtro de stock bajo, la búsqueda rápida y el orden de columnas aplicado. Se usa delimitador `;`, codificación `utf-8-sig` (BOM) para que Excel reconozca acentos y la Ñ, nombre sugerido `tabla_AAAAMMDD_HHMM.csv` y diálogo "Guardar como". Cada exportación se registra en la auditoría con la tabla, la cantidad de registros y la ruta; si no hay filas visibles se muestra un aviso y los errores de escritura se informan en un mensaje controlado. No se modificó ninguna otra función del archivo.
* **Archivos Modificados / Eliminados:**
  * `sistema de inventario.py` (imports `csv` y `filedialog`, botón de exportación y método `exportar_csv`)
  * `test_sistema_inventario.py` (copia temporal eliminada tras la integración)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La exportación solo lee los datos ya cargados en la interfaz y escribe un archivo local; no abre conexiones ni ejecuta consultas. No se estableció conexión con MySQL durante el desarrollo.
* **Estado de validación:** Sintaxis verificada con `py_compile`. Tras la integración, el archivo definitivo quedó idéntico a la copia probada. Se ejecutó el método con un Treeview simulado: BOM presente, delimitador `;`, comillas solo en valores que contienen `;`, celdas vacías para `None`, entrada en el log de auditoría y aviso "Sin datos" con la tabla vacía. Pendiente la prueba visual del usuario en la aplicación.

### [Fecha: 05/11/2026] - Cierre del staging de borrado lógico: código verificado en los módulos principales y pruebas eliminadas
* **Descripción:** Se verificó, mediante comparación exacta de los métodos implicados (`_confirmar_eliminacion` y `eliminar_registro`), que el código probado en las copias temporales ya está integrado en los módulos definitivos que utiliza `main.py`: borrado lógico de modelos con motivo obligatorio, ocultamiento de las columnas `eliminado` y `motivo_eliminacion`, filtrado de modelos activos en `_construir_condiciones`, pestaña "Modelos Eliminados" con restauración en el panel administrativo y creación de ambas columnas en `conexion_db.py`. La única diferencia pendiente era el docstring de `inicializar_sistema_usuarios`, que se alineó con la versión probada. Posteriormente se eliminaron los cuatro archivos temporales de prueba.
* **Archivos Modificados / Eliminados:**
  * `conexion_db.py` (docstring de `inicializar_sistema_usuarios`)
  * `test_main.py`, `test_conexion_db.py`, `test_inventario_view.py`, `test_panel_admin.py` (eliminados)
* **Estado de la Base de Datos:** Sin cambios ni ejecución de la aplicación. No se abrió ninguna conexión; la verificación fue estática sobre el código.
* **Estado de validación:** Sintaxis verificada con `py_compile` en `main.py`, `conexion_db.py`, `inventario_view.py`, `panel_admin.py`, `auth.py` y `filtros.py`, sin errores. Se comprobó que ningún módulo del proyecto importa ya los archivos de prueba. Queda pendiente que el usuario abra `main.py` y confirme el flujo en vivo, ya que la aplicación no se ejecutó para no alterar el esquema de la base de datos.

### [Fecha: 04/11/2026] - Últimos cambios integrados en el monolítico
* **Descripción:** Se incorporaron en `sistema de inventario.py` la validación estricta de campos numéricos antes de guardar y el borrado con confirmación reforzada con nombre del artículo, ya presentes en la aplicación modular. Se adaptaron las llamadas a `self.conectar_db()` y se conservaron las funciones de ajuste rápido de stock, duplicación y ficha detallada.
* **Archivos Modificados:**
  * `sistema de inventario.py` (validación numérica, metadatos de columnas y confirmación reforzada de borrado)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni de datos. La validación se ejecuta antes de abrir la conexión; el `DELETE` solo se ejecuta tras la confirmación explícita del usuario.
* **Estado de validación:** El usuario probó la copia temporal y aprobó su integración. Sintaxis verificada con `py_compile`; la validación numérica y la ventana modal de borrado se probaron de forma automatizada. Se eliminó el archivo temporal `test_sistema_inventario.py`.

### [Fecha: 04/11/2026] - Copia del monolítico sin las tres funciones recientes
* **Descripción:** Se creó `sistema de inventario_sin_cambios.py` como copia del archivo monolítico sin el ajuste rápido de stock, la duplicación de registros ni la ficha detallada por doble clic (cambios incorporados el 03/11/2026). La copia conserva el login, el CRUD, los filtros, el panel administrativo y el resto de funciones originales.
* **Archivos Creados / Modificados:**
  * `sistema de inventario_sin_cambios.py` (nuevo, 2033 líneas)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios. La copia no se ejecutó durante su creación; solo se verificó su sintaxis con `py_compile`.
* **Estado de validación:** Se comprobó que la copia solo contiene eliminaciones respecto al monolítico (0 líneas agregadas, 301 eliminadas), que no quedan referencias a las tres funciones y que `sistema de inventario.py` permanece intacto.

### [Fecha: 04/11/2026] - Borrado con confirmación reforzada integrado
* **Descripción:** Se reemplazó el `askyesno` genérico de `eliminar_registro` por una ventana modal de confirmación reforzada que muestra la tabla, el ID, el nombre del artículo y datos de contexto (stock, estado de almacén, lote, contacto o teléfono). El botón "Eliminar definitivamente" permanece deshabilitado hasta marcar la casilla de confirmación; Cancelar, la X de la ventana y la tecla Esc abortan la operación. Se añadió un mensaje específico cuando MySQL impide el borrado por claves foráneas y la auditoría registra ahora el nombre del artículo eliminado.
* **Archivos Modificados:**
  * `inventario_view.py` (métodos `_obtener_datos_confirmacion`, `_confirmar_eliminacion` y `eliminar_registro`)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni de datos durante el desarrollo. El nuevo flujo solo consulta (`SELECT`) antes de confirmar; el `DELETE` parametrizado se ejecuta únicamente tras la confirmación explícita del usuario.
* **Estado de validación:** El usuario probó la funcionalidad en la copia temporal y aprobó su integración. Sintaxis verificada con `py_compile`; la ventana modal se probó de forma automatizada (cancelar/confirmar) y la obtención del nombre con conexión simulada. Se eliminaron los archivos temporales `test_inventario_view.py` y `test_main.py`.

### [Fecha: 04/11/2026] - Validación estricta de campos numéricos integrada
* **Descripción:** Se incorporó en `inventario_view.py` la validación estricta de tipos numéricos antes de guardar, tanto en "Agregar Nuevo" como en "Modificar Seleccionado". A partir de los metadatos obtenidos con `DESCRIBE`, se validan columnas enteras (`tinyint`, `smallint`, `mediumint`, `int`, `bigint`), decimales (`decimal`, `numeric`), flotantes (`float`, `double`, `real`) y `bit`: formato, rango del tipo, límite de dígitos enteros y decimales, rechazo de negativos en columnas `UNSIGNED` y obligatoriedad de campos `NOT NULL` sin valor por defecto. Los campos inválidos se resaltan en rojo, se muestra un aviso en español, el cursor se posiciona en el primer campo inválido y no se ejecuta ninguna consulta.
* **Archivos Modificados:**
  * `inventario_view.py` (métodos `_regla_numerica`, `validar_campos_numericos`, `_marcar_campos_invalidos` y `_enfocar_campo`; llamadas en `agregar_registro` y `modificar_registro`; metadatos de columnas en `cambiar_tabla`)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios de esquema ni de datos. La validación se ejecuta antes de abrir la conexión; si hay errores, no se realiza ninguna consulta.
* **Estado de validación:** El usuario probó la funcionalidad en la copia temporal y aprobó su integración. Sintaxis verificada con `py_compile` y lógica comprobada de forma aislada con casos válidos e inválidos. Se eliminaron los archivos temporales `test_inventario_view.py` y `test_main.py`.

### [Fecha: 03/11/2026] - Integrar ficha detallada en el módulo principal
* **Descripción:** Se incorporó en `inventario_view.py` la ficha modal activada con doble clic, equivalente a la versión probada, mostrando todos los campos del registro y permitiendo desplazamiento en fichas extensas. La aplicación principal (`main.py`) usa este módulo.
* **Archivos Modificados:**
  * `inventario_view.py` (enlace de doble clic y ficha modal)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** La ficha solo consulta el registro seleccionado. No se modificó el esquema ni se ejecutó el lanzador.
* **Estado de validación:** El usuario confirmó que probó correctamente el doble clic en la aplicación principal. Se eliminaron los lanzadores temporales `test_main.py` y `test_inventario_view.py`.

### [Fecha: 03/11/2026] - Incorporar funciones recientes en el archivo monolítico
* **Descripción:** Se incorporaron en `sistema de inventario.py` las funciones existentes en el módulo principal: ajuste rápido de stock con entrada/salida y control de stock negativo, duplicación de registros y ficha detallada mediante doble clic.
* **Archivos Modificados:**
  * `sistema de inventario.py` (funciones de inventario)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** El ajuste de stock actualiza el stock de productos mediante consulta parametrizada; la ficha y duplicación leen datos. No se modificó el esquema. La aplicación no se ejecutó.
* **Estado de validación:** Sintaxis correcta y métodos/enlaces de interfaz comprobados de forma estática. No se ejecutó la aplicación.

### [Fecha: 03/11/2026] - Función de Duplicar / Clonar Registro integrada en inventario_view.py
* **Descripción:** Se integró formalmente en `inventario_view.py` la funcionalidad de duplicar o clonar un registro seleccionado. Se añadió el método `duplicar_registro` en la clase `PanelInventario` y el botón "📋 Duplicar Seleccionado" (color morado #6f42c1) en el panel de botones, ubicado entre "Modificar Seleccionado" y "Eliminar Seleccionado". La función carga los datos del registro seleccionado en el formulario y guía al usuario para modificar los datos distintivos antes de presionar "Agregar Nuevo". Funciona para todas las tablas (marcas, modelos, productos, proveedores). Los archivos temporales de prueba (`test_inventario_view.py` y `test_main.py`) fueron eliminados.
* **Archivos Modificados:**
  * `inventario_view.py` (Módulo principal de inventario — método + botón agregados)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin cambios en el esquema ni en los datos. Solo lectura de registros existentes al cargar el formulario.

### [Fecha: 03/11/2026] - Incorporación de Ajustes Rápidos de Stock (+ Entrada / - Salida)
* **Descripción:** Se integró formalmente en `inventario_view.py` la funcionalidad de ajuste rápido de stock para la tabla de productos mediante botones dedicados y ventana modal con validaciones de cantidades y prevención de stock negativo.
* **Archivos Modificados:** 
  * `inventario_view.py` (Módulo principal de inventario)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Consultas parametrizadas seguras de actualización (`UPDATE productos SET ...`). Sin cambios en el esquema ni en las tablas.

### [Fecha: 03/11/2026] - Protocolo de Pruebas en Copia Temporal en AGENTS.md
* **Descripción:** Se incorporó la sección 6 en `AGENTS.md` fijando la obligación de crear copias de prueba temporales para probar nuevas funcionalidades de forma aislada, requiriendo confirmación del usuario antes de la integración definitiva y eliminación de la copia.
* **Archivos Modificados:** 
  * `AGENTS.md` (Directivas del proyecto)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin impacto en la base de datos.

### [Fecha: 03/11/2026] - Integración de Lectura Obligatoria de memory.md en AGENTS.md
* **Descripción:** Se incorporó la sección 5 en `AGENTS.md` ordenando la consulta obligatoria y el mantenimiento continuo de `memory.md` para garantizar la trazabilidad histórica del desarrollo.
* **Archivos Modificados:** 
  * `AGENTS.md` (Directivas del proyecto)
  * `memory.md` (Memoria del sistema)
* **Estado de la Base de Datos:** Sin impacto en la base de datos.

### [Fecha: 03/11/2026] - Modularización Completa del Sistema
* **Descripción:** Se transformó la arquitectura monolítica original (más de 2000 líneas) en una estructura modular de 6 archivos independientes y desacoplados para maximizar la mantenibilidad, conservando el código original intacto como respaldo.
* **Archivos Creados / Modificados:** 
  * `conexion_db.py` (Gestión de conexión MySQL y logs)
  * `auth.py` (Autenticación y usuarios)
  * `filtros.py` (Filtros y ordenamiento)
  * `panel_admin.py` (Funciones exclusivas de administrador)
  * `inventario_view.py` (Interfaz de inventario y CRUD)
  * `main.py` (Punto de entrada principal)
* **Estado de la Base de Datos:** Sin alteraciones estructurales / No se modificaron esquemas ni datos existentes (Respetando la directiva de seguridad).

### [Fecha: 03/11/2026] - Implementación de Directivas del Agente y Protocolo de Permisos
* **Descripción:** Se formalizaron en `AGENTS.md` las reglas estrictas de idioma en español, consulta previa obligatoria, protección absoluta de la base de datos y el protocolo de explicación y traducción de alertas del entorno.
* **Archivos Modificados:** 
  * `AGENTS.md` (Directivas del proyecto)
* **Estado de la Base de Datos:** Sin impacto en la base de datos.

---

## 3. Próximos Pasos / Tareas Pendientes
* [x] Incorporar botones de ajuste rápido de stock (`[+ Entrada]` y `[- Salida]`) en la tabla de productos. (Completada el 03/11/2026)
* [x] Implementar función para duplicar / clonar registros seleccionados en el inventario. (Completada el 03/11/2026)
* [x] Añadir validación estricta de tipos de datos en los campos numéricos del formulario antes del guardado. (Completada el 04/11/2026)
* [x] Crear y probar ventana modal de ficha detallada al hacer doble clic sobre un registro en el Treeview. (Completada el 03/11/2026)
* [x] Agregar función de exportación a formato CSV compatible con Excel utilizando el módulo estándar `csv`. (Completada el 05/11/2026 en `sistema de inventario.py`)
* [x] Diseñar borrado lógico o confirmación reforzada con visualización del nombre del artículo al eliminar. (Completada el 04/11/2026)
* [x] Cerrar el staging de borrado lógico: verificar el código en los módulos principales y eliminar las copias temporales de prueba. (Completada el 05/11/2026)
* [x] Replicar el borrado lógico con motivo obligatorio y la pestaña "Modelos Eliminados" en la versión monolítica. (Completada el 05/11/2026)
* [x] Verificar en vivo el borrado con motivo y la restauración en la aplicación modular (`main.py`). (Completada el 05/11/2026)
* [x] Integrar la exportación a CSV en el módulo modular (`inventario_view.py`) utilizado por `main.py`. (Completada el 06/11/2026)
* [x] Bloquear el guardado con campos en blanco y con registros idénticos en `inventario_view.py`. (Completada el 06/11/2026)
* [x] Cambiar automáticamente el estado del modelo a "Dañado" al archivarlo. (Completada el 06/11/2026)
* [x] Aplicar el color rojo de "Dañado" a las filas de la pestaña Modelos Eliminados. (Completada el 06/11/2026)
* [x] Agregar exportación CSV al Historial de Cambios y a Modelos Eliminados. (Completada el 06/11/2026)
* [x] Integrar la funcionalidad "Importar CSV" en `inventario_view.py` y en el monolítico. (Completada y validada por el usuario el 09/11/2026)
* [x] Eliminar las copias temporales (`test_*.py`), `test_papelera\` y `__pycache__\`. (Completada el 09/11/2026)
* [x] Sincronizar el monolítico con todas las funciones nuevas del modular: validación de blancos, duplicados, archivado a Dañado, exportaciones CSV administrativas y color rojo. (Completada y validada por el usuario el 09/11/2026)
* [x] Portar la ventana de Protocolos de uso y alinear los mensajes del ajuste de stock en el monolítico. (Completada y aprobada por el usuario el 10/11/2026)
* [x] Eliminar los datos de prueba temporales (`ZZ_PRUEBA_` / `zz_prueba`), el script `_limpiar_datos_prueba.py` y el respaldo `respaldo_datos_prueba_20261110.txt`. (Completada el 10/11/2026 a pedido del usuario)
* [x] Aplicar el atajo Enter global en login, registro y recuperación en `auth.py` y en el monolítico. (Completada y confirmada por el usuario el 10/11/2026)
* [x] Reconstruir `MANUAL_DE_USUARIO.md` con 8 imágenes explicativas en `manual_img/`. (Completada el 10/11/2026)
* [x] Integrar la restauración de modelos con selección de estado (`Disponible`, `Asignado`, `Dañado`) en `panel_admin.py` y en el monolítico, y eliminar `test_main.py` y `test_panel_admin.py`. (Integrada el 11/11/2026; prueba visual superada el 12/11/2026)

---

## 4. Notas Importantes para el Agente / Desarrollador
* **Regla de Oro 1:** Toda comunicación y documentación debe ser estrictamente en **español**.
* **Regla de Oro 2:** Consultar y notificar obligatoriamente antes de aplicar cualquier cambio en el código.
* **Regla de Oro 3:** Cero alteraciones en la base de datos a menos que se solicite de forma explícita.
* **Regla de Oro 4:** Usar exclusivamente **Python y Tkinter**, sin incorporar librerías externas no autorizadas.
