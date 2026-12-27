from datetime import datetime, timedelta

import pytest
from dataclasses import replace
from app.models.aparcament import Interval
from app.models.parada import Establiment, FontHorari, Gasolinera, HorariEstabliment
from app.models.ruta_guia import FONT_ORS, FONT_RECTA, RutaGuia
from app.serveis.planificador import MARGES_CORREDOR_M, planificar_parades

ORIGEN = (41.3870, 2.1700)
DESTI = (41.4036, 2.1744)
SORTIDA = datetime(2026, 12, 22, 10, 0)
OBERT = HorariEstabliment(tuple(Interval(d, 0, 1440) for d in range(1, 8)), FontHorari.REAL)
TANCAT = HorariEstabliment((), FontHorari.REAL)


def _establiment(identificador, categoria, fraccio, horari=OBERT):
    latitud = ORIGEN[0] + (DESTI[0] - ORIGEN[0]) * fraccio
    longitud = ORIGEN[1] + (DESTI[1] - ORIGEN[1]) * fraccio
    return Establiment(identificador, identificador, categoria, latitud, longitud, horari)


def _gasolinera(identificador, fraccio, preu_95=1.5):
    latitud = ORIGEN[0] + (DESTI[0] - ORIGEN[0]) * fraccio
    longitud = ORIGEN[1] + (DESTI[1] - ORIGEN[1]) * fraccio
    return Gasolinera(identificador, identificador, latitud, longitud, OBERT, preu_95, None, None)


def _ruta_fals(font=FONT_ORS, intents=()):
    def obtenir(origen, desti, proveidors):
        return RutaGuia((tuple(origen), tuple(desti)), font, intents)

    return obtenir


def _candidats_fals(taula, registre=None):
    def obtenir(categoria, ruta, marge):
        if registre is not None:
            registre.append((categoria, marge))
        return list(taula.get((categoria, marge), []))

    return obtenir


def _planificar(categories, taula, **opcions):
    opcions.setdefault("obtenir_ruta", _ruta_fals())
    return planificar_parades(ORIGEN, DESTI, SORTIDA, categories, _candidats_fals(taula), **opcions)


def test_el_resultat_porta_la_font_de_la_ruta_guia():
    resultat = _planificar(["farmacia"], {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]})
    assert resultat.font_guia == FONT_ORS


def test_el_primer_marge_que_te_candidats_es_el_que_s_utilitza():
    registre = []
    taula = {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]}
    planificar_parades(
        ORIGEN, DESTI, SORTIDA, ["farmacia"], _candidats_fals(taula, registre), obtenir_ruta=_ruta_fals()
    )
    assert registre == [("farmacia", 800)]


def test_si_no_hi_ha_candidats_s_amplia_el_passadis():
    registre = []
    taula = {("farmacia", 1500): [_establiment("f", "farmacia", 0.5)]}
    resultat = planificar_parades(
        ORIGEN, DESTI, SORTIDA, ["farmacia"], _candidats_fals(taula, registre), obtenir_ruta=_ruta_fals()
    )
    assert registre == [("farmacia", 800), ("farmacia", 1500)]
    assert resultat.pla is not None


def test_s_arriba_fins_al_marge_mes_ample_abans_de_rendir_se():
    registre = []
    taula = {("farmacia", 3000): [_establiment("f", "farmacia", 0.5)]}
    resultat = planificar_parades(
        ORIGEN, DESTI, SORTIDA, ["farmacia"], _candidats_fals(taula, registre), obtenir_ruta=_ruta_fals()
    )
    assert [marge for _, marge in registre] == list(MARGES_CORREDOR_M)
    assert resultat.pla is not None


def test_una_parada_no_trobada_no_atura_la_resta_de_la_ruta():
    taula = {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]}
    resultat = _planificar(["farmacia", "zoo"], taula)
    assert resultat.no_trobades == ("zoo",)
    assert [p.categoria for p in resultat.pla.parades] == ["farmacia"]
    assert any(a.codi == "parada_no_trobada" and a.categoria == "zoo" for a in resultat.avisos)


def test_les_restriccions_es_reindexen_quan_es_descarta_una_parada():
    taula = {
        ("farmacia", 800): [_establiment("f", "farmacia", 0.1)],
        ("supermercat", 800): [_establiment("s", "supermercat", 0.9)],
    }
    resultat = _planificar(["farmacia", "zoo", "supermercat"], taula, restriccions_ordre=[(2, 0)])
    assert [p.categoria for p in resultat.pla.parades] == ["supermercat", "farmacia"]


def test_una_restriccio_amb_una_parada_descartada_s_ignora():
    taula = {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]}
    resultat = _planificar(["farmacia", "zoo"], taula, restriccions_ordre=[(1, 0)])
    assert resultat.pla is not None


def test_si_tot_esta_tancat_no_hi_ha_pla_i_s_avisa_de_canviar_l_hora():
    taula = {("farmacia", 800): [_establiment("f", "farmacia", 0.5, TANCAT)]}
    resultat = _planificar(["farmacia"], taula)
    assert resultat.pla is None
    assert any(a.codi == "tot_tancat" for a in resultat.avisos)


def test_sense_parades_la_ruta_es_directa_i_sense_avisos():
    resultat = _planificar([], {})
    assert resultat.pla is not None
    assert resultat.pla.parades == ()
    assert resultat.avisos == ()


def test_si_la_guia_cau_a_la_recta_per_un_error_s_avisa():
    ruta = _ruta_fals(FONT_RECTA, ("ors: TimeoutError",))
    resultat = _planificar([], {}, obtenir_ruta=ruta)
    assert any(a.codi == "guia_recta" for a in resultat.avisos)


def test_si_la_guia_es_recta_sense_error_no_s_avisa():
    resultat = _planificar([], {}, obtenir_ruta=_ruta_fals(FONT_RECTA, ()))
    assert resultat.avisos == ()


def test_la_traca_comença_amb_la_ruta_guia_i_el_passadis():
    taula = {("farmacia", 1500): [_establiment("f", "farmacia", 0.5)]}
    resultat = _planificar(["farmacia"], taula)
    passos = [pas.pas for pas in resultat.pla.traca]
    assert passos[:2] == ["ruta_guia", "corredor"]
    assert "candidats" in passos
    assert resultat.pla.traca[1].dades["parades"][0]["marge_m"] == 1500


def test_la_traca_de_la_ruta_guia_porta_font_i_punts():
    resultat = _planificar([], {})
    dades = resultat.pla.traca[0].dades
    assert dades["font"] == FONT_ORS
    assert dades["punts"] == [ORIGEN, DESTI]


def test_la_mateixa_categoria_dues_vegades_nomes_consulta_un_cop_per_marge():
    registre = []
    taula = {("farmacia", 800): [_establiment("a", "farmacia", 0.3), _establiment("b", "farmacia", 0.6)]}
    planificar_parades(
        ORIGEN, DESTI, SORTIDA, ["farmacia", "farmacia"], _candidats_fals(taula, registre), obtenir_ruta=_ruta_fals()
    )
    assert registre == [("farmacia", 800)]


def test_una_gasolinera_sense_preu_es_planifica_amb_avis():
    taula = {("gasolinera", 800): [_gasolinera("g", 0.5, preu_95=None)]}
    resultat = _planificar(["gasolinera"], taula)
    assert resultat.no_trobades == ()
    assert [a.codi for a in resultat.pla.parades[0].avisos] == ["preu_desconegut"]


def test_una_gasolinera_amb_preu_es_planifica():
    resultat = _planificar(["gasolinera"], {("gasolinera", 800): [_gasolinera("g", 0.5)]})
    assert resultat.pla.parades[0].establiment.identificador == "g"


def test_mes_de_set_parades_es_error_abans_de_consultar_res():
    registre = []
    with pytest.raises(ValueError):
        planificar_parades(
            ORIGEN, DESTI, SORTIDA, ["farmacia"] * 8, _candidats_fals({}, registre), obtenir_ruta=_ruta_fals()
        )
    assert registre == []


def test_combustible_desconegut_es_error():
    with pytest.raises(ValueError):
        _planificar(["gasolinera"], {}, combustible="diesel")


def test_restriccio_d_ordre_invalida_es_error():
    with pytest.raises(ValueError):
        _planificar(["farmacia"], {}, restriccions_ordre=[(0, 3)])


def test_els_proveidors_es_passen_a_la_cascada():
    rebuts = []

    def obtenir(origen, desti, proveidors):
        rebuts.append(proveidors)
        return RutaGuia((tuple(origen), tuple(desti)), FONT_RECTA)

    proveidors = [("ors", lambda o, d: None)]
    planificar_parades(ORIGEN, DESTI, SORTIDA, [], _candidats_fals({}), proveidors=proveidors, obtenir_ruta=obtenir)
    assert rebuts == [proveidors]


def _una_farmacia():
    return {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]}


def test_origen_fora_de_barcelona_es_error():
    with pytest.raises(ValueError):
        planificar_parades(
            (48.85, 2.35), DESTI, SORTIDA, ["farmacia"], _candidats_fals(_una_farmacia()), obtenir_ruta=_ruta_fals()
        )


def test_desti_fora_de_barcelona_es_error():
    with pytest.raises(ValueError):
        planificar_parades(
            ORIGEN, (41.60, 2.17), SORTIDA, ["farmacia"], _candidats_fals(_una_farmacia()), obtenir_ruta=_ruta_fals()
        )


def test_sense_sortida_arribada_ni_ara_es_error():
    with pytest.raises(ValueError):
        planificar_parades(
            ORIGEN, DESTI, None, ["farmacia"], _candidats_fals(_una_farmacia()), obtenir_ruta=_ruta_fals()
        )


def test_sense_sortida_s_utilitza_l_hora_actual():
    ara = datetime(2026, 12, 22, 9, 30)
    resultat = planificar_parades(
        ORIGEN, DESTI, None, ["farmacia"], _candidats_fals(_una_farmacia()), ara=ara, obtenir_ruta=_ruta_fals()
    )
    assert resultat.sortida == ara


def test_amb_hora_d_arribada_es_calcula_la_sortida_cap_enrere():
    ara = datetime(2026, 12, 22, 8, 0)
    arribada = datetime(2026, 12, 22, 18, 0)
    resultat = planificar_parades(
        ORIGEN, DESTI, None, ["farmacia"], _candidats_fals(_una_farmacia()),
        arribada=arribada, ara=ara, obtenir_ruta=_ruta_fals(),
    )
    assert resultat.sortida < arribada
    assert abs((resultat.pla.arribada_desti - arribada).total_seconds()) <= 60
    assert resultat.avisos == ()


def test_si_la_sortida_calculada_ja_ha_passat_es_surt_ara_i_s_avisa():
    ara = datetime(2026, 12, 22, 17, 55)
    arribada = datetime(2026, 12, 22, 18, 0)
    resultat = planificar_parades(
        ORIGEN, DESTI, None, ["farmacia"], _candidats_fals(_una_farmacia()),
        arribada=arribada, ara=ara, obtenir_ruta=_ruta_fals(),
    )
    assert resultat.sortida == ara
    assert resultat.pla.arribada_desti > arribada
    assert any(a.codi == "sortida_passada" for a in resultat.avisos)


def test_arribada_sense_ara_es_error():
    with pytest.raises(ValueError):
        planificar_parades(
            ORIGEN, DESTI, None, ["farmacia"], _candidats_fals(_una_farmacia()),
            arribada=datetime(2026, 12, 22, 18, 0), obtenir_ruta=_ruta_fals(),
        )


def test_la_durada_opcional_de_la_parada_canvia_el_temps_total():
    base = _planificar(["farmacia"], _una_farmacia())
    llarga = _planificar(["farmacia"], _una_farmacia(), durades=[45])
    assert llarga.pla.parades[0].durada_min == 45
    assert llarga.pla.temps_total_min > base.pla.temps_total_min


def test_la_durada_none_utilitza_la_de_la_categoria():
    base = _planificar(["farmacia"], _una_farmacia())
    resultat = _planificar(["farmacia"], _una_farmacia(), durades=[None])
    assert resultat.pla.parades[0].durada_min == base.pla.parades[0].durada_min


def test_les_durades_s_ajusten_si_cau_una_categoria_no_trobada():
    taula = {("farmacia", 800): [_establiment("f", "farmacia", 0.5)]}
    resultat = _planificar(["zoo", "farmacia"], taula, durades=[10, 40])
    assert resultat.pla.parades[0].durada_min == 40


def test_la_resposta_inclou_fins_a_dues_alternatives_obertes():
    taula = {("farmacia", 800): [_establiment(f"f{i}", "farmacia", 0.2 + 0.1 * i) for i in range(4)]}
    resultat = _planificar(["farmacia"], taula)
    parada = resultat.pla.parades[0]
    assert len(parada.alternatives) == 2
    assert parada.establiment not in parada.alternatives


def test_les_alternatives_no_inclouen_establiments_tancats():
    taula = {("farmacia", 800): [_establiment("a", "farmacia", 0.5), _establiment("t", "farmacia", 0.4, TANCAT)]}
    resultat = _planificar(["farmacia"], taula)
    assert resultat.pla.parades[0].alternatives == ()


def test_la_traca_inclou_la_sortida_i_la_variant_usada():
    resultat = _planificar(["farmacia"], _una_farmacia())
    passos = [pas.pas for pas in resultat.pla.traca]
    assert "sortida" in passos and "variant" in passos

def _supermercat(identificador, nom, fraccio):
    return replace(_establiment(identificador, "supermercat", fraccio), nom=nom)


def test_amb_nom_es_tria_el_mercadona_encara_que_n_hi_hagi_un_altre_mes_a_prop():
    taula = {("supermercat", 800): [_supermercat("a", "Bonpreu", 0.5), _supermercat("b", "Mercadona", 0.9)]}
    resultat = _planificar(["supermercat"], taula, noms=["Mercadona"])
    assert [p.establiment.nom for p in resultat.pla.parades] == ["Mercadona"]


def test_si_el_nom_no_hi_es_s_amplia_el_passadis_fins_a_trobar_lo():
    taula = {
        ("supermercat", 800): [_supermercat("a", "Bonpreu", 0.5)],
        ("supermercat", 1500): [_supermercat("a", "Bonpreu", 0.5), _supermercat("b", "Mercadona", 0.9)],
    }
    resultat = _planificar(["supermercat"], taula, noms=["Mercadona"])
    assert [p.establiment.nom for p in resultat.pla.parades] == ["Mercadona"]


def test_si_el_nom_no_es_troba_enlloc_s_avisa_i_no_es_substitueix():
    taula = {("supermercat", marge): [_supermercat("a", "Bonpreu", 0.5)] for marge in MARGES_CORREDOR_M}
    resultat = _planificar(["supermercat"], taula, noms=["Mercadona"])
    assert resultat.pla.parades == ()
    assert resultat.no_trobades == ("supermercat",)
    assert any(a.codi == "parada_no_trobada" and "Mercadona" in a.text for a in resultat.avisos)


def test_es_pot_demanar_un_supermercat_amb_nom_i_un_altre_qualsevol():
    taula = {("supermercat", 800): [_supermercat("a", "Bonpreu", 0.5), _supermercat("b", "Mercadona", 0.9)]}
    resultat = _planificar(["supermercat", "supermercat"], taula, noms=["Mercadona", None])
    assert sorted(p.establiment.nom for p in resultat.pla.parades) == ["Bonpreu", "Mercadona"]


def test_noms_i_categories_de_llargada_diferent_es_error():
    with pytest.raises(ValueError):
        _planificar(["supermercat"], {}, noms=["Mercadona", None])