# Plan de ACS · ReservaSalud · citas-api · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-03 | E035 | Línea base, RC-n, gates G0–G3, riesgos y ADR-0001 (Lab 2) |

## 1. Propósito, alcance y contexto  ·  Lab 2

**Producto:** ReservaSalud es una plataforma SaaS de citas médicas para clínicas privadas en España. `citas-api` es su API de gestión de citas, desarrollada en un fin de semana para realizar una demo con una clínica piloto y que actualmente ya está en producción.

**Usuarios:** Los pacientes utilizan la web para reservar sus citas y reciben un SMS de confirmación. El personal de recepción también puede gestionar las reservas y las clínicas utilizan los datos para organizar y consultar las citas de sus pacientes.

**Características críticas ISO/IEC 25010:2023:**
- **Seguridad:** Es importante porque la API maneja datos personales y de salud de los pacientes. En el diagnóstico C.5 se encontró una vulnerabilidad de inyección SQL que permitía consultar citas de otros pacientes sin autenticación.
- **Fiabilidad:** Es fundamental porque si falla una reserva o no llega el SMS de confirmación, el paciente puede quedarse sin saber si su cita está correctamente registrada.
- **Capacidad de interacción:** Es importante porque tanto los pacientes como el personal de recepción necesitan utilizar la plataforma de forma sencilla para reservar y gestionar citas sin dificultades.
- **Mantenibilidad:** Es necesaria porque el diagnóstico mostró problemas de complejidad y concentración del conocimiento: `servicio_citas.py` es un hotspot, tiene un bus factor de 1 y la función `reservar` presenta un V(G) de 13.

**Línea base (Parte C, commit 9b6f629; evidencias E4 y E5):**
- 431 líneas de código; deuda técnica de 36 min (ratio 0,3 %, mantenibilidad A).
- 7 vulnerabilidades (seguridad E), entre ellas una inyección SQL BLOCKER en `historial`.
- V(G) máxima: 13 (`reservar`); hotspot `servicio_citas.py` con 240 (16 veces `main.py`).
- Bus factor 1: el 80 % de los cambios de `servicio_citas.py` son de una sola persona.
- 1 prueba automática (de ejemplo); 4 de 15 commits siguen Conventional Commits.

**Requisitos de calidad medibles:**

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en main | import-linter en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad para ser probado | V(G) ≤ 5 por función nueva (sin excepciones: el código heredado se retiró en la Parte G, PR #18) | Ruff (C901) en los gates G0 y G1 |
| RC-4 | Mantenibilidad · Capacidad para ser modificado | Ratio de deuda técnica del código nuevo ≤ 5 % | SonarQube en el gate G2 |
| RC-5 | Eficiencia de rendimiento · Comportamiento temporal | Al menos el 95 % de las peticiones de «Reservar cita» responderán en menos de 2 segundos | Se medirá en el Lab 5 con monitorización en producción y pruebas de rendimiento |

**Justificación de los umbrales:**
- **RC-3:** En la Parte C.2 vimos que la función `reservar` tiene un V(G) de 13, por lo que es bastante compleja. He elegido 5 como límite para que las funciones nuevas sean más sencillas y fáciles de probar.
- **RC-4:** Actualmente el ratio de deuda técnica es del 0,3 %, por lo que está bastante por debajo del límite del 5 % que permite mantener la nota A. Quiero evitar que el código nuevo aumente demasiado la deuda técnica.
- **RC-5:** Actualmente no tenemos datos para saber cuánto tarda en responder esta funcionalidad. He elegido el 95 % en menos de 2 segundos como borrador del SLO, que se podrá ajustar en el Lab 5 con datos reales para que los usuarios puedan reservar una cita sin tener que esperar demasiado.

## 2. Marco normativo  ·  Lab 2

**RGPD:** ReservaSalud trata datos personales de los pacientes, como nombres, teléfonos y datos relacionados con sus citas médicas. Las especialidades médicas, como cardiología, son datos relativos a la salud y, por tanto, pertenecen a las categorías especiales del artículo 9 del RGPD.
- **Pruebas:** Se utilizarán únicamente datos ficticios, como «Paciente Prueba Uno» y teléfonos del tipo 600 111 XXX, evitando utilizar información de pacientes reales.
- **Registros (logs):** No se deben guardar nombres, teléfonos ni especialidades médicas de los pacientes en los logs. Si es necesario registrar información, se deberán enmascarar los datos personales para evitar identificar a los pacientes.
- **Prompts a una IA:** No se deben introducir datos reales de pacientes ni información confidencial en herramientas de IA externas. Para trabajar con ellas se utilizarán datos ficticios y código sin información sensible.

**NIS2:** Considero que NIS2 puede ser aplicable a ReservaSalud porque ofrece un servicio relacionado con el sector sanitario, que es uno de los sectores considerados críticos. Por ello, habría que revisar si la empresa y el servicio cumplen los criterios para entrar dentro de su ámbito de aplicación y qué obligaciones de ciberseguridad tendría que cumplir.

**AI Act:** La IA de sugerencia de huecos se utiliza para recomendar horarios disponibles para las citas médicas. El plan del Tema 3 la clasifica inicialmente como un sistema de riesgo mínimo, ya que únicamente sugiere horarios y no toma decisiones médicas sobre los pacientes. En el Lab 3 se comprobará si esta clasificación es correcta y si cambiaría en caso de que la IA llegase a tomar decisiones que afectasen directamente a los pacientes.

## 3. Organización y roles  ·  Lab 2

| Actividad | Autor (E035) | Revisor asignado | Profesor (Tech Lead) |
|---|---|---|---|
| Escribir código, pruebas y documentación | R/A | I | I |
| Revisar y aprobar un PR | C | R/A | I |
| Cambiar el plan de ACS (umbrales, gates) | R | C | A |
| Excepción a un gate (break-glass) | C | C | R/A |
| Corregir una vulnerabilidad | R/A | C | I |

R = lo realiza · A = responde y decide · C = se le consulta · I = se le informa.

En esta distribución, el profesor (Tech Lead) tiene la última palabra en los cambios del plan de ACS y en las excepciones a los gates. El autor se encarga del desarrollo y de corregir los problemas encontrados.

**CODEOWNERS:** Los propietarios del código en `.github/CODEOWNERS` serán los roles de Autor (E035) y Revisor asignado. En la práctica, el Revisor asignado será quien apruebe cada PR, ya que GitHub no permite que el autor apruebe sus propios cambios.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2

Un PR está terminado cuando:
- [ ] **Título:** Sigue el formato de Conventional Commits (`feat`, `fix`, `refactor`, etc.), con un tipo y una descripción breve.
- [ ] **Issue:** Incluye el Issue correspondiente en el apartado «Linked issue» de la plantilla del PR. Si el PR no tiene un Issue asociado, se indica «N/A» en «Linked issue» y se explica el motivo.
- [ ] **Plantilla del PR:** Se ha utilizado la plantilla oficial y se han rellenado todos sus apartados.
- [ ] **Gates:** Todos los gates obligatorios pasan correctamente. Si alguno falla, no se integra el PR sin resolverlo o tener una excepción aprobada (break-glass).
- [ ] **Pruebas de caracterización:** Se han incluido y ejecutado las pruebas necesarias para comprobar que el comportamiento anterior sigue funcionando.
- [ ] **Evidencias:** Se generan archivos de texto mediante `scripts/evidencia.sh`, incluyendo el código y el commit en la cabecera. Las capturas solo se utilizan cuando no existe una salida de texto y la fila correspondiente de `INDICE.md` incluye el enlace al PR.
- [ ] **Historial:** No se realiza `force push` en una rama que tenga un PR abierto.
- [ ] **Uso de IA:** Si se ha utilizado IA, se documenta su uso en `docs/lab2-ia.md`, indicando para qué se utilizó y qué partes fueron revisadas por el autor.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

**Punto de partida:** Actualmente solo existe una prueba, que es la de ejemplo situada en `tests/caracterizacion/`.

**Pirámide objetivo:**
- **Unitarias:** Comprueban funciones y componentes de forma aislada utilizando dobles de prueba (fake, stub y spy) y un reloj fijo. No necesitan Docker, son rápidas y deterministas, y serán la base más amplia de la pirámide.
- **Caracterización / integración:** Comprueban el comportamiento actual de la API utilizando PostgreSQL y Mailpit reales. Necesitan Docker y son más lentas, pero permiten asegurar que el comportamiento se mantiene antes de refactorizar.
- **Extremo a extremo:** Comprueban la API completa desde fuera, simulando el uso que haría un usuario. Se incorporarán en el Lab 3.

**Por qué esta forma:** Quiero que la mayor parte de las pruebas sean unitarias porque son rápidas y no necesitan Docker. En el B.4 vimos que actualmente `reservar` no se puede probar sin Docker, lo que dificulta su comprobación. Además, en el C.2 vimos que el reloj puede provocar resultados no deterministas, por lo que utilizar un reloj fijo ayudará a conseguir pruebas más fiables.

La estrategia se completará en el Lab 3.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Criterio (herramienta) | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 | Estilo, secretos y arquitectura (pre-commit con Ruff, Gitleaks e import-linter) | 0 secretos detectados, 0 contratos rotos y V(G) ≤ 5 por función nueva (sin excepciones: el código heredado se retiró en la Parte G, PR #18) | Hard local: si alguna comprobación falla, se bloquea el commit. | Autor (E035) | `.pre-commit-config.yaml`; E12a, E12b | Implantado (Lab 2) |
| G1 | Build, pruebas, SAST y SCA (GitHub Actions con pytest, Semgrep y Trivy) | Build correcto, 0 pruebas fallidas y 0 vulnerabilidades altas o críticas bloqueantes | Hard: si falla algún check obligatorio, no se permite fusionar el PR. | Autor (E035) | Checks «G1 · …» de `.github/workflows/calidad.yml`; E13a, E13b, E14a | Implantado (Lab 2) |
| G2 | Calidad del código nuevo, Clean as You Code (SonarQube Cloud, Sonar way) | Quality Gate Sonar way en verde y deuda técnica del código nuevo ≤ 5 % | Hard: si no se supera el Quality Gate, no se puede fusionar el PR. | Autor (E035) | Check «G2 · SonarQube Cloud (Sonar way)»; E13b | Implantado (Lab 2) |
| G3 | Aprobación de un propietario del código (CODEOWNERS y ruleset) | 1 aprobación obligatoria de un Code Owner | Hard: no se permite fusionar el PR sin la aprobación de un propietario del código. | Revisor asignado | `.github/CODEOWNERS` y ruleset «main protegida»; E2, E14b, E14c | Implantado (Lab 2) |
| G4 | Cadena de suministro | — | — | — | — | Planificado (Lab 4) |
| G5 | Validación | — | — | — | — | Planificado (Lab 3) |
| G6 | Análisis canary | — | — | — | — | Planificado (Lab 5) |

**Aclaración sobre G0 y G1:** G0 se ejecuta en el equipo local antes de realizar un commit y bloquea la operación si encuentra algún problema. Sin embargo, se puede saltar utilizando `--no-verify`, por lo que no es un control completamente obligatorio. Para evitarlo, G1 vuelve a ejecutar las comprobaciones en GitHub Actions, donde los checks son obligatorios y no permiten fusionar el PR si alguno falla.

**Política de excepciones (break-glass):** Cuando un gate bloquea una operación por una emergencia, el autor solicitará la excepción explicando el motivo. El profesor (Tech Lead) tendrá que aprobarla y la excepción deberá quedar registrada y justificada para dejar constancia de por qué se ha permitido saltarse el gate.

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

**Plazos de corrección por severidad:**

| Severidad | Plazo |
|---|---|
| Crítica | 48 horas |
| Alta | 7 días |
| Media | 30 días |
| Baja | No especificado en el plan |

**Controles al terminar el Lab 2:**
- **SAST:** Semgrep analiza el código en cada PR mediante GitHub Actions para detectar posibles vulnerabilidades. Además, cuenta con una regla propia (`sql-construida-con-cadenas`) que detecta consultas SQL construidas dinámicamente y ayuda a evitar nuevas inyecciones SQL. SonarQube Cloud también realiza análisis estático del código.
- **SCA:** Trivy analiza las dependencias en el pipeline G1 para encontrar vulnerabilidades conocidas. Dependabot vigila continuamente las dependencias en GitHub, avisa cuando aparecen nuevas vulnerabilidades y propone PR para actualizarlas.
- **Secretos:** Gitleaks busca contraseñas, tokens y claves antes de cada commit mediante el gate G0 (pre-commit). Es importante porque también se detectó una contraseña de PostgreSQL en `compose.yaml`.
- **Gestión de vulnerabilidades:** Cuando encontré la inyección SQL en el historial de pacientes, utilicé un borrador de GitHub Security Advisory en lugar de crear un Issue público. Así, la información sobre el fallo no queda expuesta públicamente mientras se prepara la corrección. Después se corrige mediante un PR y se cierra el aviso cuando la vulnerabilidad está solucionada.

**Explotación activa:** Si detecto que alguien está aprovechando una vulnerabilidad, se deberá comunicar el incidente mediante una alerta temprana al CSIRT nacional en menos de 24 horas, siguiendo los requisitos de NIS2. El profesor (Tech Lead) será el encargado de coordinar la comunicación y el autor (E035) aportará la información técnica necesaria. Si además se produce una fuga de datos personales, se valorará notificarlo a la AEPD en un plazo de 72 horas.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Línea base (Lab 2, Parte C) | v1.0.0 (Parte J) |
|---|---|---|
| Líneas de código | 431 | 388 (solo `src/`; la línea base incluía pruebas y scripts) |
| Deuda técnica / ratio | 36 min · 0,3 % | 0 min · 0,0 % |
| Mantenibilidad (rating) | A | A |
| Seguridad (vulnerabilidades y rating) | 7 · E (incluye inyección SQL BLOCKER en `historial`) | 0 · A (inyección SQL corregida en #14; contraseña por defecto retirada en #24) |
| V(G) máxima | 13 (`reservar`) | 5 (`_validar_horario`) |
| Hotspot (cambios × V(G)) | 240 en `servicio_citas.py` (16 × `main.py`) | 18 en `dominio/modelos.py` (1 cambio × 18); `servicio_citas.py` retirado (#18) |
| Bus factor de `servicio_citas.py` | 1 (80 % de los cambios de una persona) | Archivo retirado. El código nuevo es de una persona (E035): mitigado con CODEOWNERS de dos personas y revisión obligatoria (G3) |
| Pruebas automáticas | 1 (de ejemplo) | 49 (33 de caracterización + 16 unitarias) |
| Tiempo de las pruebas unitarias | No había pruebas unitarias | 7,4 ms por prueba, sin Docker (E10a, E10b) |
| Cobertura | No disponible (análisis automático de SonarQube) | 99,3 % (SonarQube desde CI; 98 % de líneas y ramas con pytest-cov) |
| Commits con Conventional Commits | 4 de 15 | 17 de 28 (todos los del Lab 2) |

Fuentes: línea base, evidencias E4 y E5 y bitácora de la sesión 1; v1.0.0, evidencias E9 a E14 y análisis de SonarQube Cloud de `main` desde CI (2026-12-05).

## 13. Riesgos  ·  Lab 2

| ID | Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | Que Marta deje el proyecto y se pierda gran parte del conocimiento de `servicio_citas.py`, ya que ha realizado el 80 % de los cambios. | Alta | Alto, porque sería complicado mantener el servicio y solucionar errores sin depender de una sola persona. | Añadir pruebas de caracterización, documentar las decisiones importantes y establecer revisiones obligatorias por otra persona. |
| R2 | Que al modificar la función `reservar` se produzcan errores debido a su complejidad (V(G) = 13). | Alta | Alto, porque podrían fallar las reservas y afectar a los pacientes. | Crear pruebas de caracterización antes de realizar la refactorización y comprobar que el comportamiento se mantiene. |
| R3 | Que se aproveche la inyección SQL encontrada y se pueda acceder a los datos de otros pacientes. | Media | Muy alto, porque podría producirse una fuga de datos personales y de salud. | Crear una prueba que reproduzca la vulnerabilidad y utilizar una regla propia de Semgrep para evitar que vuelva a aparecer. |
| R4 | Que una dependencia vulnerable, como `python-multipart` 0.0.17, provoque problemas de seguridad. | Media | Alto, porque podría comprometer la seguridad de la API y los datos de los pacientes. | Utilizar Trivy y Dependabot para detectar vulnerabilidades y actualizar las dependencias. |
| R5 | Que las pruebas den resultados diferentes por depender del reloj del sistema. | Alta | Medio, porque dificultaría comprobar correctamente el funcionamiento de la aplicación y detectar errores. | Utilizar un reloj fijo y dobles de prueba para conseguir resultados deterministas. |

## 14. Mejora continua y revisión  ·  Lab 2

- **Frecuencia de revisión:** El plan se revisará al finalizar cada laboratorio y con cada nueva versión del proyecto. También se actualizará cuando ocurra algún incidente importante o se detecte una vulnerabilidad crítica.
- **Quién aprueba los cambios:** Los cambios del plan serán aprobados por el profesor (Tech Lead), que es quien tiene la responsabilidad final. El Revisor asignado comprobará los cambios mediante la revisión del PR.
- **Dónde queda el historial:** Todos los cambios se realizarán mediante Pull Requests en GitHub. El historial quedará reflejado en la tabla de versiones del propio documento y en el historial de commits (`git log`) del repositorio.
