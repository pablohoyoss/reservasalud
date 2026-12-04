"""La capa api traduce los errores de dominio a HTTP. Se monta con dobles: sin Docker."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

SOLICITUD = {
    "paciente": "Paciente Uno",
    "telefono": "600111222",
    "especialidad": "dermatologia",
    "inicio": "2026-11-30T10:00:00",
}


@pytest.fixture
def cliente():
    deps = Dependencias(
        RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(datetime(2026, 11, 23, 9, 0))
    )
    return TestClient(crear_app(deps))


def test_reserva_valida_devuelve_201(cliente):
    r = cliente.post("/citas", json=SOLICITUD)

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_datos_no_validos_se_traducen_a_422(cliente):
    r = cliente.post("/citas", json={**SOLICITUD, "especialidad": "traumatologia"})

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_cita_no_encontrada_se_traduce_a_404(cliente):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_sin_disponibilidad_se_traduce_a_409(cliente):
    cliente.post("/citas", json=SOLICITUD)
    cliente.post("/citas", json=SOLICITUD)

    r = cliente.post("/citas", json=SOLICITUD)

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}
