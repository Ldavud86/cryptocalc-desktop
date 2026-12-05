
import tkinter as tk
from tkinter import ttk
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import json
import threading
import time
import os


# ============================================================
# CONFIGURACIÓN
# ============================================================

MONEDAS = {
    "BTC": {"binance": "BTCUSDT", "coingecko": "bitcoin", "cmc_id": "1", "icono": "₿"},
    "ETH": {"binance": "ETHUSDT", "coingecko": "ethereum", "cmc_id": "1027", "icono": "◆"},
    "BNB": {"binance": "BNBUSDT", "coingecko": "binancecoin", "cmc_id": "1839", "icono": "●"},
    "SOL": {"binance": "SOLUSDT", "coingecko": "solana", "cmc_id": "5426", "icono": "≋"},
    "XRP": {"binance": "XRPUSDT", "coingecko": "ripple", "cmc_id": "52", "icono": "✕"},
    "DOGE": {"binance": "DOGEUSDT", "coingecko": "dogecoin", "cmc_id": "74", "icono": "Ð"},
    "ADA": {"binance": "ADAUSDT", "coingecko": "cardano", "cmc_id": "2010", "icono": "₳"},
    "TRX": {"binance": "TRXUSDT", "coingecko": "tron", "cmc_id": "1958", "icono": "T"},
    "AVAX": {"binance": "AVAXUSDT", "coingecko": "avalanche-2", "cmc_id": "5805", "icono": "▲"},
    "LINK": {"binance": "LINKUSDT", "coingecko": "chainlink", "cmc_id": "1975", "icono": "⬡"},
    "LTC": {"binance": "LTCUSDT", "coingecko": "litecoin", "cmc_id": "2", "icono": "Ł"},
    "BCH": {"binance": "BCHUSDT", "coingecko": "bitcoin-cash", "cmc_id": "1831", "icono": "B"},
    "XLM": {"binance": "XLMUSDT", "coingecko": "stellar", "cmc_id": "512", "icono": "*"}
}


BINANCE_URL = "https://api.binance.com/api/v3/ticker/bookTicker"

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

COINMARKETCAP_LOGO_URL = (
    "https://s2.coinmarketcap.com/static/img/coins/64x64/"
)

INTERVALO_MS = 1500
INTERVALO_COINGECKO = 15

CARPETA_LOGOS = "logos"


# ============================================================
# DESCARGAR LOGOS
# ============================================================

def preparar_logos():
    """
    Crea la carpeta logos y descarga los logos
    que todavía no existan.
    """

    if not os.path.exists(CARPETA_LOGOS):
        os.makedirs(CARPETA_LOGOS)

    for moneda, info in MONEDAS.items():

        archivo = os.path.join(
            CARPETA_LOGOS,
            f"{moneda}.png"
        )

        if os.path.exists(archivo):
            continue

        url = (
            COINMARKETCAP_LOGO_URL
            + info["cmc_id"]
            + ".png"
        )

        try:

            solicitud = Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            with urlopen(
                solicitud,
                timeout=10
            ) as respuesta:

                imagen = respuesta.read()

            with open(
                archivo,
                "wb"
            ) as archivo_salida:

                archivo_salida.write(imagen)

            print(
                f"Logo descargado: {moneda}"
            )

        except Exception as error:

            print(
                f"No se pudo descargar "
                f"el logo de {moneda}: {error}"
            )


# ============================================================
# FUNCIONES DE INTERNET
# ============================================================

def obtener_binance(symbol):
    """Devuelve Bid y Ask de Binance."""

    try:

        parametros = urlencode({
            "symbol": symbol
        })

        url = (
            f"{BINANCE_URL}?{parametros}"
        )

        solicitud = Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        with urlopen(
            solicitud,
            timeout=5
        ) as respuesta:

            datos = json.loads(
                respuesta
                .read()
                .decode("utf-8")
            )

        bid = float(
            datos["bidPrice"]
        )

        ask = float(
            datos["askPrice"]
        )

        return bid, ask

    except Exception:

        return None, None


def obtener_coingecko(coin_id):
    """Devuelve el precio informado por CoinGecko."""

    try:

        parametros = urlencode({
            "ids": coin_id,
            "vs_currencies": "usd"
        })

        url = (
            f"{COINGECKO_URL}?{parametros}"
        )

        solicitud = Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        with urlopen(
            solicitud,
            timeout=5
        ) as respuesta:

            datos = json.loads(
                respuesta
                .read()
                .decode("utf-8")
            )

        return float(
            datos[coin_id]["usd"]
        )

    except Exception:

        return None


# ============================================================
# FORMATO DE PRECIOS
# ============================================================

def formato_precio(valor):

    if valor is None:
        return "-"

    if valor >= 1000:
        return f"{valor:,.2f}"

    if valor >= 1:
        return f"{valor:,.4f}"

    if valor >= 0.01:
        return f"{valor:,.6f}"

    return f"{valor:,.8f}"


# ============================================================
# CLASE PRINCIPAL
# ============================================================

class CalculadoraOrden:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Calculadora de órdenes"
        )

        self.root.geometry(
            "780x850"
        )

        self.root.resizable(
            False,
            False
        )

        self.binance_bid = None
        self.binance_ask = None

        self.coingecko_price = None

        self.consulta_en_curso = False

        self.ultima_consulta_coingecko = 0

        self.logos = {}

        self.cargar_logos()

        self.crear_interfaz()

        self.actualizar_datos()


    # ========================================================
    # CARGAR LOGOS
    # ========================================================

    def cargar_logos(self):

        for moneda in MONEDAS:

            archivo = os.path.join(
                CARPETA_LOGOS,
                f"{moneda}.png"
            )

            try:

                if os.path.exists(archivo):

                    imagen = tk.PhotoImage(
                        file=archivo
                    )

                    self.logos[moneda] = imagen

            except Exception as error:

                print(
                    f"Error cargando logo "
                    f"{moneda}: {error}"
                )


    # ========================================================
    # INTERFAZ
    # ========================================================

    def crear_interfaz(self):

        tk.Label(
            self.root,
            text="CALCULADORA DE ÓRDENES",
            font=("Arial", 20, "bold")
        ).pack(
            pady=(18, 5)
        )

        tk.Label(
            self.root,
            text="Mercado en tiempo real",
            font=("Arial", 10)
        ).pack()


        # ----------------------------------------------------
        # MONEDA
        # ----------------------------------------------------

        marco_moneda = tk.Frame(
            self.root
        )

        marco_moneda.pack(
            pady=15
        )

        tk.Label(
            marco_moneda,
            text="Moneda:",
            font=("Arial", 11, "bold")
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        self.moneda_var = tk.StringVar(
            value="BTC"
        )

        self.combo = ttk.Combobox(
            marco_moneda,
            values=list(
                MONEDAS.keys()
            ),
            textvariable=self.moneda_var,
            state="readonly",
            width=12,
            font=("Arial", 11)
        )

        self.combo.grid(
            row=0,
            column=1,
            padx=5
        )

        self.combo.bind(
            "<<ComboboxSelected>>",
            self.cambio_moneda
        )


        # ----------------------------------------------------
        # LOGO
        # ----------------------------------------------------

        self.logo_label = tk.Label(
            marco_moneda,
            width=50,
            height=50
        )

        self.logo_label.grid(
            row=0,
            column=2,
            padx=(10, 4)
        )


        # ----------------------------------------------------
        # NOMBRE DEL PAR
        # ----------------------------------------------------

        self.nombre_moneda = tk.Label(
            marco_moneda,
            text="BTC / USDT",
            font=("Arial", 10, "bold")
        )

        self.nombre_moneda.grid(
            row=0,
            column=3,
            padx=(3, 5)
        )

        self.actualizar_logo()


        # ----------------------------------------------------
        # PRECIOS EN VIVO
        # ----------------------------------------------------

        marco_precios = tk.LabelFrame(
            self.root,
            text="PRECIOS EN VIVO",
            padx=15,
            pady=10
        )

        marco_precios.pack(
            fill="x",
            padx=40,
            pady=5
        )

        self.coingecko_label = tk.Label(
            marco_precios,
            text="CoinGecko: -",
            font=("Arial", 13, "bold")
        )

        self.coingecko_label.pack(
            pady=3
        )

        self.bid_label = tk.Label(
            marco_precios,
            text="Compra (Bid): -",
            font=("Arial", 12)
        )

        self.bid_label.pack(
            pady=2
        )

        self.ask_label = tk.Label(
            marco_precios,
            text="Venta (Ask): -",
            font=("Arial", 12)
        )

        self.ask_label.pack(
            pady=2
        )

        self.spread_label = tk.Label(
            marco_precios,
            text="Spread Binance: -",
            font=("Arial", 11, "bold")
        )

        self.spread_label.pack(
            pady=(5, 2)
        )

        self.estado_label = tk.Label(
            marco_precios,
            text="Conectando...",
            font=("Arial", 9)
        )

        self.estado_label.pack()


        # ----------------------------------------------------
        # VENTANA
        # ----------------------------------------------------

        marco_ventana = tk.Frame(
            self.root
        )

        marco_ventana.pack(
            pady=13
        )

        tk.Label(
            marco_ventana,
            text="Ventana:",
            font=("Arial", 11, "bold")
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        self.ventana_var = tk.StringVar(
            value="1"
        )

        self.ventana_entry = tk.Entry(
            marco_ventana,
            textvariable=self.ventana_var,
            width=10,
            justify="center",
            font=("Arial", 11)
        )

        self.ventana_entry.grid(
            row=0,
            column=1,
            padx=4
        )

        tk.Label(
            marco_ventana,
            text="%",
            font=("Arial", 11, "bold")
        ).grid(
            row=0,
            column=2
        )


        # ----------------------------------------------------
        # TIPO DE ORDEN
        # ----------------------------------------------------

        marco_tipo = tk.Frame(
            self.root
        )

        marco_tipo.pack(
            pady=4
        )

        self.tipo_var = tk.StringVar(
            value="VENTA"
        )

        tk.Label(
            marco_tipo,
            text="Orden:",
            font=("Arial", 11, "bold")
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        tk.Radiobutton(
            marco_tipo,
            text="COMPRA",
            variable=self.tipo_var,
            value="COMPRA",
            command=self.cambiar_tipo,
            font=("Arial", 10)
        ).grid(
            row=0,
            column=1,
            padx=8
        )

        tk.Radiobutton(
            marco_tipo,
            text="VENTA",
            variable=self.tipo_var,
            value="VENTA",
            command=self.cambiar_tipo,
            font=("Arial", 10)
        ).grid(
            row=0,
            column=2,
            padx=8
        )


        # ----------------------------------------------------
        # CÁLCULO AUTOMÁTICO
        # ----------------------------------------------------

        marco_auto = tk.LabelFrame(
            self.root,
            text="CÁLCULO AUTOMÁTICO",
            padx=20,
            pady=12
        )

        marco_auto.pack(
            fill="x",
            padx=40,
            pady=(12, 6)
        )

        tk.Label(
            marco_auto,
            text="Usar el precio actual de Binance",
            font=("Arial", 10)
        ).pack()

        tk.Button(
            marco_auto,
            text="CALCULAR PRÓXIMA ORDEN",
            font=("Arial", 11, "bold"),
            command=self.calcular_automatico
        ).pack(
            pady=8
        )

        self.auto_resultado = tk.Label(
            marco_auto,
            text="-",
            font=("Arial", 15, "bold"),
            width=30
        )

        self.auto_resultado.pack(
            pady=(0, 3)
        )

        self.auto_explicacion = tk.Label(
            marco_auto,
            text="",
            font=("Arial", 10, "bold"),
            justify="center",
            anchor="center"
        )

        self.auto_explicacion.pack(
            pady=(2, 0)
        )


        # ----------------------------------------------------
        # CÁLCULO MANUAL
        # ----------------------------------------------------

        marco_manual = tk.LabelFrame(
            self.root,
            text="CÁLCULO MANUAL",
            padx=40,
            pady=25
        )

        marco_manual.pack(
            fill="x",
            padx=40,
            pady=12
        )


        # ----------------------------------------------------
        # FILA DE ENTRADA
        # ----------------------------------------------------

        fila_manual = tk.Frame(
            marco_manual
        )

        fila_manual.pack(
            pady=8
        )

        tk.Label(
            fila_manual,
            text="Precio:",
            font=("Arial", 11, "bold")
        ).pack(
            side="left",
            padx=(0, 10)
        )

        self.manual_var = tk.StringVar()

        self.manual_entry = tk.Entry(
            fila_manual,
            textvariable=self.manual_var,
            width=18,
            justify="center",
            font=("Arial", 12),
            relief="solid",
            bd=1
        )

        self.manual_entry.pack(
            side="left",
            padx=(0, 15)
        )

        self.boton_manual = tk.Button(
            fila_manual,
            text="CALCULAR VENTA",
            font=("Arial", 11, "bold"),
            width=18,
            height=1,
            command=self.calcular_manual
        )

        self.boton_manual.pack(
            side="left"
        )


        # ----------------------------------------------------
        # RESULTADO MANUAL
        # ----------------------------------------------------

        tk.Label(
            marco_manual,
            text="RESULTADO:",
            font=("Arial", 10, "bold")
        ).pack(
            pady=(15, 2)
        )


        # IMPORTANTE:
        # El ancho está definido explícitamente para evitar
        # que Tkinter recorte horizontalmente el resultado.

        self.manual_resultado = tk.Label(
            marco_manual,
            text="-",
            font=("Arial", 15, "bold"),
            width=35,
            anchor="center",
            justify="center"
        )

        self.manual_resultado.pack(
            fill="x",
            pady=(8, 8)
        )


        self.manual_explicacion = tk.Label(
            marco_manual,
            text="",
            font=("Arial", 10, "bold"),
            justify="center",
            anchor="center"
        )

        self.manual_explicacion.pack(
            fill="x",
            pady=(3, 5)
        )


        self.manual_formula = tk.Label(
            marco_manual,
            text="",
            font=("Arial", 9),
            justify="center",
            anchor="center"
        )

        self.manual_formula.pack(
            fill="x",
            pady=(3, 5)
        )


        self.manual_entry.bind(
            "<Return>",
            lambda event: self.calcular_manual()
        )


    # ========================================================
    # ACTUALIZAR LOGO
    # ========================================================

    def actualizar_logo(self):

        moneda = self.moneda_var.get()

        if moneda in self.logos:

            self.logo_label.config(
                image=self.logos[moneda],
                text=""
            )

        else:

            self.logo_label.config(
                image="",
                text=MONEDAS[moneda]["icono"],
                font=("Arial", 22, "bold")
            )


    # ========================================================
    # CAMBIAR COMPRA / VENTA
    # ========================================================

    def cambiar_tipo(self):

        if self.tipo_var.get() == "COMPRA":

            self.boton_manual.config(
                text="CALCULAR COMPRA"
            )

        else:

            self.boton_manual.config(
                text="CALCULAR VENTA"
            )

        self.limpiar_resultado()


    # ========================================================
    # CAMBIO DE MONEDA
    # ========================================================

    def cambio_moneda(self, event=None):

        moneda = self.moneda_var.get()

        self.actualizar_logo()

        self.nombre_moneda.config(
            text=f"{moneda} / USDT"
        )

        self.binance_bid = None
        self.binance_ask = None
        self.coingecko_price = None

        self.ultima_consulta_coingecko = 0

        self.limpiar_resultado()

        self.coingecko_label.config(
            text="CoinGecko: -"
        )

        self.bid_label.config(
            text="Compra (Bid): -"
        )

        self.ask_label.config(
            text="Venta (Ask): -"
        )

        self.spread_label.config(
            text="Spread Binance: -"
        )

        self.estado_label.config(
            text="Conectando..."
        )


    # ========================================================
    # LIMPIAR RESULTADOS
    # ========================================================

    def limpiar_resultado(self):

        self.auto_resultado.config(
            text="-"
        )

        self.auto_explicacion.config(
            text=""
        )

        self.manual_resultado.config(
            text="-"
        )

        self.manual_explicacion.config(
            text=""
        )

        self.manual_formula.config(
            text=""
        )


    # ========================================================
    # OBTENER VENTANA
    # ========================================================

    def obtener_ventana(self):

        try:

            valor = float(
                self.ventana_var
                .get()
                .replace(",", ".")
            )

            if valor < 0:
                return None

            return valor

        except ValueError:

            return None


    # ========================================================
    # CALCULAR DESDE REFERENCIA
    # ========================================================

    def calcular_desde_referencia(
        self,
        referencia
    ):

        ventana = self.obtener_ventana()

        if ventana is None:
            return None, None

        tipo = self.tipo_var.get()

        if tipo == "VENTA":

            resultado = referencia * (
                1 + ventana / 100
            )

            formula = (
                f"{formato_precio(referencia)} + "
                f"{ventana:g}% = "
                f"{formato_precio(resultado)}"
            )

        else:

            resultado = referencia * (
                1 - ventana / 100
            )

            formula = (
                f"{formato_precio(referencia)} - "
                f"{ventana:g}% = "
                f"{formato_precio(resultado)}"
            )

        return resultado, formula


    # ========================================================
    # CÁLCULO AUTOMÁTICO
    # ========================================================

    def calcular_automatico(self):

        ventana = self.obtener_ventana()

        if ventana is None:

            self.auto_resultado.config(
                text="Ventana inválida"
            )

            self.auto_explicacion.config(
                text=""
            )

            return


        tipo = self.tipo_var.get()


        if tipo == "COMPRA":

            if self.binance_ask is None:

                self.auto_resultado.config(
                    text="Sin precio Ask"
                )

                self.auto_explicacion.config(
                    text=""
                )

                return

            referencia = self.binance_ask
            nombre_referencia = "Ask Binance"


        else:

            if self.binance_bid is None:

                self.auto_resultado.config(
                    text="Sin precio Bid"
                )

                self.auto_explicacion.config(
                    text=""
                )

                return

            referencia = self.binance_bid
            nombre_referencia = "Bid Binance"


        resultado, formula = (
            self.calcular_desde_referencia(
                referencia
            )
        )


        if resultado is None:

            self.auto_resultado.config(
                text="Ventana inválida"
            )

            self.auto_explicacion.config(
                text=""
            )

            return


        self.auto_resultado.config(
            text=f"{formato_precio(resultado)} USDT"
        )


        spread = self.spread_porcentaje()


        if spread is None:

            spread_texto = (
                "Spread Binance: -"
            )

        else:

            spread_texto = (
                f"Spread Binance: "
                f"{spread:.4f}%"
            )


        self.auto_explicacion.config(
            text=(
                f"Referencia {nombre_referencia}: "
                f"{formato_precio(referencia)} | "
                f"{formula} | "
                f"{spread_texto}"
            )
        )


    # ========================================================
    # CÁLCULO MANUAL
    # ========================================================

    def calcular_manual(self):

        texto = self.manual_var.get().strip()


        if not texto:

            self.manual_resultado.config(
                text="Ingrese un precio"
            )

            self.manual_explicacion.config(
                text=""
            )

            self.manual_formula.config(
                text=""
            )

            return


        try:

            if "," in texto:

                referencia = float(
                    texto
                    .replace(".", "")
                    .replace(",", ".")
                )

            else:

                referencia = float(texto)


        except ValueError:

            self.manual_resultado.config(
                text="Precio inválido"
            )

            self.manual_explicacion.config(
                text=""
            )

            self.manual_formula.config(
                text=""
            )

            return


        if referencia <= 0:

            self.manual_resultado.config(
                text="Precio inválido"
            )

            self.manual_explicacion.config(
                text=""
            )

            self.manual_formula.config(
                text=""
            )

            return


        resultado, formula = (
            self.calcular_desde_referencia(
                referencia
            )
        )


        if resultado is None:

            self.manual_resultado.config(
                text="Ventana inválida"
            )

            self.manual_explicacion.config(
                text=""
            )

            self.manual_formula.config(
                text=""
            )

            return


        self.manual_resultado.config(
            text=f"{formato_precio(resultado)} USDT"
        )


        tipo = self.tipo_var.get()


        self.manual_explicacion.config(
            text=(
                f"Resultado {tipo}: "
                f"{formato_precio(resultado)} USDT"
            )
        )


        spread = self.spread_porcentaje()


        if spread is None:

            spread_texto = (
                "Spread Binance: -"
            )

        else:

            spread_texto = (
                f"Spread Binance: "
                f"{spread:.4f}%"
            )


        self.manual_formula.config(
            text=f"{formula} | {spread_texto}"
        )


    # ========================================================
    # SPREAD BINANCE
    # ========================================================

    def spread_porcentaje(self):

        if (
            self.binance_bid is None
            or self.binance_ask is None
        ):

            return None


        medio = (
            self.binance_bid
            + self.binance_ask
        ) / 2


        if medio == 0:
            return None


        return (
            (
                self.binance_ask
                - self.binance_bid
            ) / medio
        ) * 100


    # ========================================================
    # ACTUALIZAR DATOS
    # ========================================================

    def actualizar_datos(self):

        if not self.consulta_en_curso:

            self.consulta_en_curso = True

            moneda = self.moneda_var.get()

            info = MONEDAS[moneda]


            threading.Thread(
                target=self.consultar_datos,
                args=(moneda, info),
                daemon=True
            ).start()


        self.root.after(
            INTERVALO_MS,
            self.actualizar_datos
        )


    # ========================================================
    # CONSULTAR DATOS
    # ========================================================

    def consultar_datos(
        self,
        moneda,
        info
    ):

        bid, ask = obtener_binance(
            info["binance"]
        )


        ahora = time.time()

        coingecko = None


        if (
            ahora
            - self.ultima_consulta_coingecko
            >= INTERVALO_COINGECKO
        ):

            coingecko = obtener_coingecko(
                info["coingecko"]
            )


            if coingecko is not None:

                self.ultima_consulta_coingecko = ahora


        self.root.after(
            0,
            lambda: self.recibir_datos(
                moneda,
                bid,
                ask,
                coingecko
            )
        )


    # ========================================================
    # RECIBIR DATOS
    # ========================================================

    def recibir_datos(
        self,
        moneda,
        bid,
        ask,
        coingecko
    ):

        self.consulta_en_curso = False


        if moneda != self.moneda_var.get():
            return


        self.binance_bid = bid
        self.binance_ask = ask


        if coingecko is not None:

            self.coingecko_price = coingecko


        if self.coingecko_price is None:

            self.coingecko_label.config(
                text="CoinGecko: -"
            )

        else:

            self.coingecko_label.config(
                text=(
                    f"CoinGecko: "
                    f"{formato_precio(self.coingecko_price)} "
                    f"USDT"
                )
            )


        if bid is None or ask is None:

            self.bid_label.config(
                text="Compra (Bid): -"
            )

            self.ask_label.config(
                text="Venta (Ask): -"
            )

            self.spread_label.config(
                text="Spread Binance: -"
            )

            self.estado_label.config(
                text="Error consultando Binance"
            )

            return


        self.bid_label.config(
            text=(
                f"Compra (Bid): "
                f"{formato_precio(bid)} USDT"
            )
        )


        self.ask_label.config(
            text=(
                f"Venta (Ask): "
                f"{formato_precio(ask)} USDT"
            )
        )


        spread = self.spread_porcentaje()


        if spread is None:

            self.spread_label.config(
                text="Spread Binance: -"
            )

        else:

            self.spread_label.config(
                text=(
                    f"Spread Binance: "
                    f"{spread:.4f}%"
                )
            )


        self.estado_label.config(
            text=f"● Conectado | {moneda}"
        )


# ============================================================
# INICIO
# ============================================================

if __name__ == "__main__":

    preparar_logos()

    root = tk.Tk()

    app = CalculadoraOrden(
        root
    )

    root.mainloop()
