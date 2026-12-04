"""Caracterización de la cancelación, el historial y las especialidades (Parte E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def _reservar(cliente, **cambios) -> dict:
    r = cliente.post("/citas", json=solicitud(**cambios))
    assert r.status_code == 201
    return r.json()


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)
    cita = _reservar(cliente, inicio=inicio.isoformat())

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 204
    assert buzon_sms.mensajes()[-1] == {
        "para": "34600111222@sms.reservasalud.test",
        "asunto": "Cita cancelada",
        "texto": "ReservaSalud: se ha cancelado su cita de dermatologia"
        f" del {inicio:%d/%m/%Y} a las 10:00. Ref. 1",
    }


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita = _reservar(cliente)
    cliente.delete(f"/citas/{cita['id']}")

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=10).isoformat()
    primera = _reservar(cliente, inicio=inicio)
    cliente.delete(f"/citas/{primera['id']}")

    segunda = _reservar(cliente, paciente="Paciente Prueba Dos", inicio=inicio)

    assert segunda["profesional"] == primera["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    tarde = dia_laborable(hora=12)
    pronto = dia_laborable(hora=9)
    a = _reservar(cliente, telefono="600 111 444", inicio=tarde.isoformat())
    b = _reservar(cliente, telefono="600 111 444", inicio=pronto.isoformat())
    cliente.delete(f"/citas/{a['id']}")

    r = cliente.get("/pacientes/600111444/citas")

    assert r.status_code == 200
    assert r.json() == [
        {**b, "estado": "activa"},
        {**a, "estado": "cancelada"},
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
