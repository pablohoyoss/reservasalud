# Índice de evidencias · Lab 2 · E035

| ID | Qué demuestra | Archivo | Commit | Enlace (PR, ejecución del pipeline o Release) |
|---|---|---|---|---|
| E1 | Versiones del equipo | [E1_20261201T174040Z.txt](E1_20261201T174040Z.txt) | `fa102fd` | [PR #6](https://github.com/pablohoyoss/reservasalud/pull/6) |
| E2 | Push directo a main rechazado por el ruleset | [E2_20261201T174055Z.txt](E2_20261201T174055Z.txt) | `188f5cb` | [PR #6](https://github.com/pablohoyoss/reservasalud/pull/6) |
| E2b | Ruleset activo en el repositorio | [E2b_20261201T174105Z.txt](E2b_20261201T174105Z.txt) | `fa102fd` | [PR #6](https://github.com/pablohoyoss/reservasalud/pull/6) |
| E3 | Reserva creada, historial y SMS en Mailpit | [E3_20261201T193102Z.txt](E3_20261201T193102Z.txt) | `a80046e` | [PR #7](https://github.com/pablohoyoss/reservasalud/pull/7) |
| E4 | Línea base de SonarQube Cloud en main | [E4_20261202T191109Z.txt](E4_20261202T191109Z.txt) | `9b6f629` | [PR #8](https://github.com/pablohoyoss/reservasalud/pull/8) |
| E5 | Hotspots y bus factor del historial; V(G) con Ruff | [E5_20261202T191851Z.txt](E5_20261202T191851Z.txt) | `9b6f629` | [PR #8](https://github.com/pablohoyoss/reservasalud/pull/8) |
| E7a | Prueba de inyección SQL en rojo antes de corregir | [E7a_20261204T103603Z.txt](E7a_20261204T103603Z.txt) | `844347e` | [PR #14](https://github.com/pablohoyoss/reservasalud/pull/14) |
| E7b | Prueba de inyección SQL en verde tras la consulta parametrizada | [E7b_20261204T103752Z.txt](E7b_20261204T103752Z.txt) | `ef03138` | [PR #14](https://github.com/pablohoyoss/reservasalud/pull/14) |
| E6 | Suite de caracterización completa en verde | [E6_20261204T103807Z.txt](E6_20261204T103807Z.txt) | `ef03138` | [PR #14](https://github.com/pablohoyoss/reservasalud/pull/14) |
| E8 | Revisión de Gemini (respuesta íntegra) y su auditoría en revision-estructural.md | [E8_revision-ia.md](E8_revision-ia.md) | `d4c8ce0` | Chat de Gemini, sin PR |
| E9 | Refactorización por pasos y caracterización en verde sin el servicio heredado | [E9_20261204T142842Z.txt](E9_20261204T142842Z.txt) | `e81b5a7` | [PR #18](https://github.com/pablohoyoss/reservasalud/pull/18) |
| E10a | Medición: cinco ejecuciones de cada suite | [E10a_20261204T143050Z.txt](E10a_20261204T143050Z.txt) | `0af51d2` | [PR #20](https://github.com/pablohoyoss/reservasalud/pull/20) |
| E10b | Pruebas unitarias en verde con Docker parado | [E10b_20261204T143155Z.txt](E10b_20261204T143155Z.txt) | `0af51d2` | [PR #20](https://github.com/pablohoyoss/reservasalud/pull/20) |
| E11a | Prueba de fuego: dos contratos rotos | [E11a_20261204T143521Z.txt](E11a_20261204T143521Z.txt) | `32c3e45` | [PR #22](https://github.com/pablohoyoss/reservasalud/pull/22) |
| E11b | Tres contratos de arquitectura cumplidos | [E11b_20261204T143620Z.txt](E11b_20261204T143620Z.txt) | `32c3e45` | [PR #22](https://github.com/pablohoyoss/reservasalud/pull/22) |
| E13a | G1 en rojo: Trivy bloquea la CVE de python-multipart | [E13a_20261204T181247Z.txt](E13a_20261204T181247Z.txt) | `ab57856` | [ejecución](https://github.com/pablohoyoss/reservasalud/actions/runs/47394832367) · [PR #24](https://github.com/pablohoyoss/reservasalud/pull/24) |
| E13b | G1 y G2 en verde: cuatro checks superados | [E13b_20261204T181833Z.txt](E13b_20261204T181833Z.txt) | `869cbd4` | [ejecución](https://github.com/pablohoyoss/reservasalud/actions/runs/47395953061) · [PR #24](https://github.com/pablohoyoss/reservasalud/pull/24) |
| E12a | G0: Gitleaks bloquea un secreto | [E12a_20261204T182259Z.txt](E12a_20261204T182259Z.txt) | `b0c63a7` | [PR #24](https://github.com/pablohoyoss/reservasalud/pull/24) |
| E12b | G0: import-linter bloquea un import prohibido | [E12b_20261204T182315Z.txt](E12b_20261204T182315Z.txt) | `b0c63a7` | [PR #24](https://github.com/pablohoyoss/reservasalud/pull/24) |
| E14a | G1: Semgrep bloquea SQL construido con cadenas | [E14a_20261204T182610Z.txt](E14a_20261204T182610Z.txt) | `ba1b4d7` | [ejecución](https://github.com/pablohoyoss/reservasalud/actions/runs/47397455632) · [PR #25](https://github.com/pablohoyoss/reservasalud/pull/25) (cerrado sin fusionar) |
| E14b | G3: la fusión sin aprobación se rechaza | [E14b_20261205T100001Z.txt](E14b_20261205T100001Z.txt) | `d5dc861` | [PR #27](https://github.com/pablohoyoss/reservasalud/pull/27) (cerrado sin fusionar) |
| E14c | G3: estado del PR sin aprobación | [E14c_20261205T100010Z.txt](E14c_20261205T100010Z.txt) | `d5dc861` | [PR #27](https://github.com/pablohoyoss/reservasalud/pull/27) (cerrado sin fusionar) |
| E15 | Release v1.0.0 con notas y paquete de evidencias | [E15_20261205T113717Z.txt](E15_20261205T113717Z.txt) | `aa5eb89` | [Release v1.0.0](https://github.com/pablohoyoss/reservasalud/releases/tag/v1.0.0) |
