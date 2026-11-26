"""
Pruebas de tallas.py

Poner este archivo en la misma carpeta que tallas.py y ejecutar:
    pip install pytest
    pytest -v
"""
import pytest

from tallas import (
    CLAVES_MUJER,
    TABLA_HOMBRE,
    TABLA_MUJER,
    _indice,
    convertir,
)

ORDEN_INT = ["XS", "S", "M", "L", "XL", "XXL"]


# ===========================================================================
#  Integridad de las tablas
# ===========================================================================
class TestTablas:
    @pytest.mark.parametrize("clave", ["torso", "cintura", "cadera"])
    def test_medidas_mujer_son_crecientes(self, clave):
        valores = [f[clave] for f in TABLA_MUJER]
        assert valores == sorted(valores)
        assert len(set(valores)) == len(valores), "no debe haber medidas repetidas"

    def test_medidas_hombre_son_crecientes(self):
        valores = [f["torso"] for f in TABLA_HOMBRE]
        assert valores == sorted(valores)
        assert len(set(valores)) == len(valores)

    @pytest.mark.parametrize("tabla", [TABLA_MUJER, TABLA_HOMBRE])
    def test_todas_las_filas_tienen_todas_las_regiones(self, tabla):
        for fila in tabla:
            for region in ("int", "us", "uk", "eu", "jp"):
                assert fila.get(region), f"falta «{region}» en {fila}"

    @pytest.mark.parametrize("tabla", [TABLA_MUJER, TABLA_HOMBRE])
    def test_talla_internacional_no_baja_al_subir_de_fila(self, tabla):
        posiciones = [ORDEN_INT.index(f["int"]) for f in tabla]
        assert posiciones == sorted(posiciones)

    def test_claves_de_cada_prenda_existen_en_la_tabla_de_mujer(self):
        for prenda, claves in CLAVES_MUJER.items():
            for c in claves:
                assert c in TABLA_MUJER[0], f"{prenda}: «{c}» no está en la tabla"


# ===========================================================================
#  _indice
# ===========================================================================
class TestIndice:
    @pytest.mark.parametrize("i", range(len(TABLA_MUJER)))
    def test_medida_exacta_da_su_propia_fila(self, i):
        assert _indice(TABLA_MUJER, "torso", TABLA_MUJER[i]["torso"]) == i

    def test_medida_menor_que_la_minima_da_la_talla_mas_pequena(self):
        assert _indice(TABLA_MUJER, "torso", 50) == 0

    def test_entre_dos_tallas_sube_a_la_mayor(self):
        # 82.5 -> fila 0, 85.0 -> fila 1; 83 queda en medio
        assert _indice(TABLA_MUJER, "torso", 83) == 1

    def test_justo_sobre_la_ultima_talla_falla(self):
        with pytest.raises(ValueError, match="supera la última"):
            _indice(TABLA_MUJER, "torso", 119.1)

    def test_mensaje_de_error_usa_el_nombre_legible(self):
        with pytest.raises(ValueError, match="torso/busto"):
            _indice(TABLA_MUJER, "torso", 200)

    def test_mensaje_de_error_con_clave_desconocida_usa_la_clave(self):
        with pytest.raises(ValueError, match="peso"):
            _indice([{"peso": 1}], "peso", 2)


# ===========================================================================
#  convertir: mujer
# ===========================================================================
class TestMujer:
    @pytest.mark.parametrize("torso, us, intl", [
        (82.5, "2", "XS"),    # límite exacto de la primera talla
        (82.6, "4", "XS"),    # un pelo más: sube
        (90.0, "8", "S"),
        (96.5, "12", "M"),
        (119.0, "22", "XXL"),  # límite exacto de la última
    ])
    def test_poleras(self, torso, us, intl):
        res, _ = convertir("mujer", "poleras", {"torso": torso})
        assert res == f"Talla US {us} ({intl})"

    def test_pantalones_manda_la_medida_mayor(self):
        # cintura 61 -> fila 0, cadera 98 -> fila 4 (US 10)
        res, det = convertir("mujer", "pantalones", {"cintura": 61, "cadera": 98})
        assert res == "Talla US 10 (M)"
        assert "Talla determinada por tu cadera." in det

    def test_pantalones_manda_la_cintura_si_es_mayor(self):
        # cintura 79 -> fila 6, cadera 90 -> fila 1
        res, det = convertir("mujer", "pantalones", {"cintura": 79, "cadera": 90})
        assert res == "Talla US 14 (L)"
        assert "Talla determinada por tu cintura." in det

    def test_sin_aviso_cuando_las_medidas_coinciden(self):
        res, det = convertir("mujer", "pantalones", {"cintura": 61, "cadera": 87.5})
        assert res == "Talla US 2 (XS)"
        assert "Talla determinada" not in det

    def test_faldas(self):
        res, _ = convertir("mujer", "faldas", {"cintura": 66, "cadera": 93})
        assert res == "Talla US 6 (S)"

    def test_vestidos_usa_las_tres_medidas(self):
        medidas = {"torso": 82.5, "cintura": 79, "cadera": 90}
        res, det = convertir("mujer", "vestidos", medidas)
        assert res == "Talla US 14 (L)"
        assert "cintura" in det

    def test_el_detalle_muestra_todas_las_regiones(self):
        _, det = convertir("mujer", "poleras", {"torso": 90})
        assert "Internacional: S" in det
        assert "USA: 8" in det
        assert "UK: 10" in det
        assert "Europa / Latinoamérica: 38" in det
        assert "Japón: 11" in det

    def test_poleras_nunca_muestra_aviso_de_talla_determinada(self):
        _, det = convertir("mujer", "poleras", {"torso": 100})
        assert "Talla determinada" not in det

    def test_nota_de_hombros_aparece_solo_si_se_ingresan(self):
        _, con = convertir("mujer", "poleras",
                           {"torso": 90, "cintura": 70, "hombros": 40})
        _, sin = convertir("mujer", "poleras", {"torso": 90, "cintura": 70})
        assert "ancho de hombros no se usa" in con
        assert "ancho de hombros" not in sin

    def test_hombros_no_cambia_la_talla(self):
        base, _ = convertir("mujer", "poleras", {"torso": 90})
        con_hombros, _ = convertir("mujer", "poleras", {"torso": 90, "hombros": 99})
        assert base == con_hombros

    def test_aviso_y_nota_se_muestran_juntos(self):
        medidas = {"torso": 82.5, "cintura": 79, "cadera": 90, "hombros": 40}
        _, det = convertir("mujer", "vestidos", medidas)
        assert "Talla determinada por tu cintura.\n(El ancho de hombros" in det

    @pytest.mark.parametrize("prenda, medidas, campo", [
        ("poleras", {"torso": 130}, "torso/busto"),
        ("pantalones", {"cintura": 100, "cadera": 100}, "cintura"),
        ("faldas", {"cintura": 70, "cadera": 130}, "cadera"),
    ])
    def test_medida_fuera_de_rango_lanza_valueerror(self, prenda, medidas, campo):
        with pytest.raises(ValueError, match=campo):
            convertir("mujer", prenda, medidas)

    def test_una_talla_mayor_en_cada_medida_nunca_baja_la_talla(self):
        """Si aumentan las medidas, la talla no puede disminuir."""
        anterior = -1
        for torso in range(80, 120):
            res, _ = convertir("mujer", "poleras", {"torso": torso})
            us = int(res.split()[2])
            assert us >= anterior
            anterior = us

    @pytest.mark.xfail(reason="Hoy lanza KeyError en vez de ValueError con una "
                              "prenda de mujer que no existe", strict=False)
    def test_prenda_inexistente_de_mujer_lanza_valueerror(self):
        with pytest.raises(ValueError):
            convertir("mujer", "zapatos", {"torso": 90})


# ===========================================================================
#  convertir: hombre, poleras
# ===========================================================================
class TestHombrePoleras:
    @pytest.mark.parametrize("torso, talla", [
        (80, "XS"),
        (86, "XS"),     # límite exacto
        (86.1, "S"),
        (102, "M"),
        (126, "XXL"),   # límite exacto de la última
    ])
    def test_poleras(self, torso, talla):
        res, _ = convertir("hombre", "poleras", {"torso": torso})
        assert res == f"Talla US {talla}"

    def test_detalle_muestra_todas_las_regiones(self):
        _, det = convertir("hombre", "poleras", {"torso": 94})
        assert "Internacional: S" in det
        assert "USA: S" in det
        assert "UK: 36" in det
        assert "Europa / Latinoamérica: 46" in det
        assert "Japón: M" in det

    def test_fuera_de_rango(self):
        with pytest.raises(ValueError, match="supera la última"):
            convertir("hombre", "poleras", {"torso": 126.1})

    def test_nota_de_hombros(self):
        _, con = convertir("hombre", "poleras", {"torso": 94, "hombros": 46})
        _, sin = convertir("hombre", "poleras", {"torso": 94})
        assert "ancho de hombros no se usa" in con
        assert "ancho de hombros" not in sin


# ===========================================================================
#  convertir: hombre, pantalones
# ===========================================================================
class TestHombrePantalones:
    def test_formato_y_detalle(self):
        res, det = convertir("hombre", "pantalones",
                             {"cintura": 80, "largo": 80, "cadera": 100})
        assert res == "Talla US 32 x 31"
        assert "Cintura: 32 in (80 cm)" in det
        assert "Largo de pierna: 31 in (80 cm)" in det
        assert "Cadera: 39 in (100 cm)" in det

    @pytest.mark.parametrize("cintura_cm, cintura_in", [
        (71, 28),
        (73, 28),
        (75, 30),
        (80, 32),
        (85, 34),
        (100, 40),
    ])
    def test_cintura_se_redondea_a_numero_par(self, cintura_cm, cintura_in):
        res, _ = convertir("hombre", "pantalones",
                           {"cintura": cintura_cm, "largo": 80, "cadera": 100})
        assert res.split()[2] == str(cintura_in)

    def test_la_cintura_siempre_es_par(self):
        for cm in range(60, 130):
            res, _ = convertir("hombre", "pantalones",
                               {"cintura": cm, "largo": 80, "cadera": 100})
            assert int(res.split()[2]) % 2 == 0

    @pytest.mark.parametrize("largo_cm, largo_in", [(76.2, 30), (81, 32), (86.4, 34)])
    def test_largo_de_pierna_en_pulgadas(self, largo_cm, largo_in):
        res, _ = convertir("hombre", "pantalones",
                           {"cintura": 80, "largo": largo_cm, "cadera": 100})
        assert res.endswith(f"x {largo_in}")

    def test_la_cadera_no_cambia_la_talla(self):
        a, _ = convertir("hombre", "pantalones",
                         {"cintura": 80, "largo": 80, "cadera": 90})
        b, _ = convertir("hombre", "pantalones",
                         {"cintura": 80, "largo": 80, "cadera": 130})
        assert a == b


# ===========================================================================
#  convertir: prendas no soportadas
# ===========================================================================
class TestNoSoportadas:
    @pytest.mark.parametrize("prenda", ["vestidos", "faldas", "zapatos"])
    def test_hombre_sin_esa_prenda(self, prenda):
        with pytest.raises(ValueError, match="no soportada"):
            convertir("hombre", prenda, {"torso": 90})