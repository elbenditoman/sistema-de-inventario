# Historia del Proyecto — Sistema de Inventario

**Documento:** cronología completa del desarrollo, de más antiguo a más reciente.
**Elaborado a partir de:** `memory.md` (memoria oficial del proyecto) y la estructura real de archivos.
**Última actualización:** 13/11/2026.

---

## 1. Datos generales

| Aspecto | Detalle |
|---|---|
| **Nombre** | Sistema de Inventario |
| **Tipo** | Aplicación de escritorio con base de datos |
| **Lenguaje** | Python (3.10+) |
| **Interfaz gráfica** | Tkinter (librería nativa) |
| **Base de datos** | MySQL mediante `mysql.connector` |
| **Arquitectura actual** | Modular (6 módulos) + versión monolítica sincronizada |
| **Usuario administrador** | `faroca` |
| **Auditoría** | Archivo local `sistema.log` + tabla `historial_cambios` |
| **Restricción del proyecto** | Solo Python y Tkinter; sin librerías externas adicionales sin autorización |

### Arquitectura de archivos

| Archivo | Función |
|---|---|
| `main.py` | Punto de entrada y orquestador de la versión modular. |
| `auth.py` | Login, registro de usuarios y recuperación de credenciales. |
| `inventario_view.py` | Pantalla de inventario: Treeview, CRUD, filtros, validaciones, stock, CSV, fichas y protocolos. |
| `filtros.py` | Ventana modal de filtros avanzados y ordenamiento de columnas. |
| `panel_admin.py` | Panel exclusivo de `faroca`: historial, usuarios y modelos eliminados. |
| `conexion_db.py` | Conexión centralizada a MySQL y sistema dual de auditoría. |
| `sistema de inventario.py` | Versión monolítica sincronizada con la modular. |
| `sistema de inventario_sin_cambios.py` | Copia de referencia del monolítico sin las funciones del 03/11/2026. |

---

## 2. Resumen cronológico de hitos

| Fecha | Hito principal |
|---|---|
| **03/11/2026** | Nacimiento del proyecto documentado: directivas del agente, modularización completa y primeras funciones (stock, duplicar, ficha detallada). |
| **04/11/2026** | Validación numérica estricta, borrado con confirmación reforzada, copia de referencia y sincronización del monolítico. |
| **05/11/2026** | Exportación CSV, borrado lógico con motivo y pestaña "Modelos Eliminados"; verificación en vivo. |
| **06/11/2026** | Bloqueo de campos en blanco y duplicados, columna MODELOS, color rojo de "Dañado", datos de fecha/lote y exportaciones administrativas. |
| **09/11/2026** | Importación CSV, ventana de Protocolos, manual de usuario y contador de modelos por marca. |
| **10/11/2026** | Atajo Enter global, datos de prueba temporales, Protocolos en el monolítico y manual con imágenes. |
| **11/11/2026** | Restauración de modelos con selección de estado. |
| **12/11/2026** | Prueba visual superada de la restauración con selección de estado. |

---

## 3. Cronología detallada paso a paso

### 03/11/2026 — Nacimiento del proyecto y modularización

**3.1. Directivas del agente y protocolo de permisos**
- Se formalizaron en `AGENTS.md` las reglas del proyecto: comunicación estricta en español, consulta previa obligatoria antes de cualquier cambio, protección absoluta de la base de datos y traducción de las alertas del entorno (**"Allow" = "Permitir"**, **"Deny" = "Denegar/Rechazar"**).

**3.2. Lectura obligatoria de `memory.md`**
- Se añadió la obligación de consultar `memory.md` antes de intervenir y de mantenerlo actualizado para conservar la trazabilidad histórica.

**3.3. Modularización completa del sistema**
- Se transformó la aplicación monolítica original (más de 2000 líneas) en **6 módulos independientes**:
  - `conexion_db.py` (conexión MySQL y auditoría).
  - `auth.py` (autenticación y usuarios).
  - `filtros.py` (filtros y ordenamiento).
  - `panel_admin.py` (funciones de administrador).
  - `inventario_view.py` (interfaz de inventario y CRUD).
  - `main.py` (punto de entrada).
- El código monolítico original se conservó intacto como respaldo (`sistema de inventario.py`).
- **Base de datos:** sin alteraciones estructurales.

**3.4. Protocolo de pruebas en copia temporal**
- Se incorporó la sección 6 de `AGENTS.md`: toda funcionalidad nueva se prueba primero en una copia temporal (`test_<modulo>.py`); solo tras la aprobación del usuario se integra en los archivos definitivos y se elimina la copia.

**3.5. Ajuste rápido de stock**
- Se añadieron los botones **`[+ Entrada]`** y **`[- Salida]`** para la tabla de productos, con ventana modal, validación de cantidades y prevención de stock negativo. Se integró en `inventario_view.py`.

**3.6. Duplicar / clonar registros**
- Se añadió el botón **"📋 Duplicar Seleccionado"** (morado `#6f42c1`) entre "Modificar Seleccionado" y "Eliminar Seleccionado". Carga los datos del registro en el formulario para crear una copia con cambios distintivos. Funciona en las cuatro tablas.

**3.7. Ficha detallada con doble clic**
- Se incorporó una ficha modal que se abre con doble clic sobre un registro del Treeview, mostrando todos los campos y permitiendo desplazamiento en fichas extensas.

**3.8. Funciones recientes en el monolítico**
- Se llevaron a `sistema de inventario.py` el ajuste de stock, la duplicación de registros y la ficha detallada, para mantener ambas versiones alineadas.

---

### 04/11/2026 — Validaciones y protección del borrado

**4.1. Validación estricta de campos numéricos**
- En `inventario_view.py` se validan los tipos numéricos antes de guardar, usando los metadatos de `DESCRIBE`: enteros, decimales, flotantes y `bit`; formato, rango, límite de dígitos, rechazo de negativos en columnas `UNSIGNED` y obligatoriedad de campos `NOT NULL`.
- Los campos inválidos se resaltan en rojo, se muestra un aviso en español y el cursor va al primer campo inválido. **No se ejecuta ninguna consulta si hay errores.**

**4.2. Borrado con confirmación reforzada**
- Se reemplazó el `askyesno` genérico por una ventana modal que muestra tabla, ID, nombre del artículo y datos de contexto (stock, estado, lote, contacto o teléfono).
- El botón **"Eliminar definitivamente"** permanece deshabilitado hasta marcar la casilla de confirmación. Cancelar, la X y la tecla `Esc` abortan la operación.
- Se añadió un mensaje específico cuando MySQL impide el borrado por claves foráneas y la auditoría registra el nombre del artículo.

**4.3. Copia del monolítico sin las tres funciones recientes**
- Se creó `sistema de inventario_sin_cambios.py` (2033 líneas) como referencia del monolítico sin ajuste de stock, duplicación ni ficha detallada. Solo se verificó su sintaxis; no se ejecutó.

**4.4. Últimos cambios integrados en el monolítico**
- Se incorporaron en `sistema de inventario.py` la validación numérica estricta y el borrado con confirmación reforzada, adaptando las llamadas a `self.conectar_db()`.

---

### 05/11/2026 — Exportación CSV y borrado lógico

**5.1. Cierre del staging de borrado lógico**
- Se verificó que el código probado en las copias temporales ya estaba integrado en los módulos definitivos: borrado lógico de modelos con motivo obligatorio, ocultamiento de las columnas `eliminado` y `motivo_eliminacion`, filtrado de modelos activos, pestaña "Modelos Eliminados" y creación de ambas columnas en `conexion_db.py`.
- Se alineó el docstring de `inicializar_sistema_usuarios` y se eliminaron los archivos temporales.

**5.2. Exportación a CSV en el monolítico**
- Se añadió el botón **"📤 Exportar CSV"** (verde `#20c997`) y el método `exportar_csv()` en `sistema de inventario.py`.
- Exporta exactamente las columnas y filas visibles (respeta filtros, stock bajo, búsqueda y orden), con delimitador `;`, codificación `utf-8-sig` (BOM para Excel), nombre sugerido `tabla_AAAAMMDD_HHMM.csv`, diálogo "Guardar como" y registro en auditoría.

**5.3. Borrado lógico con motivo y "Modelos Eliminados" en el monolítico**
- Se replicó en `sistema de inventario.py`:
  - Columnas `eliminado` (`TINYINT(1) DEFAULT 0`) y `motivo_eliminacion` (`TEXT`) en la tabla `modelos`.
  - Ocultamiento de ambas columnas en la tabla y el formulario.
  - Filtro `(eliminado = 0 OR eliminado IS NULL)` para mostrar solo modelos activos.
  - Confirmación con motivo obligatorio.
  - `UPDATE` de borrado lógico para modelos y `DELETE` físico para las demás tablas.
  - Pestaña **"Modelos Eliminados"** con "Actualizar Lista" y "↺ Restaurar Modelo".
- **Base de datos:** al ejecutar la aplicación se crearon las dos columnas. En la prueba en vivo se archivó y restauró el modelo ID 19 ('CDT').

**5.4. Verificación en vivo de la aplicación modular**
- Se compararon los métodos de borrado y restauración entre la versión modular y la monolítica (resultado: idénticos).
- Se ejecutó `main.py` con login real de `faroca`, se archivó el modelo ID 19 con motivo y se restauró desde la pestaña "Modelos Eliminados". La auditoría registró la restauración.

---

### 06/11/2026 — Integridad de datos y mejoras visuales

**6.1. Exportación CSV en las pestañas administrativas**
- En `panel_admin.py` se añadieron los botones **"📤 Exportar CSV"** y los métodos `exportar_historial_csv()` y `exportar_eliminados_csv()`.
- Ambos exportan las filas visibles con delimitador `;`, codificación `utf-8-sig`, nombres sugeridos `historial_AAAAMMDD_HHMM.csv` y `modelos_eliminados_AAAAMMDD_HHMM.csv`, y registran la operación en auditoría.

**6.2. Bloqueo de campos en blanco y registros idénticos**
- En `inventario_view.py` se bloquea el guardado cuando:
  - Hay campos obligatorios en blanco: se listan, se resaltan en rojo y el cursor va al primero.
  - Los campos condicionales de modelos solo se exigen cuando su marco está visible según el estado.
  - La fila es idéntica a una existente: se compara con `SELECT ... LIMIT 1`, tolerando `NULL`; en modificación se excluye la propia fila y en modelos solo se comparan filas activas.
- Se permiten en blanco "Motivo de Daño" (`nota_dano`) y "Datos del Asignado" (`nota_asignado`) por decisión del usuario.
- Métodos nuevos: `COLUMNAS_ESPECIALES_MODELOS`, `CAMPOS_PERMITIDOS_EN_BLANCO`, `_validar_campos_en_blanco`, `_enfocar_campo_vacio` y `_existe_registro_igual`.

**6.3. Verificación del bloqueo de duplicados frente al serial**
- Se confirmó con `DESCRIBE` que `serial` es `varchar(45)` y está visible en el formulario.
- Regla validada: se permite guardar si solo cambia el serial; se bloquea únicamente la fila totalmente idéntica, incluido el serial. No requirió cambios de código.

**6.4. Exportación CSV en el módulo modular**
- Se replicó en `inventario_view.py` el botón **"📤 Exportar CSV"** y el método `exportar_csv()`, idéntico al del monolítico.

**6.5. Cambio automático a "Dañado" al archivar un modelo**
- En `inventario_view.py`, el mismo `UPDATE` del borrado lógico marca `eliminado = 1`, guarda el motivo y cambia `estado_de_almacen = 'Dañado'`, todo en una única transacción.

**6.6. Color rojo de "Dañado" en Modelos Eliminados**
- En `panel_admin.py` se configuró el tag `Dañado` (`background="#ff1504"`, `foreground="#000000"`) y se aplica a las filas con ese estado.

**6.7. Datos de fecha y estado en los modelos**
- A solicitud del usuario, se asignó una fecha aleatoria entre el 01/10/2026 y el 30/11/2026 a los 26 modelos sin fecha, y `estado_de_almacen = 'Disponible'` a 11 filas vacías/NULL, conservando los estados Asignado y Dañado.
- Se guardó respaldo previo en `respaldo_modelos_20261106.txt`.

**6.8. Asignación aleatoria de lotes 1-5**
- A solicitud del usuario, se asignó un lote aleatorio entre `'1'` y `'5'` a los 28 modelos, sobrescribiendo valores fuera de la regla.
- Se guardó respaldo previo en `respaldo_modelos_lotes_20261106.txt`.

**6.9. Corrección retroactiva de modelos archivados**
- Se intentó alinear los archivados con la regla "archivado = Dañado". El `UPDATE` afectó 0 filas porque el usuario ya había restaurado los modelos y el único archivado restante (ID 17) ya estaba Dañado. Sin cambios netos.

---

### 09/11/2026 — Importación CSV, Protocolos y manual

**9.1. Importación CSV**
- Se integró el botón **"📥 Importar CSV"** (naranja `#fd7e14`) y el método `importar_csv()` en `inventario_view.py` y en el monolítico.
- Lee CSV con delimitador automático (`;` o `,`), codificación tolerante (`utf-8-sig` y respaldo `latin-1`), valida encabezados, campos obligatorios, tipos numéricos y duplicados, informa filas rechazadas y registra la operación en auditoría.

**9.2. Sincronización del monolítico con el modular**
- Se incorporaron en `sistema de inventario.py`: validación de campos en blanco, bloqueo de duplicados, cambio automático a "Dañado" al archivar, exportaciones CSV administrativas, color rojo y protección en `cambiar_tabla`.

**9.3. Manual de usuario**
- Se creó `MANUAL_DE_USUARIO.md`, orientado al usuario final: acceso, pestañas, gestión de las cuatro tablas, búsqueda y filtros, stock bajo, ajuste de stock, ficha detallada, CRUD, importación/exportación CSV, panel de administrador, validaciones, solución de problemas y recomendaciones.

**9.4. Ventana de Protocolos de uso**
- Se añadió el botón **"📘 Protocolos"** (morado `#6f42c1`) y el método `mostrar_protocolos()` en `inventario_view.py`.
- Abre una ventana modal centrada de 760x620 con texto de solo lectura, barra de desplazamiento, botón **Cerrar** y cierre con `Esc`. Contenido inicial: diez secciones.

**9.5. Sección de asignación de modelos y notas**
- Se agregó la sección **"4. ASIGNACIÓN DE MODELOS Y NOTAS"** y se renumeraron las siguientes (11 secciones en total).
- Reglas: completar los Datos del Asignado cuando el estado sea Asignado; si es de FAROCA, escribir primero la empresa y luego la persona; mantener actualizadas las notas.

**9.6. Contador de modelos por marca**
- Se agregó a la tabla marcas la columna virtual **MODELOS**, que cuenta los modelos activos por marca normalizando mayúsculas, espacios y guiones (por ejemplo, `TP-LINK` y `TP LINK`).
- Se añadió `_agregar_contador_modelos_marcas()`, llamadas en `cargar_datos` y `filtrar_datos`, ancho de 90 px, ordenamiento y exportación CSV.

**9.7. Contador replicado en el monolítico**
- Se llevó la misma columna y método a `sistema de inventario.py`.

---

### 10/11/2026 — Atajos, pruebas y documentación

**10.1. Ventana de Protocolos en el monolítico**
- Se portó `mostrar_protocolos()` a `sistema de inventario.py` con las 11 secciones, el botón morado y el cierre con `Esc`.
- Se alinearon los mensajes de `procesar_ajuste_stock()` con la versión modular.

**10.2. Datos de prueba temporales**
- A solicitud del usuario y con autorización previa, se insertaron datos ficticios para probar el desplazamiento de las tablas: 15 filas por tabla y luego 100 más por tabla de inventario, además de 56 usuarios de prueba.
- Todo se ejecutó en transacciones con `commit` y `rollback` automático. Se guardó respaldo previo.
- **Limpieza:** ese mismo día se eliminaron todos los datos de prueba; los conteos volvieron al estado original (`marcas` 4, `modelos` 29, `productos` 13, `proveedores` 1, `usuarios` 6).

**10.3. Atajo Enter global**
- En `auth.py` y en el monolítico, la tecla **Enter** inicia sesión desde cualquier widget del login; se añadió foco automático en el campo Usuario y se eliminaron los enlaces individuales para evitar dobles ejecuciones.
- En **Registrar Nuevo Usuario** y **Recuperar Contraseña** se añadieron manejadores para enviar el formulario con Enter.

**10.4. Manual reconstruido con imágenes**
- Se reconstruyó `MANUAL_DE_USUARIO.md` (17 secciones, 428 líneas) y se generaron **8 imágenes PNG** en `manual_img/` mediante HTML + Chrome en modo headless, sin librerías externas ni conexión a la base de datos.

---

### 11/11/2026 — Restauración con selección de estado

- Se analizaron las copias de prueba y se detectó que la única función nueva estaba en `test_panel_admin.py`: **restaurar un modelo eligiendo su estado**.
- Se integró en `panel_admin.py` y en `sistema de inventario.py`:
  - Constante `ESTADOS_RESTAURACION = ("Disponible", "Asignado", "Dañado")`.
  - Método `_pedir_estado_restauracion(id_registro, estado_actual)`: diálogo modal centrado con botones de opción, aviso contextual, cierre con `Esc`/Cancelar, confirmación con `Enter`, botón **Restaurar** y bloqueo con `grab_set`.
  - `restaurar_modelo_seleccionado()` reescrito: detecta el estado actual desde la tabla, pide el nuevo estado, ejecuta un único `UPDATE modelos SET eliminado = 0, motivo_eliminacion = NULL, estado_de_almacen = %s WHERE id = %s`, registra la auditoría, avisa si hay que completar los Datos del Asignado o el motivo del daño y recarga las listas.
- Se eliminaron las copias temporales y sus cachés.
- **Estado:** integrado y validado estáticamente; pendiente la prueba visual.

---

### 12/11/2026 — Prueba visual superada

- Se crearon las copias temporales `test_main.py` y `test_panel_admin.py` (hash idéntico al módulo original).
- El usuario inició sesión como `faroca`, archivó el modelo **ID 14 ('CDT')** con el motivo "F" (quedó en **Dañado** y en rojo), pulsó **↺ Restaurar Modelo**, eligió **Disponible** y confirmó.
- La aplicación mostró el mensaje de éxito, el modelo desapareció de "Modelos Eliminados" y volvió al inventario activo con el estado elegido.
- **Auditoría:** registro #783 (eliminación del ID 14, motivo "F") y #784 (restauración con estado 'Disponible').
- **Estado final verificado (solo lectura):** 0 modelos archivados; ID 14 activo en **Disponible**.
- Se eliminaron las copias temporales y se registró el resultado en `memory.md`.

---

## 4. Estado actual del proyecto

- **Fase:** desarrollo y refactorización modular.
- **Versión en uso:** modular (`main.py`).
- **Versión espejo:** monolítica (`sistema de inventario.py`), sincronizada.
- **Base de datos:** sin cambios de esquema pendientes; los datos solo se modifican mediante la aplicación y con autorización.
- **Documentación disponible:**
  - `AGENTS.md` — directivas del agente.
  - `memory.md` — memoria histórica oficial.
  - `MANUAL_DE_USUARIO.md` — manual del usuario final.
  - `HISTORIA_DEL_PROYECTO.md` — este documento.
- **Imágenes:** `manual_img/` (8 esquemas explicativos y sus fuentes HTML).

---

## 5. Funcionalidades completadas

- [x] Modularización completa del sistema.
- [x] Login, registro y recuperación de contraseña.
- [x] CRUD de marcas, modelos, productos y proveedores.
- [x] Búsqueda rápida, filtros avanzados y ordenamiento.
- [x] Alertas visuales de stock bajo y estados.
- [x] Ajuste rápido de stock con control de negativos.
- [x] Duplicar / clonar registros.
- [x] Ficha detallada con doble clic.
- [x] Validación estricta de tipos numéricos.
- [x] Bloqueo de campos en blanco y registros idénticos.
- [x] Borrado con confirmación reforzada.
- [x] Borrado lógico de modelos con motivo obligatorio.
- [x] Pestaña "Modelos Eliminados" con color rojo para Dañado.
- [x] Restauración de modelos con selección de estado.
- [x] Exportación e importación CSV compatible con Excel.
- [x] Exportación CSV en Historial y Modelos Eliminados.
- [x] Panel de administrador (`faroca`): historial, usuarios y eliminados.
- [x] Ventana de Protocolos de uso.
- [x] Columna virtual MODELOS por marca.
- [x] Atajo Enter global en login, registro y recuperación.
- [x] Manual de usuario con imágenes.
- [x] Prueba visual de la restauración con selección de estado.

---

## 6. Notas de seguridad del proyecto

1. **Idioma:** toda comunicación y documentación debe ser estrictamente en español.
2. **Cambios:** notificar y pedir autorización antes de modificar código.
3. **Base de datos:** no alterar esquema ni datos sin solicitud explícita y supervisión.
4. **Tecnología:** solo Python y Tkinter; sin librerías externas no autorizadas.
5. **Pruebas:** toda funcionalidad nueva se prueba en una copia temporal antes de integrarse.
6. **Auditoría:** las acciones relevantes quedan en `sistema.log` y en `historial_cambios`.

---

## 7. Lecciones aprendidas

Estas lecciones se desprenden de los hechos y correcciones registrados durante el desarrollo. No son teoría general: cada una responde a una situación real del proyecto.

**7.1. La copia temporal de prueba evita romper lo que ya funciona**
- Probar primero en `test_<modulo>.py` permitió validar funcionalidades con el usuario sin tocar los archivos definitivos. Solo tras su aprobación se integró el código y se eliminó la copia. Es la práctica que menos riesgos generó en todo el proyecto.

**7.2. Verificar con hash que lo integrado es exactamente lo probado**
- En varias integraciones se comparó el hash SHA-256 del archivo definitivo con el de la copia aprobada. Así se descartó que una edición posterior hubiera alterado el código validado. Es una comprobación rápida y muy fiable.

**7.3. Analizar las copias antes de asumir que aportan algo nuevo**
- `test_main.py` resultó idéntico a `main.py` salvo por el import. La única función nueva estaba en `test_panel_admin.py`. Revisar las diferencias antes de integrar evitó duplicar código y perder tiempo.

**7.4. Validar antes de abrir la conexión a la base de datos**
- Las validaciones de campos en blanco y de tipos numéricos se ejecutan antes de conectarse. Si hay errores, no se ejecuta ninguna consulta. Esto reduce carga, evita escrituras innecesarias y hace que los errores se detecten más rápido.

**7.5. El borrado lógico es más seguro que el físico para los modelos**
- Archivar con `eliminado = 1` y guardar el motivo permite restaurar y conservar la trazabilidad. El borrado físico se reservó para las demás tablas. La pestaña "Modelos Eliminados" convirtió una acción irreversible en una recuperable.

**7.6. Archivar y cambiar de estado deben ocurrir en la misma transacción**
- Al archivar un modelo se marca `eliminado = 1`, se guarda el motivo y se cambia a "Dañado" en un único `UPDATE`. Si algo falla, no queda un modelo a medio archivar ni con un estado incoherente.

**7.7. Normalizar los datos antes de agrupar o comparar**
- Para contar modelos por marca fue necesario normalizar mayúsculas, espacios y guiones, de modo que `TP-LINK` y `TP LINK` se contabilizaran juntas. Sin normalización, los conteos habrían sido incorrectos.

**7.8. Comprobar las reglas contra datos reales antes de cambiar código**
- La regla de duplicados frente al serial se verificó con lecturas reales (`DESCRIBE` y `SELECT`). El código ya cumplía la regla y no hubo que modificarlo. Confirmar primero evitó un cambio innecesario.

**7.9. Toda modificación masiva de datos necesita respaldo previo**
- Las cargas de fechas, lotes y datos de prueba se hicieron con respaldo previo (`respaldo_*.txt`) y en transacciones con `commit`/`rollback`. Eso permitió revertir o limpiar con seguridad.

**7.10. Los datos de prueba deben ser identificables y limpiables**
- Usar prefijos como `ZZ_PRUEBA_` y `zz_prueba` permitió localizar y eliminar después todos los registros temporales, devolviendo las tablas a sus conteos originales sin afectar datos reales.

**7.11. El CSV debe pensarse para Excel en español**
- Usar delimitador `;` y codificación `utf-8-sig` (BOM) resolvió los problemas de acentos y de la Ñ al abrir los archivos en Excel. Exportar exactamente lo visible respeta filtros, búsqueda y orden.

**7.12. Los atajos de teclado pueden ejecutarse dos veces**
- Enlazar `Enter` en cada campo y además en la ventana raíz provocaba doble ejecución. La solución fue usar un único enlace global, devolver `"break"` y hacer `unbind` al entrar al inventario.

**7.13. Proteger el código contra columnas o widgets que no existen**
- Comprobar con `DESCRIBE` si una columna existe y usar `hasattr` antes de operar sobre un widget evitó errores cuando la base de datos o la interfaz no tenían lo esperado.

**7.14. Al sincronizar dos versiones, no duplicar lo que ya existe**
- Al portar funciones del modular al monolítico se revisó qué guards y auxiliares ya estaban presentes. Duplicar validaciones o métodos habría generado comportamientos dobles y código difícil de mantener.

**7.15. La validación estática no sustituye la prueba visual**
- `py_compile`, los hashes y las comprobaciones de texto confirman que el código está bien escrito, pero no que la ventana se vea y se comporte como se espera. La prueba visual del usuario fue el paso que cerró definitivamente la funcionalidad de restauración.

**7.16. Documentar cada cambio preserva la memoria del proyecto**
- `memory.md` permitió reconstruir esta historia completa y saber por qué se tomó cada decisión. Registrar fecha, archivos, estado de la base de datos y validación convierte el desarrollo en algo auditable y repetible.

**7.17. La restauración debe pedir el estado explícitamente**
- Como el archivado deja el modelo en "Dañado", restaurar sin elegir estado habría mantenido un estado incorrecto. El diálogo con las tres opciones obliga a decidir y avisa si hay que completar los Datos del Asignado o el motivo del daño.

---

*Fin del documento.*
