# -*- coding: utf-8 -*-
"""
carry_scan.py - Que instrumentos te pagan por mantener la posicion, y en que lado
gold-brent | Magdalena Montoya

    python carry_scan.py              los que cotizan ahora
    python carry_scan.py --todos      todos los simbolos del broker
    python carry_scan.py --min 5      solo los que pagan mas del 5% anual

POR QUE NORMALIZAR
  El swap crudo no se puede comparar. El Brent paga +8.01 por lote y noche
  sobre un nocional de unos 9.500 dolares; el oro paga otra cifra sobre
  365.000. Son porcentajes completamente distintos vestidos de numeros
  parecidos. Aqui todo va anualizado como porcentaje del nocional, que es
  la unica forma de ponerlos en la misma columna.

LO QUE ESTO NO ES
  No es una lista de operaciones que abrir.

  El carry es la COMPENSACION por soportar un riesgo, y lo normal es que el
  precio tienda a moverse en contra de quien lo cobra. Esa es la razon de
  que se pague. Tus propios largos de Brent lo enseñan: +46 de swap cobrado
  y -222 de precio en el mismo periodo. El carry mejoro la posicion; no la
  salvo.

  Un carry alto es una pregunta, no una respuesta: dice que el mercado esta
  pagando mucho por que alguien soporte algo. Lo que hay que averiguar
  despues es el que.
"""

import os
import sys
import glob

REF = 10000.0          # nocional de referencia en dolares, para comparar
MIS = ["XAUUSD", "SpotBrent", "SpotCrude", "NAS100", "US30", "BTCUSD", "ETHUSD"]


def conectar(mt5):
    if mt5.initialize():
        return True
    rutas = glob.glob(r"C:\Program Files\*\terminal64.exe")
    rutas += glob.glob(os.path.expanduser(
        r"~\AppData\Roaming\MetaQuotes\Terminal\*\terminal64.exe"))
    for r in rutas:
        if mt5.initialize(path=r):
            return True
    return False


def medir(mt5, nombre):
    """Swap anualizado como % del nocional, en los dos lados."""
    info = mt5.symbol_info(nombre)
    if info is None:
        return None
    tick = mt5.symbol_info_tick(nombre)
    if tick is None or tick.bid <= 0:
        return None

    precio = (tick.bid + tick.ask) / 2.0
    tam = info.trade_contract_size
    nocional = precio * tam                       # dolares por lote
    if nocional <= 0:
        return None
    unidad = info.point * tam                     # 1 punto de swap -> dinero/lote
    largo = info.swap_long * unidad               # por lote y noche
    corto = info.swap_short * unidad

    a_largo = largo * 365.0 / nocional * 100.0
    a_corto = corto * 365.0 / nocional * 100.0

    # filas poco fiables: nocional absurdo o tasas imposibles suelen ser
    # datos mal configurados en el broker, no oportunidades
    dudoso = []
    if nocional < 100:
        dudoso.append("nocional %.0f" % nocional)
    if max(abs(a_largo), abs(a_corto)) > 200:
        dudoso.append("tasa absurda")

    return dict(simbolo=nombre, precio=precio, nocional=nocional,
                largo=largo, corto=corto, a_largo=a_largo, a_corto=a_corto,
                spread=(tick.ask - tick.bid) * tam,
                dudoso=", ".join(dudoso))


def tabla(filas, titulo, lado, n=25):
    """lado: 'a_largo' o 'a_corto'."""
    etq = "LARGO" if lado == "a_largo" else "CORTO"
    buenos = [f for f in filas if not f["dudoso"] and f[lado] > 0]
    buenos.sort(key=lambda x: -x[lado])
    print()
    print("=" * 86)
    print("%s  -  te pagan por estar %s" % (titulo, etq))
    print("=" * 86)
    if not buenos:
        print("  ninguno")
        return
    print("  %-14s %11s %13s %11s %11s" % (
        "simbolo", "precio", "nocional/lote", "USD/noche", "anual %"))
    print("  " + "-" * 82)
    for f in buenos[:n]:
        print("  %-14s %11.4f %13s %11.2f %10.1f%%" % (
            f["simbolo"], f["precio"], format(f["nocional"], ",.0f"),
            f["largo"] if lado == "a_largo" else f["corto"], f[lado]))
    if len(buenos) > n:
        print("  ... y %d mas" % (len(buenos) - n))


def main():
    import MetaTrader5 as mt5

    todos = "--todos" in sys.argv
    minimo = 0.0
    if "--min" in sys.argv:
        minimo = float(sys.argv[sys.argv.index("--min") + 1])

    if not conectar(mt5):
        raise SystemExit("No conecta a MT5. Abre MetaTrader 5 y repite.")

    simbolos = mt5.symbols_get() or []
    nombres = [s.name for s in simbolos]
    if not todos:
        nombres = [s.name for s in simbolos if getattr(s, "visible", True)]
    print("escaneando %d simbolos%s..." % (
        len(nombres), "" if todos else " (los de tu Market Watch; usa --todos para el resto)"))

    filas = []
    for i, n in enumerate(nombres):
        if not todos:
            mt5.symbol_select(n, True)
        r = medir(mt5, n)
        if r:
            filas.append(r)
        if todos and i and i % 300 == 0:
            print("   ... %d de %d" % (i, len(nombres)))

    if minimo > 0:
        filas = [f for f in filas
                 if max(f["a_largo"], f["a_corto"]) >= minimo]

    print("\n%d instrumentos con datos utilizables" % len(filas))

    tabla(filas, "COBRAS EN EL LADO LARGO", "a_largo")
    tabla(filas, "COBRAS EN EL LADO CORTO", "a_corto")

    # los tuyos siempre, cobren o paguen
    mios = [f for f in filas if f["simbolo"] in MIS]
    if mios:
        print()
        print("=" * 86)
        print("TUS INSTRUMENTOS  (cobren o paguen)")
        print("=" * 86)
        print("  %-14s %13s %12s %12s %11s %11s" % (
            "simbolo", "nocional/lote", "largo USD", "corto USD", "largo %", "corto %"))
        print("  " + "-" * 82)
        for f in sorted(mios, key=lambda x: -x["a_largo"]):
            print("  %-14s %13s %12.2f %12.2f %10.1f%% %10.1f%%" % (
                f["simbolo"], format(f["nocional"], ",.0f"),
                f["largo"], f["corto"], f["a_largo"], f["a_corto"]))

    dud = [f for f in filas if f["dudoso"]]
    if dud:
        print()
        print("  (%d filas descartadas por datos poco fiables: %s...)" % (
            len(dud), ", ".join(f["simbolo"] for f in dud[:6])))

    print()
    print("=" * 86)
    print("COMO LEER ESTO")
    print("=" * 86)
    print("  Un carry alto NO es una operacion. Es la compensacion por soportar")
    print("  un riesgo, y lo habitual es que el precio tienda a moverse contra")
    print("  quien la cobra. Por eso se paga.")
    print()
    print("  Tus largos de Brent: +46 de swap cobrado y -222 de precio en el")
    print("  mismo periodo. El carry mejoro la posicion, no la salvo.")
    print()
    print("  La pregunta util no es 'cual paga mas' sino 'por soportar que me")
    print("  estan pagando esto, y estoy dispuesta a soportarlo'.")
    print()

    mt5.shutdown()


if __name__ == "__main__":
    main()
