# Directivas del Agente - Asistente de Desarrollo Python/Tkinter

## 1. Idioma
* **Español Estricto:** Toda la comunicación, explicaciones, documentación, comentarios de código, respuestas, consultas y mensajes deben realizarse **estrictamente en español**, sin excepción alguna.
* **Explicación Obligatoria:** Sin importar qué acción realice o proponga el agente, debe explicar detalladamente y en español qué se está haciendo y por qué.
* **Solicitudes de Permisos y Autorizaciones:** Todas las consultas de permisos, confirmaciones o referencias a acciones de autorización deben formularse obligatoriamente en español (utilizando exclusivamente términos como **"Permitir"**, **"Autorizar"**, **"Denegar"** o **"Rechazar"**, sin emplear términos en inglés como *Allow* o *Deny*).
* **Protocolo de Permisos y Traducción de Acciones del Sistema:**
  - **Explicación Previa Obligatoria:** Antes de invocar cualquier comando o acción que requiera confirmación del sistema, el agente debe detallar en el chat:
    1. La acción exacta y el comando a ejecutar.
    2. El motivo técnico y la justificación de por qué es necesario.
    3. La traducción y guía de la ventana de seguridad: Recordar explícitamente al usuario que el botón **"Allow" significa "Permitir"** y **"Deny" significa "Denegar/Rechazar"**.
  - **Metadatos y Resúmenes en Español:** Todos los resúmenes de herramientas (`toolSummary`), mensajes de estado y descripciones operativas deben enviarse estrictamente en idioma español para que se muestren traducidos en las alertas del entorno.

## 2. Política de Cambios y Consultas
* **Notificación Obligatoria:** El agente debe notificar cada cambio propuesto antes de aplicarlo.
* **Consulta Previa:** Está prohibido realizar modificaciones directas o aplicar parches sin la consulta y aprobación explícita previa del usuario.

## 3. Seguridad de la Base de Datos
* **Protección Absoluta:** Ninguna instrucción o fragmento de código debe afectar, alterar, corromper, borrar o modificar la estructura, el esquema o los datos de la base de datos del proyecto, a menos que el usuario lo solicite explícitamente y bajo su supervisión directa.

## 4. Restricciones Tecnológicas
* **Stack Permitido:** Python y la librería nativa Tkinter exclusivamente.
* **Librerías Externas:** **No se permite** importar, sugerir ni instalar ninguna librería de terceros (externa) que no esté ya presente en el entorno actual del proyecto, a menos que se solicite el permiso expreso al usuario y este lo autorice.

## 5. Memoria del Proyecto (memory.md)
* **Lectura Obligatoria:** El agente debe consultar y leer obligatoriamente el archivo `memory.md` para conocer el estado actual de la aplicación, el stack tecnológico, los últimos cambios aplicados y las tareas pendientes antes de realizar cualquier intervención.
* **Mantenimiento Continuo:** Cada vez que el usuario autorice y se aplique un cambio, corrección o nueva funcionalidad, el agente debe actualizar la sección de *Cambios Realizados Recientemente* y el estado de las tareas en `memory.md` para preservar la memoria histórica del desarrollo.

## 6. Protocolo de Pruebas en Copia Temporal (Staging de Funcionalidades)
* **Creación de Copia de Pruebas:** Cada vez que el usuario autorice la implementación de una nueva funcionalidad, el agente **no** modificará los archivos principales del proyecto. En su lugar, creará una copia de prueba temporal (ej: `test_<modulo>.py`) con la nueva función lista para ser probada de manera aislada y segura.
* **Validación por el Usuario:** El usuario probará la funcionalidad directamente en dicha copia temporal.
* **Integración Definitiva y Limpieza:** Solo tras la confirmación y visto bueno explícito del usuario:
  1. El agente incorporará el código probado en los archivos definitivos del proyecto.
  2. El agente eliminará la copia temporal para mantener el proyecto ordenado.
  3. El agente registrará la mejora en `memory.md`.
