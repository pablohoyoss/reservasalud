"""Caracterización de POST /citas: fija lo que la reserva HACE hoy (Parte E.2)."""

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=10).isoformat()

    r1 = cliente.post("/citas", json=solicitud(paciente="Paciente A", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(paciente="Paciente B", inicio=inicio))

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert [r1.json()["profesional"], r2.json()["profesional"]] == [
        "Dr. Pablo Santos",
        "Dra. Elena Vidal",
    ]


def test_todos_ocupados_devuelve_409(cliente, buzon_sms):
    inicio = dia_laborable(hora=10).isoformat()
    cliente.post("/citas", json=solicitud(paciente="Paciente A", inicio=inicio))
    cliente.post("/citas", json=solicitud(paciente="Paciente B", inicio=inicio))

    r = cliente.post("/citas", json=solicitud(paciente="Paciente C", inicio=inicio))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}
    assert len(buzon_sms.mensajes()) == 2  # solo las dos reservas que entraron


def test_telefono_con_espacios_se_normaliza(cliente, buzon_sms):
    r = cliente.post("/citas", json=solicitud(telefono="600 111 333"))

    assert r.status_code == 201
    # Comportamiento actual: quita los espacios, pero NO añade el prefijo +34
    assert buzon_sms.mensajes()[0]["para"] == "600111333@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=11, minuto=30)

    cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()))

    assert buzon_sms.mensajes() == [
        {
            "para": "34600111222@sms.reservasalud.test",
            "asunto": "Cita confirmada",
            "texto": f"ReservaSalud: cita de cardiologia el {inicio:%d/%m/%Y} a las 11:30"
            " con Dra. Lucía Ferrer. Ref. 1",
        }
    ]


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "60011122"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "mañana a las diez"}, "Fecha no válida"),
        ({"inicio": "2025-01-07T10:00:00"}, "No se puede reservar en el pasado"),
    ],
    ids=[
        "especialidad",
        "paciente-vacio",
        "telefono-corto",
        "telefono-guiones",
        "fecha-ilegible",
        "fecha-pasada",
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_cardiologia_10_00_y_10_15_van_a_la_misma_profesional(cliente):
    # COMPORTAMIENTO SOSPECHOSO, fijado a propósito (Issue #12).
    # El heredado solo considera ocupado a un profesional si ya tiene una cita que
    # empieza EXACTAMENTE a la misma hora (inicio = :i); no comprueba solapes.
    # La cita de las 10:00 dura hasta las 10:45, así que la de las 10:15 se solapa
    # con ella, pero se asigna a la misma profesional.
    r1 = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=dia_laborable(hora=10).isoformat()),
    )
    r2 = cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Prueba Dos",
            especialidad="cardiologia",
            inicio=dia_laborable(hora=10, minuto=15).isoformat(),
        ),
    )

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
