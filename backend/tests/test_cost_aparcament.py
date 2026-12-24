from datetime import datetime

import pytest

from app.algorismes.cost_aparcament import avaluar_aparcament
from app.models.aparcament import (
    EstatAparcament,
    Horari,
    Interval,
    Tarifa,
    ZonaAparcament,
    zona_des_de_fila,
)

DILLUNS = datetime(2026, 12, 21)
DISSABTE = datetime(2026, 12, 19)
DIUMENGE = datetime(2026, 12, 27)
NADAL = datetime(2026, 12, 25)


def fer_horari(intervals, inclou_festius=False, nomes_dins_horari=False, especial=False):
    return Horari(
        tuple(Interval(d, i, f) for d, i, f in intervals),
        inclou_festius,
        nomes_dins_horari,
        especial,
    )


def laborables(inici=480, fi=1200):
    return [(dia, inici, fi) for dia in range(1, 6)]


TARIFA_MB2 = Tarifa(2.75, 2, 5.5)
HORARI_H5 = fer_horari(laborables())
HORARI_Z3 = fer_horari(laborables() + [(6, 480, 840)])


def zona_vm(horari=HORARI_H5, tarifa=TARIFA_MB2):
    return ZonaAparcament("VM", horari, tarifa)


def zona_dum(horari=HORARI_Z3):
    return ZonaAparcament("DUM", horari, None)


def a(data, hora, minut=0):
    return data.replace(hour=hora, minute=minut)


def test_vm_dins_horari_paga_per_hora():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(2.75)


def test_vm_cost_proporcional_als_minuts():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 10), 24)
    assert r.cost_euros == pytest.approx(1.10)


def test_vm_dues_hores_cost_maxim():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 10), 120)
    assert r.cost_euros == pytest.approx(5.5)


def test_vm_fora_horari_vespre_es_gratuit():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 21), 60)
    assert r.estat == EstatAparcament.GRATUIT
    assert r.cost_euros == 0.0


def test_vm_dissabte_sense_horari_de_dissabte_es_gratuit():
    r = avaluar_aparcament(zona_vm(), a(DISSABTE, 10), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_vm_diumenge_es_gratuit():
    r = avaluar_aparcament(zona_vm(), a(DIUMENGE, 11), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_vm_festiu_sense_regulacio_es_gratuit():
    r = avaluar_aparcament(zona_vm(), a(NADAL, 10), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_vm_festiu_amb_regulacio_paga():
    horari = fer_horari(laborables() + [(6, 480, 1200), (7, 480, 1200)], inclou_festius=True)
    r = avaluar_aparcament(zona_vm(horari), a(NADAL, 10), 60)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(2.75)


def test_vm_supera_temps_maxim_es_pagament_amb_avis():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 10), 180)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(8.25)
    assert r.avis is not None


def test_vm_dins_del_temps_maxim_no_te_avis():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 10), 120)
    assert r.avis is None


def test_vm_dos_tiquets_complets_cost_doble_del_maxim():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 8), 240)
    assert r.cost_euros == pytest.approx(11.0)
    assert r.avis is not None


def test_vm_el_tope_s_aplica_a_cada_tiquet():
    tarifa = Tarifa(3.0, 2, 5.0)
    r = avaluar_aparcament(zona_vm(tarifa=tarifa), a(DILLUNS, 8), 240)
    assert r.cost_euros == pytest.approx(10.0)


def test_vm_nomes_es_cobra_la_part_dins_encara_que_superi_el_maxim():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 18), 360)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(5.5)
    assert r.avis is None


def test_vm_estada_parcialment_dins_nomes_paga_la_part_dins():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 19), 120)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(2.75)


def test_vm_estada_que_creua_mitjanit():
    r = avaluar_aparcament(zona_vm(), a(DILLUNS, 23), 600)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(2.75)


def test_vm_horari_partit_estada_a_la_pausa_es_gratuita():
    horari = fer_horari([(d, 480, 840) for d in range(1, 6)] + [(d, 960, 1200) for d in range(1, 6)])
    r = avaluar_aparcament(zona_vm(horari), a(DILLUNS, 14), 120)
    assert r.estat == EstatAparcament.GRATUIT


def test_vm_nomes_dins_horari_amb_part_fora_no_disponible():
    horari = fer_horari(laborables(), nomes_dins_horari=True)
    r = avaluar_aparcament(zona_vm(horari), a(DILLUNS, 19), 120)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def test_vm_nomes_dins_horari_totalment_dins_paga():
    horari = fer_horari(laborables(), nomes_dins_horari=True)
    r = avaluar_aparcament(zona_vm(horari), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.PAGAMENT


def test_vm_sense_tarifa_dins_horari_desconegut():
    r = avaluar_aparcament(zona_vm(tarifa=None), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.DESCONEGUT


def test_vm_sense_horari_desconegut():
    r = avaluar_aparcament(zona_vm(horari=None), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.DESCONEGUT


def test_horari_especial_desconegut():
    horari = fer_horari(laborables(), especial=True)
    r = avaluar_aparcament(zona_vm(horari), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.DESCONEGUT


def test_azl_funciona_igual_que_vm():
    zona = ZonaAparcament("AZL", HORARI_H5, Tarifa(2.25, 2, 4.5))
    r = avaluar_aparcament(zona, a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.PAGAMENT
    assert r.cost_euros == pytest.approx(2.25)


@pytest.mark.parametrize("tipus", ["BUS", "VR"])
def test_bus_i_residents_no_disponibles(tipus):
    r = avaluar_aparcament(ZonaAparcament(tipus, HORARI_H5, None), a(DILLUNS, 22), 60)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def test_tipus_desconegut():
    r = avaluar_aparcament(ZonaAparcament("XXX", HORARI_H5, None), a(DILLUNS, 10), 60)
    assert r.estat == EstatAparcament.DESCONEGUT


@pytest.mark.parametrize("durada", [0, -5])
def test_durada_no_positiva_error(durada):
    with pytest.raises(ValueError):
        avaluar_aparcament(zona_vm(), a(DILLUNS, 10), durada)


def test_dum_dins_horari_no_disponible():
    r = avaluar_aparcament(zona_dum(), a(DILLUNS, 10), 30)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def test_dum_despres_de_les_20_es_gratuit_i_cal_comprovar_senyal():
    r = avaluar_aparcament(zona_dum(), a(DILLUNS, 20, 30), 30)
    assert r.estat == EstatAparcament.GRATUIT
    assert r.comprovar_senyal is True


def test_dum_estada_que_comença_abans_de_les_20_no_disponible():
    r = avaluar_aparcament(zona_dum(), a(DILLUNS, 19, 50), 30)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def test_dum_dissabte_despres_de_les_14_gratuit():
    r = avaluar_aparcament(zona_dum(), a(DISSABTE, 15), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_dum_dissabte_al_mati_no_disponible():
    r = avaluar_aparcament(zona_dum(), a(DISSABTE, 10), 30)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def test_dum_diumenge_gratuit():
    r = avaluar_aparcament(zona_dum(), a(DIUMENGE, 11), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_dum_festiu_gratuit():
    r = avaluar_aparcament(zona_dum(), a(NADAL, 10), 60)
    assert r.estat == EstatAparcament.GRATUIT


def test_dum_nomes_dins_horari_mai_disponible_per_a_turismes():
    horari = fer_horari(laborables(), nomes_dins_horari=True)
    r = avaluar_aparcament(zona_dum(horari), a(DIUMENGE, 11), 60)
    assert r.estat == EstatAparcament.NO_DISPONIBLE


def fila_vm():
    return {
        "tipus": "VM",
        "id_horari": 13,
        "inclus_festius": 0,
        "parquing_sols_dins_horari": 0,
        "especial": False,
        "tipus_fraccio": 1,
        "temps_maxim": 2,
        "import_fraccio": 2.75,
        "import_maxim": 5.5,
        "intervals": [{"dia": 1, "inici": 480, "fi": 1200}, {"dia": 2, "inici": 480, "fi": 1200}],
    }


def test_zona_des_de_fila_vm():
    zona = zona_des_de_fila(fila_vm())
    assert zona.tipus == "VM"
    assert zona.tarifa == Tarifa(2.75, 2, 5.5)
    assert len(zona.horari.intervals) == 2
    assert zona.horari.inclou_festius is False


def test_zona_des_de_fila_sense_intervals_no_te_horari():
    fila = fila_vm()
    fila["intervals"] = []
    assert zona_des_de_fila(fila).horari is None


def test_zona_des_de_fila_tarifa_no_horaria_no_crea_tarifa():
    fila = fila_vm()
    fila["tipus"] = "DUM"
    fila["tipus_fraccio"] = 0
    assert zona_des_de_fila(fila).tarifa is None


def test_zona_des_de_fila_sense_tarifa_ni_horari():
    fila = fila_vm()
    fila.update({"id_horari": None, "intervals": [], "tipus_fraccio": None})
    zona = zona_des_de_fila(fila)
    assert zona.horari is None and zona.tarifa is None