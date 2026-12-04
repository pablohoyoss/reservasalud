"""Caracterización del horario: partición de equivalencia y valores límite (Parte E.3)."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud

FUERA = "Fuera del horario de consulta"


@pytest.mark.parametrize(
    ("hora", "minuto", "estado", "detalle"),
    [
        # Partición de equivalencia: un representante por clase
        (7, 0, 422, FUERA),  # antes de la apertura
        (12, 0, 201, None),  # dentro del horario, múltiplo de 15
        (21, 0, 422, FUERA),  # después del último inicio
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),  # minuto no múltiplo de 15
        # Valores límite de la apertura (08:00), con paso de 15 min
        (7, 45, 422, FUERA),
        (8, 0, 201, None),
        (8, 15, 201, None),
        # Valores límite del último inicio (19:30), con paso de 15 min
        (19, 15, 201, None),
        (19, 30, 201, None),
        (19, 45, 422, FUERA),
    ],
    ids=[
        "EP-07:00",
        "EP-12:00",
        "EP-21:00",
        "EP-10:10",
        "07:45",
        "08:00",
        "08:15",
        "19:15",
        "19:30",
        "19:45",
    ],
)
def test_horario_de_inicio(cliente, hora, minuto, estado, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == estado
    if detalle is not None:
        assert r.json() == {"detail": detalle}


def test_sabado_no_abre(cliente, buzon_sms):
    d = dia_laborable(dias_vista=14)
    sabado = d + timedelta(days=5 - d.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}
    assert buzon_sms.mensajes() == []


def test_cardiologia_a_las_19_30_termina_a_las_20_15(cliente):
    # Pregunta incómoda: se valida solo la hora de INICIO, así que una cita de 45 min
    # que empieza a las 19:30 se acepta y termina a las 20:15, fuera del horario.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
