#  TABLAS DE TALLAS
# Cada fila: medidas máximas en cm que cubre esa talla + equivalencias por región

TABLA_MUJER = [
    # torso/busto, cintura, cadera
    {"torso": 82.5,  "cintura": 61.0, "cadera": 87.5,  "int": "XS",  "us": "2",  "uk": "4",  "eu": "32", "jp": "5"},
    {"torso": 85.0,  "cintura": 63.5, "cadera": 90.0,  "int": "XS",  "us": "4",  "uk": "6",  "eu": "34", "jp": "7"},
    {"torso": 87.5,  "cintura": 66.0, "cadera": 93.0,  "int": "S",   "us": "6",  "uk": "8",  "eu": "36", "jp": "9"},
    {"torso": 90.0,  "cintura": 68.5, "cadera": 95.0,  "int": "S",   "us": "8",  "uk": "10", "eu": "38", "jp": "11"},
    {"torso": 92.5,  "cintura": 71.0, "cadera": 98.0,  "int": "M",   "us": "10", "uk": "12", "eu": "40", "jp": "13"},
    {"torso": 96.5,  "cintura": 75.0, "cadera": 101.5, "int": "M",   "us": "12", "uk": "14", "eu": "42", "jp": "15"},
    {"torso": 100.5, "cintura": 79.0, "cadera": 105.5, "int": "L",   "us": "14", "uk": "16", "eu": "44", "jp": "17"},
    {"torso": 104.0, "cintura": 82.5, "cadera": 109.0, "int": "L",   "us": "16", "uk": "18", "eu": "46", "jp": "19"},
    {"torso": 109.0, "cintura": 87.5, "cadera": 114.0, "int": "XL",  "us": "18", "uk": "20", "eu": "48", "jp": "21"},
    {"torso": 114.0, "cintura": 93.0, "cadera": 119.0, "int": "XL",  "us": "20", "uk": "22", "eu": "50", "jp": "23"},
    {"torso": 119.0, "cintura": 98.0, "cadera": 124.0, "int": "XXL", "us": "22", "uk": "24", "eu": "52", "jp": "25"},
]

# Medidas de HOMBRE: valores APROXIMADOS (no vienen de tu imagen).
# Reemplázalos por la tabla que quieras usar como referencia.
TABLA_HOMBRE = [
    {"torso": 86.0,  "int": "XS",  "us": "XS",  "uk": "34", "eu": "44", "jp": "S"},
    {"torso": 94.0,  "int": "S",   "us": "S",   "uk": "36", "eu": "46", "jp": "M"},
    {"torso": 102.0, "int": "M",   "us": "M",   "uk": "40", "eu": "50", "jp": "L"},
    {"torso": 110.0, "int": "L",   "us": "L",   "uk": "42", "eu": "52", "jp": "LL"},
    {"torso": 118.0, "int": "XL",  "us": "XL",  "uk": "44", "eu": "54", "jp": "3L"},
    {"torso": 126.0, "int": "XXL", "us": "XXL", "uk": "46", "eu": "56", "jp": "4L"},
]

# Qué medidas deciden la talla en cada prenda de mujer
CLAVES_MUJER = {
    "poleras":    ["torso"],
    "pantalones": ["cintura", "cadera"],
    "vestidos":   ["torso", "cintura", "cadera"],
    "faldas":     ["cintura", "cadera"],
}

NOMBRES = {"torso": "torso/busto", "cintura": "cintura", "cadera": "cadera"}


def _indice(tabla, clave, valor):
    """Primera talla cuya medida alcanza o supera la del usuario (si queda
    entre dos tallas, se sube a la mayor). Menos que la mínima -> talla más pequeña."""
    for i, fila in enumerate(tabla):
        if valor <= fila[clave]:
            return i
    raise ValueError(
        f"Tu medida de {NOMBRES.get(clave, clave)} ({valor:g} cm) supera la última "
        f"talla de la tabla ({tabla[-1][clave]:g} cm)."
    )


def _formato(fila, extra=""):
    detalle = (f"Internacional: {fila['int']}\n"
               f"USA: {fila['us']}\n"
               f"UK: {fila['uk']}\n"
               f"Europa / Latinoamérica: {fila['eu']}\n"
               f"Japón: {fila['jp']}")
    return detalle + (f"\n\n{extra}" if extra else "")


#  PUNTO DE CONEXIÓN CON LA LÓGICA
def convertir(genero, prenda, medidas):
    nota_hombros = ("(El ancho de hombros no se usa en el cálculo: "
                    "las tablas se basan en el contorno.)") if "hombros" in medidas else ""

    # ---------- MUJER ----------
    if genero == "mujer":
        claves = CLAVES_MUJER[prenda]
        indices = {c: _indice(TABLA_MUJER, c, medidas[c]) for c in claves}
        # La talla final es la mayor de las medidas relevantes
        clave_mayor = max(indices, key=indices.get)
        fila = TABLA_MUJER[indices[clave_mayor]]

        extra = ""
        if len(claves) > 1 and len(set(indices.values())) > 1:
            extra = f"Talla determinada por tu {NOMBRES[clave_mayor]}."
        extra = "\n".join(x for x in (extra, nota_hombros) if x)
        return f"Talla US {fila['us']} ({fila['int']})", _formato(fila, extra)

    # ---------- HOMBRE ----------
    if prenda == "poleras":
        fila = TABLA_HOMBRE[_indice(TABLA_HOMBRE, "torso", medidas["torso"])]
        return f"Talla US {fila['us']}", _formato(fila, nota_hombros)

    if prenda == "pantalones":
        # Pantalón de hombre en EE.UU.: cintura x largo de pierna, en pulgadas
        cintura_in = 2 * round(medidas["cintura"] / 2.54 / 2)   # número par más cercano
        largo_in = round(medidas["largo"] / 2.54)
        cadera_in = round(medidas["cadera"] / 2.54)
        detalle = (f"Cintura: {cintura_in} in ({medidas['cintura']:g} cm)\n"
                   f"Largo de pierna: {largo_in} in ({medidas['largo']:g} cm)\n"
                   f"Cadera: {cadera_in} in ({medidas['cadera']:g} cm)")
        return f"Talla US {cintura_in} x {largo_in}", detalle

    raise ValueError("Prenda no soportada.")