# Revisión estructural de `servicio_citas.py`

Versión revisada: `main` en `f4702b1`, antes de la corrección del #14. Referencias: Tema 2, §2.2 (Conventional Comments) y §2.5 (code smells y SOLID).

## 1. Revisión propia (F.1)

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| SRP | `ServicioCitas` (29-201) | Alta | **issue (blocking):** la clase valida, persiste, asigna profesional, envía SMS y traduce errores a HTTP: cinco motivos para cambiar. Propongo separar dominio, casos de uso y adaptadores (ADR-0001). |
| DIP | `__init__` (31-37), 131 y 172 | Alta | **issue (blocking):** el servicio crea sus dependencias (`create_engine`, `smtplib.SMTP`) en vez de recibirlas, así que no se puede probar sin Docker. Propongo puertos `RepositorioCitas` y `Notificador` inyectados por el constructor. |
| DIP (reloj) | 80, 153 y 155 | Alta | **issue (blocking):** `datetime.now()` dentro de la lógica impide probar la regla de las 24 h de forma determinista (ver E.4). Propongo un puerto `Reloj` y `RelojFijo` en las pruebas. |
| Capa que conoce HTTP | 12, 70-111 y 150-157 | Media | **issue (non-blocking):** la lógica de negocio lanza `HTTPException` de FastAPI. Propongo errores de dominio (`DatosNoValidos`, `SinDisponibilidad`…) que la capa api traduzca a 404, 409 y 422. |
| OCP · dos fuentes de verdad | 15 y 88-91 | Media | **issue (non-blocking):** la duración está en `DURACIONES` y otra vez en el `if esp == "cardiologia"`. Una especialidad de 60 min obligaría a tocar dos sitios, y `/especialidades` podría mentir. Propongo `timedelta(minutes=DURACIONES[esp])`. |
| DRY | 122-133 y 163-174 | Media | **suggestion (non-blocking):** el envío del SMS (`EmailMessage` + SMTP) está duplicado en `reservar` y `cancelar`. Propongo un único `Notificador.enviar(telefono, asunto, texto)`. |
| Long Method | `reservar` (67-141) | Alta | **suggestion (non-blocking):** 75 líneas y V(G) = 13, frente al umbral de 5 del plan para código nuevo. Propongo extraer `validar_solicitud` como función pura del dominio. |
| Seguridad · CWE-89 | 182 | Crítica | **issue (blocking):** el teléfono se mete en el SQL con una f-string (inyección SQL). Corregido en el #14 con el parámetro `:t` y una prueba de regresión (E7a/E7b). |
| Recurso sin cerrar | 131-133 y 172-174 | Baja | **suggestion (non-blocking):** si `send_message` falla, `s.quit()` no se ejecuta y la conexión queda abierta. Propongo `with smtplib.SMTP(...) as s:`. |
| Corrección · solapes | 100-106 | Media | **question (non-blocking):** solo se comprueba `inicio = :i`, no si dos citas se solapan. ¿Es intencionado? Fijado en la caracterización e Issue #12. |

## 2. Auditoría de la revisión de IA (F.3)

Segunda revisión: Google Gemini (4 Hydrogen), chat, 2026-12-04, sobre la versión 0.9 (`f4702b1`). Respuesta íntegra en `docs/evidencias/lab2/E8_revision-ia.md`. Las líneas citadas por Gemini van desplazadas unas 29 respecto al archivo real; se indica la línea real.

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| Inyección SQL en `historial` (cita 153-156) | Correcto | Real en la línea 182 (`sed -n '182p'`); E7a en rojo; SonarQube S3649. La 153 es `if fila.inicio < datetime.now()` de `cancelar`. |
| Credenciales por defecto en `DATABASE_URL` (28-31) | Discutible | Existen (línea 33), pero son las de desarrollo de `compose.yaml`. Fallar si falta la variable es razonable en producción; la raíz de composición de la guía (G.5) mantiene un valor por defecto para desarrollo. |
| Inyección de cabeceras SMTP con `\r\n` en el teléfono | Alucinación | Imposible: la línea 74 solo admite dígitos. Con `"600111222\r\nBcc: x@y.test"` la API responde 422 «Teléfono no válido». |
| SMTP sin `with`: la conexión queda abierta si falla el envío | Correcto | Líneas 131-133 y 172-174. Coincide con mi fila «Recurso sin cerrar». |
| Si falla el SMTP tras el commit, la cita queda creada sin aviso | Correcto | El `with self.engine.begin()` (93-119) confirma la transacción antes de enviar (131): un error SMTP da 500 con la cita ya guardada. |
| Solapes no detectados (cita 90-98) | Correcto | Líneas reales 100-106. Lo fija `test_cardiologia_10_00_y_10_15_van_a_la_misma_profesional` (Issue #12). |
| Condición de carrera entre `SELECT count(*)` e `INSERT` | Correcto | Líneas 99-119, sin bloqueo ni restricción en la tabla. En READ COMMITTED cada sentencia solo ve lo confirmado (documentación de PostgreSQL). No reproducido con una prueba concurrente. |
| Fecha con huso horario: `TypeError` al comparar con `datetime.now()` | Correcto | `inicio` = `2026-12-14T10:00:00+01:00` → HTTP 500 (comparación aware/naive en la línea 80). |
| N+1 en `historial` | Correcto | Líneas 186-190: una consulta por cita. Se aplaza a propósito (guía G.4: refactorizar, no optimizar sin datos; Lab 5). |
| Delegar la validación a un modelo Pydantic | Discutible | Pydantic responde 422 con `detail` como lista de errores, no como el texto actual: rompería `test_datos_no_validos_devuelven_422_sin_sms` (6 casos). |
| Pruebas de borde del horario con 07:59 y 19:31 | Alucinación | Esos valores no prueban el horario: salta antes la regla de 15 min (línea 84) y la API responde «Las citas empiezan cada 15 minutos». Los límites correctos son 07:45 y 19:45 (`test_horario.py`). |
| Números de línea de toda la revisión | Alucinación | Desplazados unas 29 líneas: la inyección no está en la 153 sino en la 182, y `DATABASE_URL` en la 33, no en la 28-31. |
