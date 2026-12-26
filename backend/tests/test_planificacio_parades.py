from datetime import datetime, timedelta

import pytest

from app.algorismes.distancia_temps import temps_minuts
from app.algorismes.planificacio_parades import (
    MAX_CANDIDATS,
    MAX_COMBINACIONS_EXACTES,
    PENALITZACIO_MAXIMA_APROXIMAT_MIN,
    PENALITZACIO_MINIMA_APROXIMAT_MIN,
    PENALITZACIO_SENSE_HORARI_MIN,
    PENALITZACIO_TANCAT_APROXIMAT_MIN,
    _penalitzacio,
    Punt,
    planificar_nucli,
    preparar_candidats,
)
from app.models.aparcament import Interval
from app.models.parada import Establiment, FontHorari, Gasolinera, HorariEstabliment

ORIGEN = Punt(41.3870, 2.1700)
DESTI = Punt(41.4036, 2.1744)
SORTIDA = datetime(2026, 12, 22, 10, 0)

TOT_EL_DIA = tuple(Interval(dia, 0, 1440) for dia in range(1, 8))
OBERT = HorariEstabliment(TOT_EL_DIA, FontHorari.REAL)
TANCAT = HorariEstabliment((), FontHorari.REAL)
OBERT_APROXIMAT = HorariEstabliment(TOT_EL_DIA, FontHorari.APROXIMAT)
TANCAT_APROXIMAT = HorariEstabliment((), FontHorari.APROXIMAT)


def _punt_entre(fraccio, lateral=0.0):
    latitud = ORIGEN[0] + (DESTI[0] - ORIGEN[0]) * fraccio + lateral
    longitud = ORIGEN[1] + (DESTI[1] - ORIGEN[1]) * fraccio
    return Punt(latitud, longitud)


def _establiment(identificador, categoria, fraccio, lateral=0.0, horari=OBERT):
    latitud, longitud = _punt_entre(fraccio, lateral)
    return Establiment(identificador, identificador, categoria, latitud, longitud, horari)


def _gasolinera(identificador, fraccio, lateral=0.0, preu_95=1.5, preu_98=None, horari=OBERT):
    latitud, longitud = _punt_entre(fraccio, lateral)
    return Gasolinera(identificador, identificador, latitud, longitud, horari, preu_95, preu_98, None)


def _planificar(categories, candidats, **opcions):
    return planificar_nucli(ORIGEN, DESTI, SORTIDA, categories, candidats, **opcions)


def test_una_parada_tria_el_candidat_amb_menys_desviacio():
    proper = _establiment("proper", "farmacia", 0.5, 0.0005)
    llunya = _establiment("llunya", "farmacia", 0.5, 0.02)
    pla = _planificar(["farmacia"], [[llunya, proper]])
    assert pla.parades[0].establiment.identificador == "proper"


def test_ordre_exhaustiu_visita_primer_la_parada_mes_propera_a_l_origen():
    farmacia_prop_del_desti = _establiment("f", "farmacia", 0.9)
    super_prop_de_l_origen = _establiment("s", "supermercat", 0.1)
    pla = _planificar(["farmacia", "supermercat"], [[farmacia_prop_del_desti], [super_prop_de_l_origen]])
    assert [p.categoria for p in pla.parades] == ["supermercat", "farmacia"]


def test_restriccio_d_ordre_obliga_a_respectar_l_ordre():
    farmacia_prop_del_desti = _establiment("f", "farmacia", 0.9)
    super_prop_de_l_origen = _establiment("s", "supermercat", 0.1)
    pla = _planificar(
        ["farmacia", "supermercat"],
        [[farmacia_prop_del_desti], [super_prop_de_l_origen]],
        restriccions_ordre=[(0, 1)],
    )
    assert [p.categoria for p in pla.parades] == ["farmacia", "supermercat"]


def test_candidat_tancat_amb_horari_real_es_descarta():
    tancat = _establiment("tancat", "farmacia", 0.5, 0.0, TANCAT)
    obert_mes_lluny = _establiment("obert", "farmacia", 0.5, 0.01)
    pla = _planificar(["farmacia"], [[tancat, obert_mes_lluny]])
    assert pla.parades[0].establiment.identificador == "obert"
    assert pla.parades[0].avisos == ()


def test_si_tots_els_candidats_reals_son_tancats_no_hi_ha_pla():
    assert _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5, 0.0, TANCAT)]]) is None


def test_candidat_obert_a_l_hora_d_arribar_i_no_a_la_de_sortida():
    obre_a_les_11 = HorariEstabliment((Interval(2, 660, 1440),), FontHorari.REAL)
    tard = _establiment("tard", "farmacia", 0.1, 0.0, obre_a_les_11)
    altre = _establiment("altre", "farmacia", 0.5, 0.01)
    pla = _planificar(["farmacia"], [[tard, altre]])
    assert pla.parades[0].establiment.identificador == "altre"


def test_horari_aproximat_obert_s_utilitza_amb_avis():
    pla = _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5, 0.0, OBERT_APROXIMAT)]])
    assert [a.codi for a in pla.parades[0].avisos] == ["horari_aproximat"]


def test_horari_aproximat_tancat_nomes_si_no_hi_ha_cap_altre_opcio():
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.0, TANCAT_APROXIMAT)
    pla = _planificar(["farmacia"], [[dubtos]])
    assert pla.parades[0].establiment.identificador == "dubtos"
    assert [a.codi for a in pla.parades[0].avisos] == ["horari_aproximat_tancat"]


def test_horari_aproximat_tancat_perd_davant_d_un_obert_mes_lluny():
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.0, TANCAT_APROXIMAT)
    segur = _establiment("segur", "farmacia", 0.5, 0.01, OBERT)
    pla = _planificar(["farmacia"], [[dubtos, segur]])
    assert pla.parades[0].establiment.identificador == "segur"


def test_establiment_sense_horari_s_utilitza_amb_avis_de_no_confirmat():
    pla = _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5, 0.0, None)]])
    assert [a.codi for a in pla.parades[0].avisos] == ["horari_no_confirmat"]


def test_gasolinera_mes_barata_dins_del_marge_de_desviament():
    cara_i_propera = _gasolinera("cara", 0.5, 0.0005, preu_95=1.70)
    barata_i_propera = _gasolinera("barata", 0.5, 0.001, preu_95=1.50)
    pla = _planificar(["gasolinera"], [[cara_i_propera, barata_i_propera]])
    assert pla.parades[0].establiment.identificador == "barata"


def test_gasolinera_molt_barata_pero_fora_del_marge_no_es_tria():
    propera = _gasolinera("propera", 0.5, 0.0005, preu_95=1.70)
    molt_llunya = _gasolinera("llunya", 0.5, 0.04, preu_95=1.20)
    pla = _planificar(["gasolinera"], [[propera, molt_llunya]])
    assert pla.parades[0].establiment.identificador == "propera"


def test_gasolinera_sense_preu_passa_despres_de_les_que_en_tenen():
    sense_preu_98 = _gasolinera("sense", 0.5, 0.0005, preu_98=None)
    amb_preu_98 = _gasolinera("amb", 0.5, 0.001, preu_98=1.80)
    pla = _planificar(["gasolinera"], [[sense_preu_98, amb_preu_98]], combustible="98")
    assert pla.parades[0].establiment.identificador == "amb"
    assert pla.parades[0].avisos == ()


def test_gasolinera_sense_preu_s_utilitza_si_es_l_unica_opcio_i_s_avisa():
    pla = _planificar(["gasolinera"], [[_gasolinera("a", 0.5, preu_98=None)]], combustible="98")
    assert pla.parades[0].establiment.identificador == "a"
    assert [a.codi for a in pla.parades[0].avisos] == ["preu_desconegut"]


def test_gasolinera_sense_preu_i_tancada_amb_horari_real_es_descarta():
    tancada = _gasolinera("a", 0.5, preu_98=None, horari=TANCAT)
    assert _planificar(["gasolinera"], [[tancada]], combustible="98") is None


def test_gasolinera_mes_barata_tancada_es_tria_la_seguent():
    barata_tancada = _gasolinera("barata", 0.5, 0.0005, preu_95=1.40, horari=TANCAT)
    cara_oberta = _gasolinera("cara", 0.5, 0.001, preu_95=1.70)
    pla = _planificar(["gasolinera"], [[barata_tancada, cara_oberta]])
    assert pla.parades[0].establiment.identificador == "cara"


def test_sense_parades_la_ruta_es_directa():
    pla = _planificar([], [])
    assert pla.parades == ()
    assert pla.temps_total_min == pytest.approx(temps_minuts(ORIGEN, DESTI))


def test_una_categoria_sense_candidats_no_te_pla():
    assert _planificar(["farmacia"], [[]]) is None


def test_temps_total_es_la_diferencia_entre_arribada_i_sortida():
    pla = _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5)]])
    assert (pla.arribada_desti - SORTIDA).total_seconds() / 60 == pytest.approx(pla.temps_total_min)


def test_la_durada_de_la_parada_s_afegeix_al_temps_total():
    punt = _punt_entre(0.5)
    directe = temps_minuts(ORIGEN, DESTI)
    pla = _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5)]])
    esperat = temps_minuts(ORIGEN, punt) + 10 + temps_minuts(punt, DESTI)
    assert pla.temps_total_min == pytest.approx(esperat)
    assert pla.temps_total_min > directe


def test_la_segona_parada_s_arriba_despres_de_la_durada_de_la_primera():
    primera = _establiment("s", "supermercat", 0.3)
    segona = _establiment("f", "farmacia", 0.7)
    pla = _planificar(["supermercat", "farmacia"], [[primera], [segona]], restriccions_ordre=[(0, 1)])
    minim = pla.parades[0].arribada + timedelta(minutes=pla.parades[0].durada_min)
    assert pla.parades[1].arribada > minim


def test_candidats_es_limiten_als_de_menys_desviacio():
    candidats = [_establiment(f"c{i}", "farmacia", 0.5, 0.001 * (i + 1)) for i in range(MAX_CANDIDATS + 3)]
    triats = preparar_candidats("farmacia", candidats, ORIGEN, DESTI)
    assert len(triats) == MAX_CANDIDATS
    assert [c.identificador for c in triats] == [f"c{i}" for i in range(MAX_CANDIDATS)]


def test_mes_de_set_parades_es_error():
    categories = ["farmacia"] * 8
    candidats = [[_establiment("a", "farmacia", 0.5)]] * 8
    with pytest.raises(ValueError):
        _planificar(categories, candidats)


def test_combustible_desconegut_es_error():
    with pytest.raises(ValueError):
        _planificar(["gasolinera"], [[_gasolinera("a", 0.5)]], combustible="hidrogen")


def test_restriccio_d_ordre_invalida_es_error():
    with pytest.raises(ValueError):
        _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5)]], restriccions_ordre=[(0, 5)])


def test_nombre_de_llistes_de_candidats_incorrecte_es_error():
    with pytest.raises(ValueError):
        _planificar(["farmacia", "cafe"], [[_establiment("a", "farmacia", 0.5)]])


def test_restriccions_contradictories_no_donen_pla():
    pla = _planificar(
        ["farmacia", "supermercat"],
        [[_establiment("f", "farmacia", 0.4)], [_establiment("s", "supermercat", 0.6)]],
        restriccions_ordre=[(0, 1), (1, 0)],
    )
    assert pla is None


def _escenari_de_tres_parades():
    categories = ["farmacia", "supermercat", "cafe"]
    candidats = [
        [_establiment("f1", "farmacia", 0.2, 0.004), _establiment("f2", "farmacia", 0.8, 0.001)],
        [_establiment("s1", "supermercat", 0.5, 0.006), _establiment("s2", "supermercat", 0.3, 0.002)],
        [_establiment("c1", "cafe", 0.9, 0.003), _establiment("c2", "cafe", 0.1, 0.005)],
    ]
    return categories, candidats


def test_la_versio_exacta_mai_es_pitjor_que_la_voraç():
    categories, candidats = _escenari_de_tres_parades()
    voraç = _planificar(categories, candidats, seleccio="voraç")
    exacta = _planificar(categories, candidats, seleccio="exhaustiva")
    assert exacta.temps_total_min <= voraç.temps_total_min + 1e-9


def test_ordre_voraç_dona_un_pla_valid_que_no_millora_l_exhaustiu():
    categories, candidats = _escenari_de_tres_parades()
    exhaustiu = _planificar(categories, candidats, ordres="exhaustiu")
    voraç = _planificar(categories, candidats, ordres="voraç")
    assert len(voraç.parades) == 3
    assert exhaustiu.temps_total_min <= voraç.temps_total_min + 1e-9


def test_ordre_voraç_respecta_les_restriccions():
    categories, candidats = _escenari_de_tres_parades()
    pla = _planificar(categories, candidats, ordres="voraç", restriccions_ordre=[(2, 0)])
    ordre = [p.categoria for p in pla.parades]
    assert ordre.index("cafe") < ordre.index("farmacia")


def test_versio_exacta_amb_massa_combinacions_es_error():
    categories = ["farmacia"] * 7
    candidats = [[_establiment(f"c{i}", "farmacia", 0.5, 0.001 * (i + 1)) for i in range(MAX_CANDIDATS)]] * 7
    with pytest.raises(ValueError):
        _planificar(categories, candidats, seleccio="exhaustiva")
    assert MAX_CANDIDATS**7 * 5040 > MAX_COMBINACIONS_EXACTES


def test_la_traca_te_candidats_ordres_i_ordre_final():
    categories, candidats = _escenari_de_tres_parades()
    pla = _planificar(categories, candidats)
    assert [pas.pas for pas in pla.traca] == ["candidats", "variant", "ordres", "ordre_final"]
    assert pla.traca[2].dades["provats"] == 6
    assert len(pla.traca[3].dades["parades"]) == 3
    primer_candidat = pla.traca[0].dades["parades"][0]["candidats"][0]
    assert {"identificador", "latitud", "longitud", "desviacio_min"} <= set(primer_candidat)


def test_es_prova_cada_ordre_possible_amb_set_parades():
    categories = ["farmacia", "supermercat", "cafe", "banc", "forn", "bar", "correus"]
    candidats = [[_establiment(f"{c}", c, 0.1 * (i + 1))] for i, c in enumerate(categories)]
    pla = _planificar(categories, candidats)
    assert pla.traca[2].dades["provats"] == 5040
    assert len(pla.parades) == 7


def test_amb_distancia_a_la_ruta_la_preseleccio_deixa_fora_els_que_queden_lluny_de_la_ruta():
    propers = [
        Establiment(f"p{i}", f"p{i}", "farmacia", 41.39, 2.17, None, distancia_ruta_m=50.0 + i)
        for i in range(MAX_CANDIDATS)
    ]
    lluny = Establiment("lluny", "lluny", "farmacia", 41.395, 2.172, None, distancia_ruta_m=900.0)
    resultat = preparar_candidats("farmacia", [lluny, *propers], ORIGEN, DESTI)
    assert lluny not in resultat
    assert len(resultat) == MAX_CANDIDATS


def test_el_desviament_per_distancia_a_la_ruta_es_ida_i_volta_amb_les_constants_d_a0():
    km = 0.5
    establiment = Establiment("a", "a", "farmacia", 41.39, 2.17, None, distancia_ruta_m=km * 1000)
    resultat = preparar_candidats("farmacia", [establiment], ORIGEN, DESTI)
    assert resultat == (establiment,)


def test_sense_distancia_a_la_ruta_es_continua_usant_el_desviament_d_a0():
    proper = _establiment("proper", "farmacia", 0.5, 0.0005)
    llunya = _establiment("llunya", "farmacia", 0.5, 0.02)
    assert preparar_candidats("farmacia", [llunya, proper], ORIGEN, DESTI)[0] is proper


def test_el_mateix_establiment_no_es_tria_dues_vegades_per_a_dues_parades_de_la_mateixa_categoria():
    a = _establiment("a", "farmacia", 0.5)
    b = _establiment("b", "farmacia", 0.6)
    for seleccio in ("voraç", "exhaustiva"):
        pla = _planificar(["farmacia", "farmacia"], [[a, b], [a, b]], seleccio=seleccio)
        assert {p.establiment.identificador for p in pla.parades} == {"a", "b"}


def test_si_nomes_hi_ha_un_establiment_per_a_dues_parades_iguals_no_hi_ha_pla():
    a = _establiment("a", "farmacia", 0.5)
    assert _planificar(["farmacia", "farmacia"], [[a], [a]]) is None


def test_mode_auto_utilitza_l_exacte_amb_poques_combinacions():
    categories, candidats = _escenari_de_tres_parades()
    pla = _planificar(categories, candidats, seleccio="auto")
    assert pla.seleccio_usada == "exhaustiva"
    assert pla.traca[1].dades["seleccio_usada"] == "exhaustiva"


def test_mode_auto_passa_al_voraç_amb_moltes_combinacions():
    categories = ["farmacia", "supermercat", "cafe", "banc", "forn", "bar", "correus"]
    candidats = [[_establiment(f"{c}{k}", c, 0.1 * (i + 1) + 0.01 * k) for k in range(3)] for i, c in enumerate(categories)]
    pla = _planificar(categories, candidats, seleccio="auto")
    assert pla.seleccio_usada == "voraç"


def test_mode_auto_respecta_el_limit_indicat():
    categories, candidats = _escenari_de_tres_parades()
    pla = _planificar(categories, candidats, seleccio="auto", limit_auto=1)
    assert pla.seleccio_usada == "voraç"


def test_mode_auto_mai_es_pitjor_que_el_voraç():
    categories, candidats = _escenari_de_tres_parades()
    auto = _planificar(categories, candidats, seleccio="auto")
    voraç = _planificar(categories, candidats, seleccio="voraç")
    assert auto.temps_total_min <= voraç.temps_total_min + 1e-9


def test_durades_amb_longitud_incorrecta_son_error():
    with pytest.raises(ValueError):
        _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5)]], durades=[10, 20])


def test_durada_negativa_es_error():
    with pytest.raises(ValueError):
        _planificar(["farmacia"], [[_establiment("a", "farmacia", 0.5)]], durades=[-5])


HORARI_MATI = HorariEstabliment((Interval(1, 540, 840),), FontHorari.APROXIMAT)
DILLUNS = datetime(2026, 12, 14)


def _aproximat(identificador="a"):
    return Establiment(identificador, identificador, "farmacia", 41.39, 2.17, HORARI_MATI)


def test_penalitzacio_horari_real_obert_es_zero():
    lloc = Establiment("a", "a", "farmacia", 41.39, 2.17, OBERT)
    assert _penalitzacio(lloc, SORTIDA) == (0.0, None)


def test_penalitzacio_horari_real_tancat_es_descartat():
    lloc = Establiment("a", "a", "farmacia", 41.39, 2.17, TANCAT)
    assert _penalitzacio(lloc, SORTIDA) == (None, None)


def test_penalitzacio_sense_horari_es_la_de_horari_no_confirmat():
    lloc = Establiment("a", "a", "farmacia", 41.39, 2.17, None)
    penalitzacio, avis = _penalitzacio(lloc, SORTIDA)
    assert penalitzacio == PENALITZACIO_SENSE_HORARI_MIN
    assert avis.codi == "horari_no_confirmat"


def test_penalitzacio_aproximat_al_mig_de_l_interval_es_la_minima():
    penalitzacio, avis = _penalitzacio(_aproximat(), DILLUNS.replace(hour=10, minute=30))
    assert penalitzacio == PENALITZACIO_MINIMA_APROXIMAT_MIN
    assert avis.codi == "horari_aproximat"


def test_penalitzacio_aproximat_a_la_vora_de_l_interval_es_la_maxima():
    penalitzacio, _ = _penalitzacio(_aproximat(), DILLUNS.replace(hour=9, minute=0))
    assert penalitzacio == PENALITZACIO_MAXIMA_APROXIMAT_MIN


def test_penalitzacio_aproximat_creix_a_mesura_que_s_apropa_a_la_vora():
    mig = _penalitzacio(_aproximat(), DILLUNS.replace(hour=10, minute=30))[0]
    mitja = _penalitzacio(_aproximat(), DILLUNS.replace(hour=9, minute=30))[0]
    vora = _penalitzacio(_aproximat(), DILLUNS.replace(hour=9, minute=0))[0]
    assert mig < mitja < vora


def test_penalitzacio_aproximat_fora_de_l_interval_es_la_de_tancat_dubtos():
    penalitzacio, avis = _penalitzacio(_aproximat(), DILLUNS.replace(hour=15, minute=0))
    assert penalitzacio == PENALITZACIO_TANCAT_APROXIMAT_MIN
    assert avis.codi == "horari_aproximat_tancat"


def _afegit(lloc):
    punt = Punt(lloc.latitud, lloc.longitud)
    return temps_minuts(ORIGEN, punt) + temps_minuts(punt, DESTI) - temps_minuts(ORIGEN, DESTI)


def test_un_candidat_dubtos_gana_si_estalvia_molt_mes_que_la_penalitzacio():
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.0, TANCAT_APROXIMAT)
    segur_lluny = _establiment("segur", "farmacia", 0.5, 0.05)
    assert _afegit(segur_lluny) - _afegit(dubtos) > PENALITZACIO_TANCAT_APROXIMAT_MIN
    pla = _planificar(["farmacia"], [[dubtos, segur_lluny]])
    assert pla.parades[0].establiment.identificador == "dubtos"
    assert pla.parades[0].avisos[0].codi == "horari_aproximat_tancat"


def test_un_candidat_dubtos_perd_si_l_estalvi_es_petit():
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.0, TANCAT_APROXIMAT)
    segur = _establiment("segur", "farmacia", 0.5, 0.002)
    assert _afegit(segur) - _afegit(dubtos) < PENALITZACIO_TANCAT_APROXIMAT_MIN
    pla = _planificar(["farmacia"], [[dubtos, segur]])
    assert pla.parades[0].establiment.identificador == "segur"


def test_el_temps_total_del_pla_no_inclou_la_penalitzacio():
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.0, TANCAT_APROXIMAT)
    pla = _planificar(["farmacia"], [[dubtos]])
    durada = pla.parades[0].durada_min
    esperat = temps_minuts(ORIGEN, Punt(dubtos.latitud, dubtos.longitud)) + durada + temps_minuts(
        Punt(dubtos.latitud, dubtos.longitud), DESTI
    )
    assert pla.temps_total_min == pytest.approx(esperat)


def test_les_alternatives_no_inclouen_candidats_dubtosos_de_tancat():
    obert = _establiment("obert", "farmacia", 0.5)
    dubtos = _establiment("dubtos", "farmacia", 0.5, 0.001, TANCAT_APROXIMAT)
    pla = _planificar(["farmacia"], [[obert, dubtos]])
    assert pla.parades[0].alternatives == ()