"""Pruebas de la capa de dominio de reportes: RN1, RN2 y RN4 sin base de datos ni HTTP.

Las reglas están copiadas de la Tarea 2 (sección de reglas de negocio).
"""
import pytest

from reportes.domain import (
    ESTADOS_FINALES,
    ESTADOS_PUBLICOS,
    ORDEN_PRIORIDAD,
    Estado,
    Prioridad,
    calcular_prioridad,
    es_publico,
    puede_cambiar_a,
    transiciones_permitidas,
)

# RN4, tal como está en la Tarea 2.
PERMITIDAS = {
    (Estado.PENDIENTE, Estado.APROBADO),
    (Estado.PENDIENTE, Estado.RECHAZADO),
    (Estado.APROBADO, Estado.DERIVADO),
    (Estado.APROBADO, Estado.EN_PROCESO),
    (Estado.DERIVADO, Estado.EN_PROCESO),
    (Estado.EN_PROCESO, Estado.RESUELTO),
}

TODOS_LOS_PARES = [(actual, nuevo) for actual in Estado for nuevo in Estado]


class TestTransicionesRN4:
    @pytest.mark.parametrize("actual, nuevo", sorted(PERMITIDAS))
    def test_transiciones_permitidas(self, actual, nuevo):
        assert puede_cambiar_a(actual, nuevo)

    @pytest.mark.parametrize(
        "actual, nuevo", [par for par in TODOS_LOS_PARES if par not in PERMITIDAS]
    )
    def test_cualquier_otra_transicion_se_rechaza(self, actual, nuevo):
        assert not puede_cambiar_a(actual, nuevo)

    def test_aprobado_no_pasa_directo_a_resuelto(self):
        # Criterio de rechazo de HU-11.
        assert not puede_cambiar_a(Estado.APROBADO, Estado.RESUELTO)

    def test_un_estado_no_cambia_a_si_mismo(self):
        for estado in Estado:
            assert not puede_cambiar_a(estado, estado)

    @pytest.mark.parametrize("final", [Estado.RESUELTO, Estado.RECHAZADO])
    def test_estados_finales_no_tienen_salida(self, final):
        assert final in ESTADOS_FINALES
        assert transiciones_permitidas(final) == ()

    def test_transiciones_permitidas_desde_pendiente(self):
        # La pantalla del gestor muestra un botón por cada transición permitida.
        assert transiciones_permitidas(Estado.PENDIENTE) == (Estado.APROBADO, Estado.RECHAZADO)

    def test_acepta_los_valores_guardados_en_la_base(self):
        # El modelo guarda el valor como texto; el dominio debe aceptarlo igual.
        assert puede_cambiar_a("pendiente", "aprobado")
        assert transiciones_permitidas("en_proceso") == (Estado.RESUELTO,)


class TestPublicacionRN1:
    def test_estados_publicos(self):
        assert ESTADOS_PUBLICOS == frozenset(
            {Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO}
        )

    @pytest.mark.parametrize("estado", [Estado.PENDIENTE, Estado.RECHAZADO])
    def test_pendiente_y_rechazado_nunca_son_publicos(self, estado):
        assert not es_publico(estado)

    @pytest.mark.parametrize("estado", sorted(ESTADOS_PUBLICOS))
    def test_lo_aprobado_en_adelante_es_publico(self, estado):
        assert es_publico(estado)


class TestPrioridadRN2:
    @pytest.mark.parametrize(
        "apoyos, esperada",
        [
            (0, Prioridad.NORMAL),
            (4, Prioridad.NORMAL),
            (5, Prioridad.ALTA),
            (9, Prioridad.ALTA),
            (10, Prioridad.URGENTE),
            (250, Prioridad.URGENTE),
        ],
    )
    def test_umbrales_de_la_tarea_2(self, apoyos, esperada):
        assert calcular_prioridad(apoyos) == esperada

    def test_umbrales_son_parametros(self):
        # Duda D3: los umbrales se validarán en el piloto.
        assert calcular_prioridad(3, umbral_alta=3, umbral_urgente=6) == Prioridad.ALTA
        assert calcular_prioridad(6, umbral_alta=3, umbral_urgente=6) == Prioridad.URGENTE

    def test_apoyos_negativos_no_son_validos(self):
        with pytest.raises(ValueError):
            calcular_prioridad(-1)

    def test_umbrales_incoherentes_no_son_validos(self):
        with pytest.raises(ValueError):
            calcular_prioridad(5, umbral_alta=10, umbral_urgente=5)

    def test_orden_de_la_bandeja(self):
        # HU-09: Urgente primero, luego Alta, luego Normal.
        ordenadas = sorted(Prioridad, key=ORDEN_PRIORIDAD.__getitem__)
        assert ordenadas == [Prioridad.URGENTE, Prioridad.ALTA, Prioridad.NORMAL]
