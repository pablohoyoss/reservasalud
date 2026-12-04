# ADR-0002: Convertir la arquitectura en una prueba con import-linter

- **Estado:** aceptada
- **Fecha:** 2026-12-04
- **Decisores:** responsable de calidad de citas-api (autor), revisor asignado (code owner)

## Contexto
La ADR-0001 decide que el dominio no depende de la tecnología. Tras la Parte G, `src/citas_api` tiene cuatro capas (dominio, aplicacion, adaptadores, api) y la regla solo se cumple porque nadie la ha roto todavía. Un solo `import sqlalchemy` en `dominio/` la desharía sin que ninguna prueba fallara: las 33 de caracterización y las 16 unitarias seguirían en verde. La prueba de fuego (E11a) muestra además que la rotura se propaga: un import prohibido en `dominio/modelos.py` rompe también el contrato de `aplicacion`, que no se ha tocado, por la cadena `aplicacion.citas → dominio.modelos → smtplib`. Eso no se ve leyendo el diff de un PR.

## Opciones consideradas
1. **Contratos de import-linter** en `pyproject.toml`: uno de capas (`api > adaptadores > aplicacion > dominio`) y dos `forbidden` (el dominio y los casos de uso no importan frameworks ni infraestructura), ejecutados en G0 y G1.
2. **Revisión manual** en cada PR, con una casilla en la plantilla.
3. **Una prueba propia con el módulo `ast`** que recorra los imports de cada archivo.
4. **No hacer nada** y confiar en la ADR-0001.

## Decisión
Elegimos la opción 1.
- La **opción 2** depende de que el revisor se fije, y no ve las dependencias transitivas: en E11a el archivo roto era `modelos.py`, pero el contrato que también se rompió es el de `aplicacion`.
- La **opción 3** habría que escribirla y mantenerla nosotros; import-linter ya construye el grafo completo, incluidos los paquetes externos (`include_external_packages = true`), y muestra la cadena de imports que lleva al módulo prohibido.
- La **opción 4** es justo lo que la Parte H quiere evitar: una arquitectura que solo existe en un documento.

## Consecuencias
- Positivas: una dependencia prohibida falla en segundos en la máquina del autor (G0) y en el PR (G1), antes de la revisión; el RC-2 del plan («0 contratos rotos en main») pasa a medirse solo.
- Negativas (lo que aceptamos pagar): una dependencia más de desarrollo y unos segundos más en G0. El riesgo principal es que alguien añada `ignore_imports` o relaje un contrato para que el PR pase.
- Cómo sabremos si nos equivocamos (indicador y umbral): toda excepción (`ignore_imports` o un contrato cambiado) tiene que llegar con su propia ADR. Umbral: 0 excepciones sin ADR. Si en los Labs 3 a 5 aparece más de una excepción por laboratorio, las fronteras de la ADR-0001 están mal trazadas y hay que revisarlas.
