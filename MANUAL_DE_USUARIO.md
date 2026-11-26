# Manual de Usuario — Sistema de Inventario

**Aplicación de escritorio para la gestión de marcas, modelos, productos y proveedores.**
Desarrollada en Python con interfaz Tkinter y base de datos MySQL.

> **Sobre las imágenes:** son esquemas ilustrativos creados para explicar los conceptos y el flujo de trabajo. No son capturas reales de la pantalla, por lo que algunos datos de ejemplo pueden variar respecto a tu base de datos.

---

## Índice

1. [Introducción](#1-introducción)
2. [Requisitos y puesta en marcha](#2-requisitos-y-puesta-en-marcha)
3. [Acceso al sistema](#3-acceso-al-sistema)
4. [Pantalla principal](#4-pantalla-principal)
5. [Tablas, búsqueda y filtros](#5-tablas-búsqueda-y-filtros)
6. [Operaciones sobre los registros](#6-operaciones-sobre-los-registros)
7. [Ajuste rápido de stock](#7-ajuste-rápido-de-stock)
8. [Importar y exportar CSV](#8-importar-y-exportar-csv)
9. [Panel de administrador](#9-panel-de-administrador)
10. [Colores y estados](#10-colores-y-estados)
11. [Ventana de Protocolos](#11-ventana-de-protocolos)
12. [Atajos de teclado](#12-atajos-de-teclado)
13. [Validaciones y mensajes frecuentes](#13-validaciones-y-mensajes-frecuentes)
14. [Solución de problemas](#14-solución-de-problemas)
15. [Buenas prácticas y respaldos](#15-buenas-prácticas-y-respaldos)
16. [Glosario](#16-glosario)

---

## 1. Introducción

El Sistema de Inventario permite administrar cuatro tablas relacionadas:

| Tabla | Qué contiene |
|---|---|
| **marcas** | Fabricantes o marcas del equipamiento. |
| **modelos** | Equipos concretos, con serial, tipo, lote y estado de almacén. |
| **productos** | Categorías o productos con su cantidad en stock. |
| **proveedores** | Datos de contacto de los proveedores. |

Con la aplicación puedes registrar, consultar, modificar, duplicar y eliminar registros; controlar el stock; filtrar y ordenar la información; importar y exportar CSV; y auditar los cambios.

La aplicación existe en dos versiones con las mismas funciones:

- **Modular:** se inicia con `main.py` (recomendada).
- **Monolítica:** se inicia con `sistema de inventario.py`.

---

## 2. Requisitos y puesta en marcha

- Windows con Python 3.10 o superior.
- Tkinter (incluido con Python).
- Conector de MySQL (`mysql.connector`).
- Acceso a la base de datos `base_datos` en el servidor configurado.

Para iniciar la versión modular:

```bash
python main.py
```

Para iniciar la versión monolítica:

```bash
python "sistema de inventario.py"
```

Al arrancar, la aplicación verifica la estructura de las tablas y muestra la pantalla de inicio de sesión.

---

## 3. Acceso al sistema

![Acceso al sistema](manual_img/01_acceso.png)

### 3.1 Iniciar sesión

1. Escribe tu **Usuario**.
2. Escribe tu **Contraseña**.
3. Pulsa **Ingresar** o presiona **Enter**.

**El cursor se coloca automáticamente en el campo Usuario**, así que puedes empezar a escribir sin hacer clic. La tecla **Enter** inicia sesión desde cualquier punto de la ventana: en el campo Usuario, en Contraseña o sobre un botón.

Si los datos son correctos, se abre el panel principal y la acción queda registrada en el historial de auditoría.

### 3.2 Registrar un usuario nuevo

1. Pulsa **Registrar Nuevo Usuario**.
2. Completa Nombre, Apellido, Nombre de Usuario y Contraseña.
3. Escribe la **Clave Administrador**.
4. Pulsa **Registrar** o presiona **Enter**.

El nombre de usuario debe ser único. Si ya existe, el sistema muestra un aviso.

### 3.3 Recuperar la contraseña

1. Pulsa **¿Olvidó su contraseña?**.
2. Escribe el usuario a recuperar.
3. Escribe la nueva contraseña.
4. Escribe la **Clave Administrador**.
5. Pulsa **Actualizar Contraseña** o presiona **Enter**.

Si la clave de administrador es incorrecta, no se modifica nada.

> **Seguridad:** no compartas tu contraseña ni la clave de administrador. Cierra la sesión al terminar, especialmente en equipos compartidos.

---

## 4. Pantalla principal

![Pantalla principal](manual_img/02_pantalla.png)

La pestaña **Gestión de Inventario** se divide en tres zonas:

### 4.1 Barra superior

| Control | Función |
|---|---|
| **Tabla** | Cambia entre `marcas`, `modelos`, `productos` y `proveedores`. |
| **Refrescar** | Vuelve a cargar los datos desde la base de datos. |
| **🔍 Filtrar por Categoría...** | Abre los filtros avanzados multicriterio. |
| **Stock Bajo <= / Aplicar / Quitar** | Muestra solo los productos por debajo del límite indicado. |
| **Buscar** | Filtra mientras escribes en cualquier columna visible. |
| **Limpiar** | Borra la búsqueda rápida. |
| **📘 Protocolos** | Abre la ventana con las normas de uso. |
| **Cerrar Sesión** | Finaliza la sesión y vuelve al login. |

### 4.2 Tabla de datos

- Muestra las columnas de la tabla seleccionada.
- Haz clic en un encabezado para **ordenar** por esa columna.
- Usa la **barra vertical** para recorrer las filas y la **horizontal** para ver columnas que no caben en pantalla.
- Los colores indican el estado del registro (ver sección 10).
- En **marcas** aparece la columna **MODELOS**, que cuenta cuántos modelos activos tiene cada marca.

### 4.3 Formulario y botones

Al seleccionar una fila, el formulario se llena con sus datos y se habilitan los campos especiales según el estado del modelo:

- **Motivo de Daño** cuando el estado es Dañado.
- **Datos del Asignado** cuando el estado es Asignado.
- **Nota de Disponible** cuando el estado es Disponible.
- **Número de Lote** cuando corresponde.

Los botones de acción se describen en la sección 6.

---

## 5. Tablas, búsqueda y filtros

### 5.1 Búsqueda rápida

Escribe en **Buscar** y la tabla se filtra al instante. El botón **Limpiar** borra el texto y restaura todos los registros.

### 5.2 Filtros avanzados

El botón **🔍 Filtrar por Categoría...** abre una ventana donde puedes combinar criterios:

- Columna y valor.
- Marca, modelo, lote, estado y tipo.
- Fecha (completa o parcial).

Pulsa **Aplicar Filtro** para aplicar y **Quitar Filtro** para limpiar. El filtro activo se muestra en la barra superior.

### 5.3 Stock bajo

1. Escribe el límite en el campo **Stock Bajo <=** (por defecto 10).
2. Pulsa **Aplicar**.
3. Pulsa **Quitar** para desactivarlo.

Solo aplica a la tabla `productos`.

### 5.4 Ordenar

Haz clic en el encabezado de una columna para ordenar de forma ascendente o descendente. La exportación CSV respeta el orden actual.

---

## 6. Operaciones sobre los registros

![Operaciones CRUD](manual_img/03_crud.png)

### 6.1 Agregar Nuevo

1. Pulsa **Limpiar Campos**.
2. Completa los campos.
3. Pulsa **Agregar Nuevo**.

El sistema valida campos vacíos, tipos numéricos y duplicados antes de guardar.

### 6.2 Modificar Seleccionado

1. Selecciona la fila correcta.
2. Cambia los datos necesarios.
3. Pulsa **Modificar Seleccionado**.

Se permite guardar la propia fila sin cambios; lo que se bloquea es crear otra fila idéntica.

### 6.3 Duplicar Seleccionado

1. Selecciona la fila.
2. Pulsa **📋 Duplicar Seleccionado**.
3. Cambia al menos un dato distintivo (serial, lote, modelo).
4. Pulsa **Agregar Nuevo**.

### 6.4 Ficha detallada

Haz **doble clic** sobre una fila para abrir una ventana con todos los campos del registro. La ficha tiene desplazamiento para valores largos.

### 6.5 Eliminar Seleccionado

1. Selecciona la fila.
2. Pulsa **Eliminar Seleccionado**.
3. Marca la casilla de confirmación.
4. Escribe el **motivo de eliminación** (obligatorio).
5. Pulsa **Eliminar definitivamente**.

Reglas:

- En **modelos**, la eliminación es **lógica**: el modelo se archiva con `eliminado = 1` y pasa a estado **Dañado**.
- En **marcas, productos y proveedores**, la eliminación es **definitiva**.
- Si MySQL impide el borrado por claves foráneas, se muestra un mensaje explicativo.
- Toda eliminación queda registrada en la auditoría con el motivo.

---

## 7. Ajuste rápido de stock

![Ajuste de stock](manual_img/04_stock.png)

Disponible **solo para la tabla productos**.

1. Selecciona un producto.
2. Pulsa **➕ Entrada** o **➖ Salida**.
3. Escribe la cantidad (mayor que cero).
4. Pulsa **Confirmar Operación** o presiona **Enter**.

Validaciones:

- La cantidad debe ser numérica y mayor que cero.
- En una salida no se puede retirar más de lo disponible.
- El stock nunca queda en negativo.
- Cada ajuste se registra en el historial.
- La tabla se refresca al terminar.

---

## 8. Importar y exportar CSV

![Importar y exportar CSV](manual_img/05_csv.png)

### 8.1 Exportar CSV

- Exporta exactamente las **filas y columnas visibles**.
- Respeta la búsqueda, los filtros, el stock bajo y el orden actual.
- Usa delimitador `;` y codificación **UTF-8 con BOM**, compatible con Excel.
- Nombre sugerido: `tabla_AAAAMMDD_HHMM.csv`.
- Si no hay filas visibles, muestra un aviso y no escribe nada.

### 8.2 Importar CSV

- La primera fila debe contener los nombres de las columnas.
- Detecta el delimitador `;` o `,`.
- Valida encabezados, campos obligatorios, tipos numéricos y duplicados.
- Informa las filas rechazadas y el motivo.
- Registra la operación en la auditoría.

> **Recomendación:** exporta un respaldo antes de una importación masiva.

---

## 9. Panel de administrador

![Panel de administrador](manual_img/06_admin.png)

Las pestañas adicionales solo aparecen para el usuario **faroca**.

### 9.1 Historial de Cambios

Muestra fecha, usuario y acción realizada. Permite **Actualizar Historial** y **📤 Exportar CSV**.

### 9.2 Gestión de Usuarios

Permite agregar, modificar y eliminar usuarios. El usuario **faroca** no se puede eliminar. Las operaciones requieren clave de administrador.

### 9.3 Modelos Eliminados

Muestra los modelos archivados (`eliminado = 1`).

- Los modelos en estado **Dañado** se muestran en rojo.
- **↺ Restaurar Modelo** devuelve el modelo al inventario activo (`eliminado = 0`).
- **📤 Exportar CSV** exporta la lista visible.

> **Importante:** al restaurar, el modelo vuelve a estar activo pero conserva el estado **Dañado**; cámbialo manualmente si corresponde.

---

## 10. Colores y estados

![Colores y estados](manual_img/07_estados.png)

| Color | Significado |
|---|---|
| **Sin color** | Estado normal, por ejemplo Disponible. |
| **Verde** | **Asignado**: el equipo está asignado a una persona o área. |
| **Rojo** | **Dañado**: equipo dañado o modelo archivado. |
| **Rosa** | **Stock bajo**: cantidad por debajo del límite configurado. |

El color se calcula en la interfaz a partir del estado y del stock; no se guarda en la base de datos.

Al archivar un modelo, pasa automáticamente a **Dañado**.

---

## 11. Ventana de Protocolos

El botón **📘 Protocolos** abre una ventana con las normas de uso:

1. Acceso y seguridad.
2. Antes de operar.
3. Registro de datos.
4. Asignación de modelos y notas.
5. Modificación.
6. Eliminación.
7. Control de stock.
8. Importación CSV.
9. Exportación CSV.
10. Administración.
11. Incidentes y respaldos.

La ventana es de solo lectura. Se cierra con el botón **Cerrar** o con la tecla **Esc**.

---

## 12. Atajos de teclado

![Atajos de teclado](manual_img/08_atajos.png)

| Tecla / acción | Dónde funciona | Qué hace |
|---|---|---|
| **Enter** | Login | Inicia sesión desde cualquier punto de la ventana. |
| **Enter** | Registrar usuario / Recuperar contraseña | Envía el formulario desde cualquier campo. |
| **Enter** | Ajuste de stock | Confirma la cantidad. |
| **Esc** | Protocolos y ventanas modales | Cierra sin guardar. |
| **Doble clic** | Tabla de inventario | Abre la ficha detallada. |
| **Tab** | Formularios | Pasa al siguiente campo. |
| **Rueda del ratón** | Tablas y ventanas con desplazamiento | Sube o baja por el contenido. |

---

## 13. Validaciones y mensajes frecuentes

| Mensaje | Causa | Solución |
|---|---|---|
| **Campos incompletos** | Falta un campo obligatorio. | Completa los campos resaltados en rojo. |
| **Registro duplicado** | Ya existe una fila idéntica. | Cambia al menos un dato distintivo. |
| **Valor numérico inválido** | El campo no admite el valor escrito. | Usa un número válido y respeta el rango. |
| **Stock insuficiente** | La salida supera el stock disponible. | Reduce la cantidad o registra una entrada. |
| **Clave de administrador incorrecta** | La clave no coincide. | Verifica la clave autorizada. |
| **Usuario o contraseña incorrectos** | Credenciales inválidas. | Revisa mayúsculas y minúsculas. |
| **No se puede eliminar a faroca** | Es el administrador principal. | Elige otro usuario. |

---

## 14. Solución de problemas

**No puedo iniciar sesión**
- Verifica usuario y contraseña.
- Comprueba que el servicio de MySQL esté activo.
- Revisa la configuración de conexión (`DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).

**No aparecen datos**
- Pulsa **Refrescar**.
- Revisa si hay un filtro o búsqueda activa.
- Comprueba que la tabla seleccionada sea la correcta.

**Error al guardar**
- Revisa los campos resaltados.
- Verifica que no exista un registro idéntico.
- Comprueba los tipos numéricos.

**No veo la barra de desplazamiento**
- La tabla tiene barras vertical y horizontal.
- Si la ventana es más grande que tu pantalla, reduce su tamaño o usa la barra de la tabla.

**Error al importar CSV**
- Confirma que la primera fila tenga los encabezados.
- Revisa el informe de filas rechazadas.
- Exporta un respaldo antes de reintentar.

**La aplicación se cerró inesperadamente**
- Anota el mensaje de error.
- Revisa `sistema.log`.
- No modifiques la base de datos manualmente sin autorización.

---

## 15. Buenas prácticas y respaldos

- Cierra la sesión al terminar.
- Verifica la tabla seleccionada antes de agregar o eliminar.
- No compartas credenciales ni la clave de administrador.
- Registra información real y verificada.
- Mantén actualizadas las notas de los modelos (daño, disponible, asignado).
- Exporta un respaldo antes de tareas masivas o importaciones CSV.
- Revisa periódicamente el Historial de Cambios.
- Ante cualquier anomalía, avisa al responsable técnico.

---

## 16. Glosario

| Término | Significado |
|---|---|
| **Registro** | Una fila de una tabla (una marca, un modelo, etc.). |
| **CRUD** | Crear, leer, actualizar y eliminar registros. |
| **Borrado lógico** | El registro no se elimina físicamente; se marca como archivado. |
| **Stock** | Cantidad disponible de un producto. |
| **Auditoría** | Registro histórico de las acciones realizadas. |
| **CSV** | Archivo de texto separado por delimitadores, compatible con Excel. |
| **BOM** | Marca de codificación que permite a Excel reconocer acentos y la Ñ. |
| **Clave de administrador** | Clave especial para registrar usuarios y restablecer contraseñas. |

---

**Fin del manual.**
