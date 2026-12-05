# ADR-0003: Eliminar python-multipart, sin uso y con 4 CVE altas

- **Estado:** aceptada
- **Fecha:** 2026-12-04
- **Decisores:** responsable de calidad de citas-api (autor), revisor asignado (code owner)

## Contexto
G1 (Trivy, E13a) bloquea el PR por 4 vulnerabilidades altas en `python-multipart 0.0.17`: CVE-2024-53981 (corregida en 0.0.18), CVE-2026-24486 (0.0.22), CVE-2026-42561 (0.0.27) y CVE-2026-53539 (0.0.30). Dependabot ha detectado las mismas y propone subirla de versión (PR #5).

Antes de decidir comprobamos si se usa: ningún archivo de `src/` la importa ni usa `Form` o `UploadFile` de FastAPI; `pip show` no muestra ningún paquete que dependa de ella (`Required-by` vacío); y `git log -- requirements.in` muestra que entró en el commit `af6ec61 wip justificantes`, para subir justificantes médicos, una función que nunca se terminó.

## Opciones consideradas
1. **Actualizarla** a 0.0.30, como propone Dependabot (PR #5).
2. **Eliminarla** de `requirements.in` y regenerar el lockfile.
3. **Aceptar el riesgo** documentándolo, con una excepción en Trivy.

## Decisión
Elegimos la opción 2.
- La **opción 1** corrige las 4 CVE de hoy, pero mantiene una dependencia que no aporta nada: cada CVE futura de `python-multipart` volvería a bloquear G1 y a pedir trabajo, a cambio de nada.
- La **opción 3** no tiene sentido para algo que no se usa: aceptar un riesgo solo se justifica cuando quitarlo cuesta más de lo que vale, y aquí quitarlo cuesta dos líneas.
- Eliminarla reduce la superficie de ataque y la cadena de suministro: es la mejor corrección posible para una dependencia sin uso.

## Consecuencias
- Positivas: G1 vuelve a verde (E13b) y las alertas de Dependabot se cierran solas al salir la dependencia del lockfile. Una dependencia menos que vigilar.
- Negativas (lo que aceptamos pagar): si algún día se implementa la subida de justificantes, habrá que volver a añadirla, en su versión corregida y con su propio PR y revisión.
- Cómo sabremos si nos equivocamos (indicador y umbral): si alguna prueba o el arranque de la API fallara por falta del paquete. Umbral: 0 fallos; lo comprobamos con la suite completa (49 passed) y en G1. Cerramos el PR #5 de Dependabot sin fusionar, enlazando esta ADR.
