"""Cálculo de fechas del calendario (sin interfaz, para poder probarlo)."""
import calendar
import datetime

ANIO_MIN, ANIO_MAX = 1900, 2199


def mover(anio, mes, meses):
    """Desplaza (anio, mes) la cantidad de meses dada, sin salir de los límites."""
    total = anio * 12 + (mes - 1) + meses
    total = max(ANIO_MIN * 12, min(ANIO_MAX * 12 + 11, total))
    return total // 12, total % 12 + 1


def cuadricula(anio, mes, primer_dia=0):
    """42 fechas (6 semanas) que cubren el mes. primer_dia: 0=lunes, 6=domingo."""
    primero = datetime.date(anio, mes, 1)
    inicio = primero - datetime.timedelta(days=(primero.weekday() - primer_dia) % 7)
    return [inicio + datetime.timedelta(days=i) for i in range(42)]


def bloque_anios(anio):
    """Los 12 años que se muestran juntos en la vista de años."""
    inicio = anio - (anio - ANIO_MIN) % 12
    return list(range(inicio, inicio + 12))


def iniciales(primer_dia=0):
    """Abreviaturas de los días según el idioma del sistema."""
    return [calendar.day_abbr[(primer_dia + i) % 7].strip('.')[:2].capitalize()
            for i in range(7)]
