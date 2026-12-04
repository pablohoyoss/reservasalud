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

Pendiente: se completa tras la segunda revisión (F.2, evidencia E8).
