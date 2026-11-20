import customtkinter as ctk
from tkinter import messagebox

# ---------------------------------------------------------------------------
#  PALETA (cambiar aquí para cambiar todo el look)
# ---------------------------------------------------------------------------
# Cada color es (modo claro, modo oscuro). CustomTkinter elige solo el que toca.
BG = ("#DDD5C5", "#1C1F24")            # fondo general (lino más profundo / carbón)
CARD = ("#F5F1E8", "#272B32")          # tarjeta del formulario
PRIMARY = ("#2F4A6B", "#4F78AD")       # relleno principal (azul denim)
PRIMARY_HOVER = ("#243A55", "#6389BD")
PRIMARY_TEXT = ("#2F4A6B", "#8DB1E3")  # azul cuando se usa como color de texto
ACCENT = ("#D9A441", "#D9A441")        # acento (mostaza)
ACCENT_SOFT = ("#F3E3BC", "#3A3222")   # fondo del recuadro de resultado
TEXT = ("#22262B", "#ECE8DF")          # texto principal
MUTED = ("#6F6E66", "#9A9A92")         # texto secundario
SOFT = ("#CFC7B5", "#343942")          # botones secundarios (Limpiar)
SOFT_HOVER = ("#C4BBA7", "#40464F")
BORDER = ("#C9C0AE", "#3B4048")

FUENTE = "Segoe UI"


# ===========================================================================
#  PUNTO DE CONEXIÓN CON LA LÓGICA  (reemplazar el contenido de esta función)
# ===========================================================================
def convertir(genero, prenda, medidas):
    # TODO: implementar la conversión cm -> talla US.
    return "Talla US ?", f"{genero} / {prenda}\n{medidas}"


# ===========================================================================
#  CONFIGURACIÓN: prendas por género y medidas que pide cada una
#  (clave, etiqueta visible). Si una prenda no está aquí, no aparece.
# ===========================================================================
CAMPOS = {
    "mujer": {
        "poleras":    [("torso", "Torso / busto (contorno)"),
                       ("cintura", "Cintura"),
                       ("hombros", "Hombros (ancho)")],
        "pantalones": [("cintura", "Cintura"),
                       ("cadera", "Cadera (contorno)")],
        "vestidos":   [("torso", "Torso / busto (contorno)"),
                       ("cintura", "Cintura"),
                       ("cadera", "Cadera (contorno)")],
        "faldas":     [("cintura", "Cintura"),
                       ("cadera", "Cadera (contorno)")],
    },
    "hombre": {
        "poleras":    [("torso", "Torso / pecho (contorno)"),
                       ("hombros", "Hombros (ancho)")],
        "pantalones": [("cintura", "Cintura"),
                       ("cadera", "Cadera (contorno)"),
                       ("largo", "Largo de pierna (entrepierna)")],
    },
}

AYUDAS = {
    "poleras": "Mide el contorno en la parte más ancha del torso y el ancho de hombro a hombro.",
    "pantalones": "Mide la cintura en su parte más estrecha y la cadera en la parte más ancha.",
    "vestidos": "Se necesitan busto, cintura y cadera.",
    "faldas": "Mide la cintura en su parte más estrecha y la cadera en la parte más ancha.",
}


# ===========================================================================
#  INTERFAZ
# ===========================================================================
class Chips(ctk.CTkFrame):
    """Fila de botones separados, todos del mismo ancho. El activo va relleno."""

    def __init__(self, parent, command, height=40, font=None):
        super().__init__(parent, fg_color="transparent")
        self.command = command
        self.height = height
        self.font = font
        self.botones = {}

    def set_values(self, values):
        for b in self.botones.values():
            b.destroy()
        self.botones = {}
        for c in range(8):  # limpiar configuración de columnas anterior
            self.columnconfigure(c, weight=0, uniform="")
        for i, v in enumerate(values):
            self.columnconfigure(i, weight=1, uniform="chip")
            b = ctk.CTkButton(self, text=v, height=self.height,
                              corner_radius=self.height // 2, border_width=2,
                              font=self.font, command=lambda v=v: self._click(v))
            b.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0))
            self.botones[v] = b

    def _click(self, valor):
        self.set(valor)
        self.command(valor)

    def set(self, valor):
        for v, b in self.botones.items():
            if v == valor:
                b.configure(fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
                            text_color="white", border_color=PRIMARY)
            else:
                b.configure(fg_color="transparent", hover_color=SOFT,
                            text_color=TEXT, border_color=BORDER)


class Formulario(ctk.CTkFrame):
    def __init__(self, parent, genero, prenda):
        super().__init__(parent, fg_color="transparent")
        self.genero = genero
        self.prenda = prenda
        self.entradas = {}
        self.columnconfigure(0, weight=1)

        # Ruta visible: así siempre se sabe dónde se está
        ctk.CTkLabel(self, text=f"{genero.capitalize()}  ›  {prenda.capitalize()}",
                     font=ctk.CTkFont(FUENTE, 18, "bold"), text_color=PRIMARY_TEXT,
                     anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(self, text=AYUDAS[prenda], font=ctk.CTkFont(FUENTE, 12),
                     text_color=MUTED, wraplength=400, justify="left",
                     anchor="w").grid(row=1, column=0, sticky="w", pady=(0, 14))

        # Campos
        campos = ctk.CTkFrame(self, fg_color="transparent")
        campos.grid(row=2, column=0, sticky="ew")
        campos.columnconfigure(0, weight=1)
        for i, (clave, etiqueta) in enumerate(CAMPOS[genero][prenda]):
            ctk.CTkLabel(campos, text=etiqueta, font=ctk.CTkFont(FUENTE, 13),
                         text_color=TEXT, anchor="w").grid(row=i, column=0, sticky="w", pady=6)
            e = ctk.CTkEntry(campos, width=100, height=36, corner_radius=12,
                             fg_color=BG, border_color=BORDER, border_width=1,
                             text_color=TEXT, placeholder_text="0",
                             placeholder_text_color=MUTED, font=ctk.CTkFont(FUENTE, 13))
            e.grid(row=i, column=1, padx=(10, 6), pady=6)
            ctk.CTkLabel(campos, text="cm", font=ctk.CTkFont(FUENTE, 12),
                         text_color=MUTED).grid(row=i, column=2, pady=6)
            self.entradas[clave] = e

        # Botones
        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.grid(row=3, column=0, sticky="w", pady=(16, 10))
        ctk.CTkButton(botones, text="Convertir", command=self.on_convertir,
                      width=130, height=40, corner_radius=20,
                      fg_color=PRIMARY, hover_color=PRIMARY_HOVER, text_color="white",
                      font=ctk.CTkFont(FUENTE, 13, "bold")).pack(side="left")
        ctk.CTkButton(botones, text="Limpiar", command=self.limpiar,
                      width=100, height=40, corner_radius=20,
                      fg_color=SOFT, hover_color=SOFT_HOVER, text_color=TEXT,
                      font=ctk.CTkFont(FUENTE, 13)).pack(side="left", padx=(10, 0))

        # Recuadro de resultado (oculto hasta que haya uno)
        self.caja = ctk.CTkFrame(self, corner_radius=16, fg_color=ACCENT_SOFT,
                                 border_width=2, border_color=ACCENT)
        self.caja.columnconfigure(0, weight=1)
        self.resultado = ctk.CTkLabel(self.caja, text="", text_color=PRIMARY_TEXT,
                                      font=ctk.CTkFont(FUENTE, 24, "bold"))
        self.resultado.grid(row=0, column=0, padx=16, pady=(14, 2))
        self.detalle = ctk.CTkLabel(self.caja, text="", text_color=TEXT, justify="center",
                                    font=ctk.CTkFont(FUENTE, 12))
        self.detalle.grid(row=1, column=0, padx=16, pady=(0, 14))
        self.caja.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        self.caja.grid_remove()

    def on_convertir(self):
        medidas = {}
        for clave, e in self.entradas.items():
            texto = e.get().strip().replace(",", ".")
            try:
                valor = float(texto)
                if valor <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Dato inválido",
                                       f"Ingresa un número válido (en cm) para «{clave}».")
                e.focus_set()
                return
            medidas[clave] = valor

        try:
            res, det = convertir(self.genero, self.prenda, medidas)
        except ValueError as err:
            messagebox.showinfo("Aviso", str(err))
            return

        self.resultado.configure(text=res)
        self.detalle.configure(text=det or "")
        self.caja.grid()

    def limpiar(self):
        for e in self.entradas.values():
            e.delete(0, "end")
        self.resultado.configure(text="")
        self.detalle.configure(text="")
        self.caja.grid_remove()


class App(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        ctk.set_appearance_mode("light")
        self.title("Multitalla")
        self.geometry("540x680")
        self.minsize(500, 640)

        # --- Encabezado ---
        cabecera = ctk.CTkFrame(self, fg_color="transparent")
        cabecera.pack(fill="x", padx=28, pady=(24, 16))
        cabecera.columnconfigure(0, weight=1)
        ctk.CTkLabel(cabecera, text="Conversor de tallas", text_color=TEXT,
                     font=ctk.CTkFont(FUENTE, 26, "bold"), anchor="w").grid(
            row=0, column=0, sticky="w")
        ctk.CTkLabel(cabecera, text="Ingresa tus medidas en centímetros y obtén tu talla americana.",
                     text_color=MUTED, font=ctk.CTkFont(FUENTE, 12), anchor="w").grid(
            row=1, column=0, sticky="w")

        # Interruptor de modo oscuro (arriba a la derecha)
        self.switch_oscuro = ctk.CTkSwitch(
            cabecera, text="Modo oscuro", command=self._toggle_oscuro,
            font=ctk.CTkFont(FUENTE, 12), text_color=TEXT,
            progress_color=PRIMARY, button_color=("#FFFFFF", "#ECE8DF"),
            button_hover_color=("#F0F0F0", "#FFFFFF"), fg_color=SOFT)
        self.switch_oscuro.grid(row=0, column=1, rowspan=2, sticky="e", padx=(12, 0))

        # --- 1) Género (chips separados: el activo va relleno en azul) ---
        self.genero_btn = Chips(self, command=self._on_genero, height=42,
                                font=ctk.CTkFont(FUENTE, 14, "bold"))
        self.genero_btn.set_values([g.capitalize() for g in CAMPOS])
        self.genero_btn.pack(fill="x", padx=28, pady=(0, 10))

        # --- 2) Prendas (cambian según el género) ---
        self.prenda_btn = Chips(self, command=self._on_prenda, height=36,
                                font=ctk.CTkFont(FUENTE, 13))
        self.prenda_btn.pack(fill="x", padx=28, pady=(0, 14))

        # --- Tarjeta blanca redondeada donde va el formulario ---
        self.tarjeta = ctk.CTkFrame(self, corner_radius=24, fg_color=CARD,
                                    border_width=1, border_color=BORDER)
        self.tarjeta.pack(fill="both", expand=True, padx=28, pady=(0, 24))

        # Se crean todos los formularios una vez; así se conservan los datos
        self.formularios = {
            (g, p): Formulario(self.tarjeta, g, p)
            for g, prendas in CAMPOS.items() for p in prendas
        }

        self.genero_actual = None
        self.prenda_actual = None
        self.form_actual = None
        self.genero_btn.set("Mujer")
        self._mostrar("mujer", "poleras")

    # -- eventos --
    def _toggle_oscuro(self):
        ctk.set_appearance_mode("dark" if self.switch_oscuro.get() else "light")

    def _on_genero(self, valor):
        genero = valor.lower()
        # Mantener la misma prenda si existe en el otro género
        prenda = self.prenda_actual if self.prenda_actual in CAMPOS[genero] else next(iter(CAMPOS[genero]))
        self._mostrar(genero, prenda)

    def _on_prenda(self, valor):
        self._mostrar(self.genero_actual, valor.lower())

    def _mostrar(self, genero, prenda):
        if genero != self.genero_actual:
            self.prenda_btn.set_values([p.capitalize() for p in CAMPOS[genero]])
            self.genero_actual = genero
        self.prenda_btn.set(prenda.capitalize())
        self.prenda_actual = prenda

        if self.form_actual is not None:
            self.form_actual.pack_forget()
        self.form_actual = self.formularios[(genero, prenda)]
        self.form_actual.pack(fill="both", expand=True, padx=24, pady=22)


if __name__ == "__main__":
    App().mainloop()
