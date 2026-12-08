# -*- coding: utf-8 -*-
# ================================================================
# SIGNAL_LOG.PY  —  append-only forward record of the dashboard's signal
#
# WHAT THIS IS
#   One row per instrument per closed H1 bar. Every bar, signal or no
#   signal. Written by the machine at the time the bar closes, appended to
#   a CSV, committed daily. The commit date is the evidence.
#
# WHY EVERY BAR AND NOT ONLY THE SIGNALS
#   Logging only the bars that crossed the threshold throws away the
#   denominator. With every bar recorded, any threshold can be scored
#   later without re-running history, and the 40 cutoff itself becomes
#   testable rather than assumed.
#
# WHY IT IMPORTS THE DASHBOARD INSTEAD OF REIMPLEMENTING IT
#   The record has to be of what the dashboard actually decided. A
#   reimplementation here would drift from it and prove nothing.
#
# WHAT IT NEVER DOES
#   It does not trade, it does not rewrite past rows, and it does not
#   compute forward returns. Scoring happens later, from the frozen
#   acceptance rule in HYPOTHESES.md hypothesis 9.
# ================================================================

import csv
import os
import sys
import time
import traceback
from datetime import datetime, timezone

# The dashboard runs in another process and the MT5 lock in analisis.py is
# per-process, so a call here can collide with one there and come back empty.
# A collision would cost a row permanently, because the next run is an hour
# later and the bar key has moved on. So each instrument gets one retry.
REINTENTOS = 2
ESPERA_REINTENTO = 3.0

# --- where the dashboard lives on the trading machine ------------------
# Override with:  set DASHBOARD_DIR=D:\otra\ruta
DASHBOARD_DIR = os.environ.get('DASHBOARD_DIR', r'C:\diversifica\dashboard')
SALIDA = os.environ.get('SIGNAL_LOG_CSV',
                        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     'data', 'signal_log.csv'))

INSTRUMENTOS = ['XAUUSD', 'NAS100', 'US30', 'SpotBrent', 'BTCUSD']
BLOQUES = ['volatilidad', 'volumen', 'flujo', 'correlacion']

COLUMNAS = [
    'bar_close_utc',      # the H1 bar this row is about (the dedup key)
    'logged_utc',         # when this script wrote the row
    'instrument',
    'nota',               # -100..+100
    'umbral',             # threshold in force AT THIS MOMENT, not today's
    'plan',               # COMPRA / VENTA / NONE
    'peso_volatilidad', 'peso_volumen', 'peso_flujo', 'peso_correlacion',
    'crudo_volatilidad', 'crudo_volumen', 'crudo_flujo', 'crudo_correlacion',
    'bid', 'ask', 'spread',
    'd1', 'h1',           # trend state
    'vwap', 'vwap_encima', 'confirmacion_de_acuerdo',
    'pesos',              # the weight dict as a string, so a later change is visible
    'script_version',
]
VERSION = 1


def _cargar_analisis():
    """Import the live dashboard module so the log records its real decision."""
    if DASHBOARD_DIR not in sys.path:
        sys.path.insert(0, DASHBOARD_DIR)
    import analisis
    return analisis


def _barras_ya_escritas(ruta):
    """(instrument, bar_close_utc) pairs already in the file. Append-only needs this."""
    vistas = set()
    if not os.path.exists(ruta):
        return vistas
    try:
        with open(ruta, 'r', newline='', encoding='utf-8') as f:
            for fila in csv.DictReader(f):
                vistas.add((fila.get('instrument'), fila.get('bar_close_utc')))
    except Exception:
        # A damaged file must never cause a rewrite. Stop instead.
        raise
    return vistas


def _fila(an, sim, ahora):
    """Build one row, or None if the instrument has no usable bar yet."""
    h1 = an.velas(sim, 'H1', 2, cerradas=True)
    if h1 is None or len(h1) == 0:
        return None
    barra = h1.index[-1].to_pydatetime().replace(tzinfo=timezone.utc).isoformat()

    d = an.direccion(sim)
    if d is None:
        return None

    t = an.tick(sim) or {}
    tend = {}
    try:
        tend = an.tendencia(sim) or {}
    except Exception:
        pass

    vw = d.get('vwap') or {}
    conf = d.get('confirmacion') or {}
    pesos = d.get('bloques') or {}
    crudos = d.get('crudos') or {}

    fila = {
        'bar_close_utc': barra,
        'logged_utc': ahora.isoformat(),
        'instrument': sim,
        'nota': d.get('nota'),
        'umbral': d.get('umbral'),
        'plan': d.get('plan') or 'NONE',
        'bid': t.get('bid'),
        'ask': t.get('ask'),
        'spread': t.get('spread'),
        'd1': tend.get('d1'),
        'h1': tend.get('h1'),
        'vwap': vw.get('vwap'),
        'vwap_encima': vw.get('encima'),
        'confirmacion_de_acuerdo': conf.get('de_acuerdo'),
        'pesos': str(getattr(an, 'PESOS_DIRECCION', {})),
        'script_version': VERSION,
    }
    for b in BLOQUES:
        fila['peso_' + b] = pesos.get(b)
        fila['crudo_' + b] = crudos.get(b)
    return fila


def main():
    ahora = datetime.now(timezone.utc)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)

    try:
        an = _cargar_analisis()
    except Exception:
        print('no se pudo importar analisis.py desde %s' % DASHBOARD_DIR)
        traceback.print_exc()
        return 1

    if not an.conectar():
        print('MT5 no conecta: no se escribe nada')
        return 1

    vistas = _barras_ya_escritas(SALIDA)
    nuevas = []

    for sim in INSTRUMENTOS:
        fila, ultimo_error = None, None
        for intento in range(1, REINTENTOS + 1):
            try:
                fila = _fila(an, sim, ahora)
            except Exception as e:
                fila, ultimo_error = None, e
            if fila is not None:
                break
            if intento < REINTENTOS:
                print('  %-10s intento %d sin dato, reintento en %.0fs'
                      % (sim, intento, ESPERA_REINTENTO))
                time.sleep(ESPERA_REINTENTO)

        if fila is None:
            if ultimo_error is not None:
                print('  %-10s fallo tras %d intentos (no se escribe fila parcial)'
                      % (sim, REINTENTOS))
                traceback.print_exception(type(ultimo_error), ultimo_error,
                                          ultimo_error.__traceback__)
            else:
                print('  %-10s sin barra utilizable tras %d intentos' % (sim, REINTENTOS))
            continue
        clave = (fila['instrument'], fila['bar_close_utc'])
        if clave in vistas:
            print('  %-10s barra %s ya registrada' % (sim, fila['bar_close_utc'][:16]))
            continue
        nuevas.append(fila)
        vistas.add(clave)

    if not nuevas:
        print('nada nuevo')
        return 0

    nuevo_archivo = not os.path.exists(SALIDA) or os.path.getsize(SALIDA) == 0
    with open(SALIDA, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, extrasaction='ignore')
        if nuevo_archivo:
            w.writeheader()
        for fila in nuevas:
            w.writerow(fila)

    for fila in nuevas:
        print('  %-10s %s  nota %+6s  %s' % (
            fila['instrument'], fila['bar_close_utc'][:16],
            fila['nota'], fila['plan']))
    print('%d filas anadidas -> %s' % (len(nuevas), SALIDA))
    return 0


if __name__ == '__main__':
    sys.exit(main())
