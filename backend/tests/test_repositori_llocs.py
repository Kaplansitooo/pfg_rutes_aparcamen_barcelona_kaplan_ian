from app.models.localitzacio import FONT_ADRECA, FONT_CARRER, FONT_LLOC
from app.repositoris.repositori_llocs import (
    CONSULTA_ADRECES,
    CONSULTA_CARRERS,
    CONSULTA_LLOCS,
    DESTI_SQL,
    ORIGEN_SQL,
    cercar_osm_des_de_connexio,
    patrons,
)


class _Resultat:
    def __init__(self, files):
        self._files = files

    def mappings(self):
        return self

    def all(self):
        return self._files


class _ConnexioFalsa:
    def __init__(self, amb_adreces=True):
        self.consultes = []
        self._amb_adreces = amb_adreces

    def execute(self, consulta, parametres):
        self.consultes.append((str(consulta), parametres))
        if "clean.addresses" in str(consulta) and not self._amb_adreces:
            return _Resultat([])
        return _Resultat([{"nom": "X", "latitud": 41.4, "longitud": 2.17}])


def test_la_taula_de_translate_te_la_mateixa_longitud():
    assert len(ORIGEN_SQL) == len(DESTI_SQL)


def test_patrons():
    assert patrons(("sagrada", "familia")) == ["%sagrada%", "%familia%"]


def test_la_consulta_normalitza_amb_translate_i_no_amb_extensions():
    text = str(CONSULTA_ADRECES)
    assert "translate(lower(a.street)" in text
    assert "LIKE ALL" in text


def test_amb_numero_i_adreca_trobada_no_cerca_res_mes():
    connexio = _ConnexioFalsa()
    trobats = cercar_osm_des_de_connexio(connexio)(("mallorca",), "401")
    assert [t.font for t in trobats] == [FONT_ADRECA]
    assert connexio.consultes[0][1]["numero"] == "401"
    assert len(connexio.consultes) == 1


def test_amb_numero_sense_adreca_cerca_llocs_pero_no_carrers():
    connexio = _ConnexioFalsa(amb_adreces=False)
    trobats = cercar_osm_des_de_connexio(connexio)(("studio",), "54")
    assert [t.font for t in trobats] == [FONT_LLOC]
    assert len(connexio.consultes) == 2


def test_les_consultes_ordenen_per_nom_mes_curt_abans_de_limitar():
    for consulta in (CONSULTA_ADRECES, CONSULTA_LLOCS, CONSULTA_CARRERS):
        text = str(consulta)
        assert text.index("ORDER BY length") < text.index("LIMIT")


def test_sense_numero_cerca_llocs_i_carrers():
    connexio = _ConnexioFalsa()
    trobats = cercar_osm_des_de_connexio(connexio)(("mallorca",), None)
    assert [t.font for t in trobats] == [FONT_LLOC, FONT_CARRER]


def test_sense_tokens_no_consulta_res():
    connexio = _ConnexioFalsa()
    assert cercar_osm_des_de_connexio(connexio)((), None) == []
    assert connexio.consultes == []