# ADR-0001: Refactorizar citas-api a puertos y adaptadores

- **Estado:** aceptada
- **Fecha:** 2026-12-03
- **Decisores:** responsable de calidad de citas-api (E035), revisor asignado

## Contexto
En el diagnóstico vimos que la función `reservar` tiene una complejidad ciclomática (V(G)) de 13 y que `servicio_citas.py` es el principal hotspot, con un valor de 240. Además, el bus factor es 1, ya que una sola persona realizó el 80 % de los cambios. También vimos que `ServicioCitas` crea directamente sus tres dependencias (PostgreSQL, SMTP y reloj), por lo que actualmente solo hay una prueba y no podemos probar `reservar` sin utilizar Docker.

## Opciones consideradas
1. **Puertos y adaptadores (arquitectura hexagonal):** permite separar la lógica del negocio de las dependencias externas y probarla con dobles. Como inconveniente, requiere reorganizar el código y crear más clases e interfaces.
2. **Capas clásicas sin inversión de dependencias:** permite organizar mejor el código y separar sus responsabilidades, pero el servicio seguiría dependiendo directamente de PostgreSQL y SMTP, por lo que seguiría siendo difícil probarlo sin Docker.
3. **No refactorizar y probar solo de extremo a extremo:** evita tener que modificar la arquitectura actual, pero las pruebas serían más lentas, necesitarían Docker y no solucionarían los problemas del reloj ni del bus factor.
4. **Reescribir desde cero:** permitiría empezar con una estructura nueva, pero existe el riesgo de perder reglas de negocio importantes y comportamientos que ya tiene la aplicación. Además, sería necesario volver a implementar y comprobar las 13 reglas identificadas.

## Decisión
Elegimos la opción 1 porque permite separar la lógica de negocio de las dependencias externas. El dominio tendrá sus propias interfaces (puertos) y recibirá las implementaciones necesarias desde fuera. Así podremos utilizar dobles de prueba para PostgreSQL, SMTP y el reloj, sin necesitar los servicios reales para ejecutar las pruebas unitarias.

## Consecuencias
- **Positivas:** el código será más fácil de probar y mantener, las dependencias estarán mejor separadas y será más sencillo modificar partes del sistema sin afectar al resto.
- **Negativas (lo que aceptamos pagar):** habrá que crear más archivos, clases e interfaces, dedicar tiempo a la refactorización y acostumbrarse a trabajar con una arquitectura nueva.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si las pruebas unitarias necesitan Docker para ejecutarse, consideraremos que la separación de dependencias no se ha conseguido correctamente. El objetivo es que el 100 % de las pruebas unitarias se ejecuten sin Docker.
