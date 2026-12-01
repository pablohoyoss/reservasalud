He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E035

## Entrada 1

- **Herramienta:** Claude
- **Prompt (literal, copiado tal cual):** Hazme una checklist completa con todas las partes y tareas que tengo que realizar en el Lab 2, organizada por apartados y en un orden lógico, para poder planificar y organizar el trabajo, llevar un seguimiento de lo que voy completando y asegurarme de que no me dejo ningún paso pendiente.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Lab 2 completo, planificación
- **Propósito (para qué lo necesitaba):** Obtener una guía organizada de todas las tareas del laboratorio para planificar el trabajo y controlar el progreso de cada apartado.
- **Qué hace (con mis palabras; línea a línea si es corto):** Genera una checklist dividida por apartados con las tareas que hay que realizar, siguiendo un orden lógico. Permite organizar el trabajo, marcar las tareas completadas y comprobar qué queda pendiente.
- **Evidencia de ejecución:** no aplica

## Entrada 2

- **Herramienta:** Claude
- **Prompt (literal, copiado tal cual):** Ayúdame a completar la plantilla del Pull Request número 4, revisando cada apartado y redactando el contenido necesario. También revisa y corrige el inglés del Summary para que sea claro y correcto.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** texto de la descripción del PR #4: https://github.com/pablohoyoss/reservasalud/pull/4
- **Dónde lo usé (parte, archivo o pregunta):** Descripción del PR #4.
- **Propósito (para qué lo necesitaba):** Necesitaba rellenar la plantilla del Pull Request sin dejar ningún apartado vacío y corregir el inglés de la descripción.
- **Qué hace (con mis palabras; línea a línea si es corto):** Ayuda a completar los distintos apartados de la plantilla, como el resumen de los cambios, la justificación, las pruebas realizadas y la checklist. También corrige la redacción del Summary. En este caso, diferencia los dos ecosistemas de Dependabot: pip, que actualiza dependencias de Python, y github-actions, que actualiza las versiones de las acciones utilizadas en los workflows de GitHub Actions. No son lo mismo, ya que cada uno gestiona dependencias diferentes.
- **Evidencia de ejecución:** PR #4 fusionado


## Entrada 3

- **Herramienta:** Claude
- **Prompt (literal, copiado tal cual):** Explícame qué hacen estas órdenes de GitHub CLI y para qué sirve cada una: gh pr merge, gh pr edit --body-file y gh api .../invitations.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** gh pr merge N --squash --delete-branch; gh pr edit 4 --body-file /tmp/pr4.md; gh api repos/pablohoyoss/reservasalud/invitations
- **Dónde lo usé (parte, archivo o pregunta):** Gestión del Pull Request desde la terminal.
- **Propósito (para qué lo necesitaba):** Quería realizar desde la terminal las mismas operaciones que indica la guía en la web y comprobar el estado de las invitaciones.
- **Qué hace (con mis palabras; línea a línea si es corto):** 
gh pr merge --squash --delete-branch: fusiona el Pull Request agrupando todos sus commits en uno solo y elimina la rama después de la fusión.

gh pr edit --body-file: permite modificar la descripción del Pull Request utilizando el contenido de un archivo como cuerpo del mensaje.

gh api .../invitations: consulta mediante la API de GitHub las invitaciones pendientes para colaborar en el repositorio.
- **Evidencia de ejecución:** PR #2 y #4 fusionados; Issues #1 y #3 cerrados

## Entrada 4

- **Herramienta:** Claude
- **Prompt (literal, copiado tal cual):** Explícame qué significa la variable ${ISSUE##*/} en este comando y cómo obtiene el número de la incidencia para utilizarlo en el Pull Request.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):**  Referencia a la incidencia en el Pull Request mediante Closes.
- **Propósito (para qué lo necesitaba):** Quería entender si el comando estaba utilizando correctamente el número de la incidencia en la referencia Closes.
- **Qué hace (con mis palabras; línea a línea si es corto):** 
La expresión ${ISSUE##*/} elimina de la variable ISSUE todo lo que aparece hasta la última barra /, dejando únicamente la parte final de la URL, que corresponde al número de la incidencia. Sin embargo, en el archivo .md hay que escribir manualmente el número de la incidencia en Closes, porque GitHub no ejecuta variables de Bash dentro de los archivos Markdown.
- **Evidencia de ejecución:** no aplica