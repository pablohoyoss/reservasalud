"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
INICIO_LUNES_10 = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reloj():
    return RelojFijo(AHORA)


@pytest.fixture
def reservar(repo, espia, reloj):
    return ReservarCita(repo, espia, reloj)


@pytest.fixture
def cancelar(repo, espia, reloj):
    return CancelarCita(repo, espia, reloj)


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)

    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_notifica(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    enviados_antes = list(espia.enviados)

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == enviados_antes


def test_reservar_en_el_pasado_segun_el_reloj(reservar, espia):
    with pytest.raises(DatosNoValidos, match="No se puede reservar en el pasado"):
        reservar("A", "600111222", "dermatologia", "2026-11-20T10:00:00")

    assert espia.enviados == []


def test_cancelar_cita_inexistente(cancelar, espia):
    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada(reservar, cancelar, reloj):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    reloj.momento = INICIO_LUNES_10 + timedelta(hours=1)

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)


def test_cancelar_dos_veces(reservar, cancelar):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    cancelar(cita.id)

    with pytest.raises(OperacionNoPermitida, match="La cita ya estaba cancelada"):
        cancelar(cita.id)


def test_cancelar_marca_cancelada_y_notifica(reservar, cancelar, repo, espia):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)

    cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert espia.enviados[-1] == (
        "600111222",
        "Cita cancelada",
        "ReservaSalud: se ha cancelado su cita de dermatologia del 30/11/2026 a las 10:00. Ref. 1",
    )


# Regla de las 24 h con valores límite. La regla usa «<»: con 24 h exactas SÍ se permite.
@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h01", "24h00-limite", "23h59"],
)
def test_regla_de_las_24_horas(reservar, cancelar, reloj, antelacion, permitida):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    reloj.momento = INICIO_LUNES_10 - antelacion

    if permitida:
        cancelar(cita.id)
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas de antelación"):
            cancelar(cita.id)


def test_historial_quita_espacios_del_telefono(reservar, repo):
    reservar("A", "600111222", "dermatologia", LUNES_10)

    citas = ConsultarHistorial(repo)("600 111 222")

    assert [c.id for c in citas] == [1]
