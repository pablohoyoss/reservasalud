# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Parte 0 — Preparar el equipo

Versiones comprobadas:
- python3 --version → Python 3.12.3
- git --version → git version 2.43.0
- docker --version → Docker version 28.5.1, build e180ab8
- docker compose version → Docker Compose version v2.40.3-desktop.1
- make --version | head -1 → GNU Make 4.3
- docker ps -a --filter name=oralab-26ai → contenedor oralab-26ai presente (Exited)

**✎** La versión 2 de Docker Compose o posterior se utiliza porque es la versión actual que se integra directamente en Docker como un plugin, por eso se utiliza el comando `docker compose` en lugar de `docker-compose`. Compose V1 dejó de mantenerse en 2023, por lo que ya no recibe actualizaciones. Además, la versión 2 permite utilizar correctamente opciones como `depends_on` con `condition: service_healthy`, que sirve para esperar a que un servicio esté realmente preparado antes de iniciar otro.

### Parte A — ReservaSalud en GitHub

Repositorio: https://github.com/pablohoyoss/reservasalud
Evidencias E1, E2 y E2b guardadas (PR #6).

**✎** La diferencia es que, si copiamos una función de una IA y lo declaramos, seguimos siendo responsables de entender el código, revisarlo, adaptarlo e integrarlo en nuestro proyecto. En cambio, si dejamos que un agente haga nuestros commits, ya no queda claro qué cambios hemos realizado nosotros ni si entendemos realmente lo que estamos entregando.
En términos de nota, copiar código de una IA y declararlo correctamente no supone ninguna penalización, mientras que dejar que una IA realice los commits implica perder el mayor valor entre el 35 % de la nota o 3 puntos, incluso aunque entiendas el trabajo realizado.
Por eso la política distingue ambos casos: no se trata de prohibir el uso de IA, sino de asegurarse de que somos los autores del trabajo y podemos explicar y justificar nuestras decisiones.

### Parte B — Arranque y dominio

API y servicios levantados en los puertos del `compose.yaml`: API en 18000, Mailpit en 18025, PostgreSQL en 15432.

Evidencia E3: `docs/evidencias/lab2/E3_20261201T193102Z.txt`

**Paso B.3 — Reglas de negocio encontradas en `reservar` y `cancelar`:**

- reservar · especialidad que no existe entre las disponibles → 422 «Especialidad desconocida»
- reservar · falta el campo paciente o el campo teléfono → 422 «Faltan datos del paciente»
- reservar · teléfono con formato no válido (muy corto o con caracteres no numéricos) → 422 «Teléfono no válido»
- reservar · el campo inicio no tiene un formato de fecha válido → 422 «Fecha no válida»
- reservar · la fecha de inicio es anterior al momento actual → 422 «No se puede reservar en el pasado»
- reservar · fecha en sábado o domingo → 422 «La consulta no abre en fin de semana»
- reservar · minuto de inicio que no es múltiplo de 15 → 422 «Las citas empiezan cada 15 minutos»
- reservar · hora antes de las 8:00 o después de las 19:30 → 422 «Fuera del horario de consulta»
- reservar · no queda ningún profesional libre a esa hora → 409 «No hay profesionales libres»
- cancelar · cita_id no existe → 404 «La cita no existe»
- cancelar · la cita ya estaba cancelada → 409 «La cita ya estaba cancelada»
- cancelar · la cita ya ha pasado → 409 «La cita ya ha pasado»
- cancelar · quedan menos de 24 horas para la cita → 409 «Solo se puede cancelar con 24 horas de antelación»

**Paso B.4 — Mapa de componentes:**

```
curl/navegador → main.py → ServicioCitas
ServicioCitas → PostgreSQL (rojo, vía create_engine)
ServicioCitas → Mailpit/SMTP (rojo, vía smtplib)
ServicioCitas → reloj del sistema (rojo, vía datetime.now())
```

**✎** En el código aparecen 3 dependencias externas: `create_engine`, `smtplib` y `datetime.now`. Esto significa que la función `reservar()` depende de servicios y recursos externos para funcionar.
Si intentamos ejecutar `reservar()` sin Docker, al llegar a la conexión con PostgreSQL se producirá un error de conexión porque el servicio no está disponible y el programa se detendrá sin llegar a ejecutar el resto del código.
Esto demuestra que no podemos probar `reservar()` de forma aislada mientras `ServicioCitas` siga creando sus propias dependencias. Necesitamos tener todo el entorno real funcionando, que es precisamente el problema que resolveremos en la Parte G.

**Bloqueos de la sesión y cómo se resolvieron:**
- El enunciado usa los puertos 8000/8025, pero `compose.yaml` del repositorio usa 18000/18025 (suma de 10000 para no chocar con otros labs). Se adaptaron todas las órdenes a los puertos reales.
- Docker Desktop estaba cerrado al retomar la sesión, lo que impedía que `docker` funcionara en Ubuntu. Se resolvió abriendo Docker Desktop antes de usar la terminal.

### Parte C — Diagnóstico

**Paso C.1 — Línea base de SonarQube Cloud (main, commit 9b6f629)** · Evidencia E4

| Medida | Valor | ✎ Qué os dice |
|---|---|---|
| Lines of Code | 431 | Es un servicio relativamente pequeño, por lo que no parece tener demasiado código. |
| Maintainability rating y nº de issues | A · 0 issues | Aunque la mantenibilidad parece buena, eso no significa que el código sea fácil de modificar, ya que depende de servicios externos y cuesta probarlo. |
| Technical Debt | 36 min | Son pocos minutos de deuda técnica, lo que indica que SonarQube no detecta demasiados problemas de mantenimiento. |
| Technical Debt Ratio | 0,3 % | El porcentaje de deuda técnica es muy bajo en relación con el tamaño del código. |
| Security issues y Security Hotspots | 7 issues (rating E) · 0 hotspots | Hay un contraste entre la buena mantenibilidad y los problemas de seguridad detectados, que habría que revisar. |
| Duplications | 0,0 % | No hay código duplicado, aunque eso no significa necesariamente que el código esté bien diseñado o sea fácil de modificar. |

**Paso C.2 — Ruff y complejidad ciclomática**

`ruff check src` → 1 hallazgo (B904, `servicio_citas.py:79`).

V(G) según Ruff (`--select C901`, umbral 1): `reservar` 13 · `cancelar` 5 · `crear_tablas` 3 · `historial` 2. Las funciones de `main.py` tienen V(G) = 1.

**✎** Cálculo de V(G) para `cancelar`: P = 4, V(G) = P + 1 = 4 + 1 = 5.
Para `cancelar` hacen falta como mínimo 5 pruebas para recorrer todos sus caminos. Sin controlar el reloj, no podría escribir todas las pruebas con seguridad, porque algunas condiciones dependen de `datetime.now()` y el resultado puede cambiar según el momento en que se ejecuten.
De los 4 `if` de `cancelar`, los dos que comparan con `datetime.now()` («La cita ya ha pasado» y «Solo se puede cancelar con 24 horas de antelación») dependen del reloj y no se pueden controlar fácilmente. Por tanto, de las 5 pruebas mínimas, solo podría escribir con seguridad las que no dependen de la hora, es decir, 3 pruebas.

Según Ruff, `reservar` tiene una complejidad ciclomática de 13. Esto significa que necesita como mínimo 13 casos de prueba para recorrer todos sus caminos independientes y comprobar su comportamiento.

Propondría un umbral de 5, porque así intentamos que las funciones sean más sencillas y fáciles de probar y mantener. El umbral por defecto de Ruff es 10, por lo que `reservar`, con un valor de 13, lo superaría. Un umbral de 10 permite tener funciones algo más complejas y evita dividir demasiado el código, pero uno de 5 obliga a prestar más atención a la complejidad desde el principio.

**Paso C.3 — Hotspots y bus factor** · Evidencia E5

| Archivo | Cambios (commits) | Suma de V(G) | Cambios × V(G) |
|---|---|---|---|
| `src/citas_api/servicio_citas.py` | 10 | 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 | 15 |

**✎** El hotspot es servicio_citas.py, porque tiene un producto de 240 frente a los 15 de main.py. Esto significa que es 16 veces mayor. Es el archivo que más preocupa porque combina una complejidad elevada con muchos cambios, por lo que acumula más riesgo y deuda técnica.

Marta Ruiz realizó 8 de los 10 commits de servicio_citas.py, lo que representa un 80 % de los cambios. Esto supone un bus factor de 1, ya que prácticamente todo el conocimiento del archivo depende de una sola persona. Si Marta se marcha, el equipo podría tener muchas dificultades para entender y modificar el componente más complejo y modificado del proyecto.

De los 15 commits, solamente 4 siguen el formato Conventional Commits:
- chore: punto de partida del Lab 2
- feat(dominio): módulo agenda para la refactorización
- docs: README
- fix: cardiología dura 45 minutos

El resto utiliza mensajes más informales o descriptivos que no empiezan por un tipo válido seguido de dos puntos. Por ejemplo, arreglo cancelar: 24h y SMS contiene dos puntos, pero no cumple el formato porque no empieza por un tipo válido. Esto dificulta identificar rápidamente qué tipo de cambios se han realizado en cada commit y hace que el historial sea menos claro y organizado.

**Paso C.4 — Ratio de deuda técnica**

**✎**
1. Pregunta: ¿Qué proporción del coste de escribir `citas-api` habría que invertir para eliminar toda su deuda técnica y qué calificación le corresponde?
2. Datos: L = 431 líneas de código · D = 36 minutos de deuda técnica · c = 30 minutos por línea.
3. Fórmula: Ratio = D / (c × L)
4. Sustitución y cálculo: Ratio = 36 / (30 × 431) = 36 / 12930 = 0,002784 → 0,002784 × 100 = 0,2784 %
5. Comprobación: el resultado es aproximadamente 0,3 %, por lo que coincide con el valor que aparece en la evidencia E4 (`sqale_debt_ratio` = 0.3).
6. Interpretación: la calificación que le corresponde es una A, ya que está por debajo del 5 %. Sin embargo, esta nota no refleja realmente el miedo que tiene el equipo a modificar el código. Aunque la deuda técnica calculada es muy baja, hemos visto que `reservar` tiene una complejidad de 13, que `servicio_citas.py` es un hotspot 16 veces mayor que `main.py`, que el bus factor es de 1 y que existen 3 dependencias externas. Por tanto, tener una buena calificación de mantenibilidad no significa necesariamente que el código sea fácil de modificar o probar.

**Paso C.5 — Inyección SQL en `historial`**

La consulta de `historial` (línea 182) concatena el teléfono con un f-string en lugar de usar un parámetro. La consulta normal devuelve 1 cita; la inyección devuelve las 6 citas de todos los pacientes. Registrada en un aviso de seguridad privado (borrador) en GitHub, con severidad Critical y CWE-89.

**✎** Le hemos asignado una severidad Critical, porque cualquier persona puede aprovechar esta vulnerabilidad sin necesidad de autenticarse. Además, es relativamente fácil de explotar y permite acceder a información médica privada de todos los pacientes, lo que supone un riesgo muy importante para su privacidad.

Al haberla clasificado como crítica, disponemos de un máximo de 48 horas para corregirla, según el plan de seguridad de ReservaSalud.

Sí, SonarQube detectó la vulnerabilidad mediante la regla de inyección SQL `pythonsecurity:S3649`, con severidad BLOCKER, señalándola en la línea 179 en lugar de la 182, porque la 179 es donde se ejecuta la consulta y la 182 es donde se construye.
Aunque la herramienta la detectó, no era fácil identificar su gravedad mirando únicamente el resumen, ya que aparecían otros 6 problemas de seguridad, entre ellos dos relacionados con la contraseña de PostgreSQL, dos del Dockerfile y dos de STARTTLS. Además, el resumen solo mostraba 7 problemas y una calificación E de seguridad, mientras que la mantenibilidad tenía una A, lo que podía dar una impresión equivocada sobre el estado del código. Tampoco Ruff ni el cálculo de deuda técnica señalaron esta vulnerabilidad.
Esto demuestra que no basta con mirar las calificaciones generales de las herramientas, sino que hay que revisar los problemas uno por uno. En este caso, probar directamente el ataque fue lo que permitió comprobar el impacto real de la vulnerabilidad.

**Bloqueos de la Parte C y cómo se resolvieron:**
- Al añadir el proyecto en SonarQube Cloud entré por error en el asistente de crear organización («already bound»). Se resolvió entrando en la organización existente `pablohoyoss` y usando «Analyze new project».
- La API de la Parte C.5 también usa el puerto 18000 del `compose.yaml`, no el 8000 del enunciado.
- El formulario del aviso de seguridad pedía un mínimo de 150 caracteres en «Proof of concept»; se amplió la descripción sin incluir el ataque concreto.

## Sesión 2 (Partes D a F)

### Qué hice
- **Parte D:** plan de ACS v0.1 (RC-1 a RC-5, gates G0–G6, riesgos R1–R5) y ADR-0001 (PR #10). PabloVip preguntó (`question:`) por el alcance de V(G) ≤ 5 en G0; lo aclaré en el plan: el código heredado queda exento hasta la Parte G.
- **Parte E:** 32 casos de caracterización en 17 funciones (PR #13, Issue #11). Defecto fijado sin corregir: dos citas de cardiología solapadas van a la misma profesional (Issue #12). Inyección SQL corregida con prueba primero en rojo (E7a) y después en verde (E7b) (PR #14). Suite completa: 33 passed (E6).
- **Parte F:** revisión estructural propia (10 hallazgos) y auditoría de la revisión de Gemini (12 comentarios: 8 correctos, 2 discutibles, 3 alucinaciones) en `docs/revision-estructural.md`. Respuesta íntegra en E8.

### ✎ E.3 · Partición de equivalencia del horario
La regla (línea 86) usa `<` y `>` estrictos: 08:00 y 19:30 son válidas.

| Clase de equivalencia | ¿Válida? | Representante |
|---|---|---|
| Antes de la apertura | No (422) | 07:00 |
| Dentro del horario, múltiplo de 15 | Sí (201) | 12:00 |
| Después del último inicio | No (422) | 21:00 |
| Minuto que no es múltiplo de 15 | No (422) | 10:10 |
| Sábado o domingo | No (422) | sábado 10:00 |

### ✎ E.3 · Valores límite (paso de 15 min)

| Límite | Justo debajo | En el límite | Justo encima |
|---|---|---|---|
| Apertura 08:00 | 07:45 → 422 | 08:00 → 201 | 08:15 → 201 |
| Último inicio 19:30 | 19:15 → 201 | 19:30 → 201 | 19:45 → 422 |

Pregunta incómoda: una cita de cardiología a las 19:30 se acepta y termina a las 20:15, fuera del horario. Solo se valida la hora de inicio. Queda fijado en `test_cardiologia_a_las_19_30_termina_a_las_20_15`.

### ✎ E.4 · La regla de las 24 horas
No la caracterizo. Para cancelar con menos de 24 h de margen, la cita tendría que ser mañana; pero si mañana es sábado, o ya son más de las 19:30, `reservar` la rechaza antes, porque compara con `datetime.now()` (líneas 80 y 155). La prueba pasaría o fallaría según el día y la hora de ejecución: sería no determinista. Se resuelve en la Parte G con el puerto `Reloj` y el stub `RelojFijo`.

### ✎ F.3 · Comparación de las dos revisiones
- **Lo que vi yo y la IA no:** que `datetime.now()` es una dependencia que impide probar la regla de 24 h (Gemini propone probarla con dobles de repositorio y notificador, pero sin reloj: seguiría sin ser determinista); el Long Method de `reservar` con V(G) = 13; la cardiología de las 19:30 que termina a las 20:15.
- **Lo que vio la IA y yo no:** el error 500 con fechas con huso horario (comprobado con `curl`), la condición de carrera entre `SELECT` e `INSERT`, la cita guardada sin aviso si falla el SMTP tras el commit, el N+1 del historial y las credenciales por defecto.
- **¿Detectó la inyección SQL?** Sí, pero en la línea equivocada (153 en vez de 182). Todos sus números de línea iban desplazados unas 29.
- **Coste de comprobarla:** con la caracterización y `curl`, unos 20 minutos. Sin pruebas, afirmaciones como «validar con Pydantic no cambia nada» o «07:59 prueba el horario» habría tenido que comprobarlas a mano una a una: estimo más de una hora.

### Bloqueos y cómo los resolví
- La terminal corta los pegados largos: archivos en bloques cortos con `cat >>` y comprobación con `wc -l`.
- Las revisiones de PabloVip no aparecían en GitHub: lo verifiqué con `gh api .../reviews` y le pedí que las enviara. El #14 se fusionó sin aprobación (no obligatoria hasta la Parte I) tras quitar la solicitud.
- La copia de la respuesta de Gemini perdía saltos de línea: usé el botón «Copiar» y lo anoté en la cabecera de E8, sin editar el texto.
- Revisión al compañero (F.4): no tengo repositorio asignado, así que la hice en el de mi revisor, PabloVip (2026-12-05). Cuatro comentarios con Conventional Comments: [praise sobre el orden de las validaciones](https://github.com/PabloVip/reservasalud/pull/9#issuecomment-7436578552), [praise sobre el prefijo del teléfono](https://github.com/PabloVip/reservasalud/pull/9#issuecomment-7436579365), [question sobre la evidencia del riesgo R5](https://github.com/PabloVip/reservasalud/pull/15#issuecomment-7436580066) y [suggestion sobre el SMS en fin de semana](https://github.com/PabloVip/reservasalud/pull/9#issuecomment-7436580656).


## Sesión 3 (Partes G y H)

### Qué hice (Parte G)
- Refactorización a puertos y adaptadores en 5 commits, uno por paso (dominio → casos de uso → adaptadores → raíz de composición → retirar el heredado), con las 33 pruebas de caracterización en verde después de cada uno (E9, PR #18).
- `validar_solicitud` dividida en tres funciones para cumplir el RC-3 (V(G) ≤ 5): la versión de la guía tenía V(G) = 8. Mismo orden de validación, así que los mismos mensajes.
- 16 pruebas unitarias con fake (`RepositorioEnMemoria`), spy (`NotificadorEspia`) y stub (`RelojFijo`), incluida la regla de las 24 h con valores límite (E10b, con Docker parado).

### ✎ G.2 · Las flechas rojas convertidas en puertos
Las tres flechas rojas del mapa de la Parte B (de `ServicioCitas` hacia algo que no es Python puro) son ahora tres puertos:
- PostgreSQL → `RepositorioCitas` (adaptador `RepositorioCitasSQL`; en pruebas, `RepositorioEnMemoria`).
- Servidor SMTP (Mailpit) → `Notificador` (adaptador `NotificadorSMTP`; en pruebas, `NotificadorEspia`).
- Reloj del sistema → `Reloj` (adaptador `RelojSistema`; en pruebas, `RelojFijo`).

El reloj es un puerto porque `datetime.now()` es una entrada externa escondida: cambia en cada ejecución. Mientras la lógica la llamaba directamente, la regla de las 24 h daba un resultado distinto según el día y la hora (Parte E.4). Inyectado como puerto, la prueba decide qué hora es y el resultado es siempre el mismo.

### ✎ G.8 · ¿Cuánto cuesta una suite que no es una pirámide?
Mediciones propias (E10a, media de 5 ejecuciones): t_c = 193,3 ms por prueba de caracterización (33 pruebas) y t_u = 7,4 ms por prueba unitaria (16 pruebas).

- T_todas = N × t_c = 400 × 193,3 ms = 77 320 ms ≈ 77,3 s.
- T_pirámide = f × N × t_u + (1 − f) × N × t_c = 0,9 × 400 × 7,4 + 0,1 × 400 × 193,3 = 2 664 + 7 732 = 10 396 ms ≈ 10,4 s.
- Cociente: 77,3 / 10,4 ≈ 7,4. Comprobación: está entre 1 y t_c / t_u ≈ 26,1.

**Interpretación.** Con 400 pruebas, la pirámide es unas 7,4 veces más rápida: 10 s frente a 77 s en cada ejecución. Mi RC-3 (V(G) ≤ 5 por función nueva) se cumple: `ruff check src --select C901` con `max-complexity=5` no da ningún hallazgo, y la máxima es 5 (`_validar_horario`). Aun así, el RC-3 no mide la velocidad ni la independencia de Docker, que son la prueba más directa de que el código se puede probar; lo revisaré en el cierre del plan. La prueba de las 24 h ya es determinista: `RelojFijo` fija «ahora» en el lunes 23/11/2026 a las 9:00 y pasa con 24 h 1 min, 24 h exactas y falla con 23 h 59 min, se ejecute cuando se ejecute.

### Qué hice (Parte H)
- Tres contratos de import-linter en `pyproject.toml` (capas, dominio sin frameworks, casos de uso sin tecnología) y ADR-0002. Prueba de fuego con dos imports prohibidos en `dominio/modelos.py`: 2 contratos rotos (E11a, código 1). Deshecho el cambio: 3 kept, 0 broken (E11b).

### ✎ H.2 · ¿Por qué se rompe también el contrato de los casos de uso?
Porque import-linter comprueba los imports directos **e indirectos**. No toqué `aplicacion/`, pero `aplicacion/citas.py` importa `dominio.modelos` (línea 5), y `modelos.py` pasó a importar `smtplib` y `sqlalchemy`. La cadena `aplicacion.citas → dominio.modelos → smtplib` hace que los casos de uso dependan de la tecnología sin haber escrito ningún import nuevo. Las dependencias transitivas no aparecen en el diff de un PR: por eso una revisión manual no las ve y un contrato sí.

## Sesión 4 (Partes I y J)

### Qué hice (Parte I)
- **G0:** pre-commit con Ruff (C901 con `max-complexity = 5`, RC-3), Gitleaks, import-linter y comprobaciones de archivos, todo fijado por SHA. La primera ejecución corrigió espacios en `lab2-ia.md` y en la bitácora; las evidencias están excluidas a propósito.
- **G1 y G2:** workflow `calidad.yml` con cuatro jobs y regla propia de Semgrep `sql-construida-con-cadenas`. SonarQube Cloud pasa a analizar desde el pipeline con `coverage.xml` (análisis automático desactivado).
- **CVE:** Trivy bloqueó el PR por 4 CVE altas en `python-multipart` (E13a). No se usaba (entró en `af6ec61 wip justificantes`): eliminada (ADR-0003), checks en verde (E13b) y PR #5 de Dependabot cerrado sin fusionar. Las 8 alertas de Dependabot eran de ese paquete.
- **G3:** CODEOWNERS con `@pablohoyoss` y `@PabloVip` y ruleset con 1 aprobación de code owner, aprobaciones que caducan con un push nuevo, conversaciones resueltas y los 4 checks obligatorios.
- **Pruebas de fuego:** Gitleaks (E12a, el token sale como REDACTED), import-linter (E12b), Semgrep (E14a; las pruebas de caracterización también fallaron: dos gates para el mismo fallo) y G3 (E14b y E14c).

### Observaciones
- En la Parte F el quality gate de SonarQube salía «Passed» con 0,0 % de cobertura: el análisis automático no podía medirla y no evaluaba esa condición. Desde G2 la cobertura viene de `coverage.xml` y la condición se evalúa de verdad.
- En la E14b, `gh` sugiere `--admin` para saltarse la regla. No funciona porque la lista de excepciones del ruleset está vacía: ni el administrador puede fusionar sin aprobación.
- Para el PR de prueba de G3, que salía de `main` antes de que existiera `.pre-commit-config.yaml`, usé `PRE_COMMIT_ALLOW_NO_CONFIG=1`, la variable que el propio pre-commit indica cuando no hay configuración (no hay ningún gate que saltarse). Nunca `--no-verify`.
- Pendiente (Issue #26): sugerencia de @PabloVip para que Trivy escanee también `requirements-dev.txt`.

### ✎ I.4 · Trivy en el pipeline frente a Dependabot
- **Trivy (G1) avisa en el momento del cambio y bloquea:** ningún PR entra en `main` con una CVE alta o crítica que tenga corrección. Es preventivo: actúa cuando alguien toca el código, y el autor no puede ignorarlo.
- **Dependabot avisa aunque nadie toque el código:** vigila el repositorio de forma continua y abre alertas y PR cuando se publica una CVE nueva. Si mañana sale una CVE de `fastapi` (hoy limpia), Trivy no la verá hasta el siguiente PR; Dependabot la avisa ese mismo día.
- **Se complementan:** Trivy impide que entre algo vulnerable y Dependabot descubre lo que ya estaba dentro y se ha vuelto vulnerable. Además, Dependabot propone una solución (subir de versión), pero la decisión es del ingeniero: aquí la mejor corrección era eliminar la dependencia (ADR-0003, PR #5 cerrado sin fusionar).

### Qué hice (Parte J)
- Plan v0.1 cerrado: G0 a G3 pasan a «Implantado» con su archivo o check como evidencia, y la excepción del código heredado desaparece (se retiró en la Parte G). Columna v1.0.0 de la §12: V(G) máxima 13 → 5, hotspot 240 → 18, seguridad 7 · E → 0 · A, 1 → 49 pruebas, cobertura 99,3 % y Conventional Commits 4 de 15 → 17 de 28.
- Añadida a la §12 la métrica «Tiempo de las pruebas unitarias» (7,4 ms, sin Docker): mi RC-3 mide la complejidad, pero no si el código se puede probar de verdad. Lo revisaré como requisito en el plan del Lab 3.
- Al preparar la §12, SonarQube marcó como BLOCKER la contraseña por defecto de `DATABASE_URL` en `api/app.py`, que yo había mantenido del código heredado (y que en la auditoría de la IA clasifiqué como «Discutible»). La retiré en el #24 antes de su aprobación: la API exige ahora la variable de entorno.
- Versión 1.0.0 en `pyproject.toml`, enlaces de todas las evidencias en `INDICE.md` y verificador sin FALTA. PR del cierre aprobado por PabloVip; Release v1.0.0 con el paquete de evidencias (E15).
