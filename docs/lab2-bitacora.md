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

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)