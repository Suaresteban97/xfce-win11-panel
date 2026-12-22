#!/usr/bin/env python3
"""Calendario emergente para el reloj del panel XFCE.

Ejecutarlo otra vez lo cierra (así el clic en el reloj lo abre y lo cierra).
  --domingo   la semana empieza en domingo (por defecto, lunes)

Teclas: ←/→ mes · ↑/↓ año · Inicio hoy · Esc cerrar. Rueda: mes; Ctrl+rueda: año.
"""
import calendar
import datetime
import locale
import pathlib
import sys

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GdkX11', '3.0')
from gi.repository import Gdk, GdkX11, Gio, GLib, Gtk

import fechas

MARGEN = 8


class Ventana(Gtk.ApplicationWindow):
    def __init__(self, app, primer_dia):
        super().__init__(application=app, title='Calendario', decorated=False,
                         resizable=False, skip_taskbar_hint=True, skip_pager_hint=True,
                         type_hint=Gdk.WindowTypeHint.UTILITY)
        self.primer_dia = primer_dia
        self.set_keep_above(True)
        self.stick()
        self.set_name('calendario-barra')
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual:
            self.set_visual(visual)

        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        caja.get_style_context().add_class('fondo')
        self.add(caja)

        self.fecha = Gtk.Label(xalign=0)
        self.fecha.get_style_context().add_class('fecha')
        caja.add(self.fecha)

        nav = Gtk.Box(spacing=2)
        self.anio_ant = self.boton('«', 'Año anterior', lambda: self.saltar(-1))
        self.mes_ant = self.boton('‹', 'Mes anterior', lambda: self.mover(-1))
        self.titulo = self.boton('', 'Elegir mes o año', self.cambiar_vista, 'titulo')
        self.mes_sig = self.boton('›', 'Mes siguiente', lambda: self.mover(1))
        self.anio_sig = self.boton('»', 'Año siguiente', lambda: self.saltar(1))
        for b in (self.anio_ant, self.mes_ant):
            nav.pack_start(b, False, False, 0)
        nav.pack_start(self.titulo, True, True, 0)
        for b in (self.mes_sig, self.anio_sig):
            nav.pack_start(b, False, False, 0)
        caja.add(nav)

        self.pila = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                              transition_duration=120)
        caja.add(self.pila)

        dias = Gtk.Grid(column_homogeneous=True, row_spacing=2, column_spacing=2)
        for i, texto in enumerate(fechas.iniciales(primer_dia)):
            etiqueta = Gtk.Label(label=texto)
            etiqueta.get_style_context().add_class('semana')
            dias.attach(etiqueta, i, 0, 1, 1)
        self.dias = []
        for i in range(42):
            etiqueta = Gtk.Label()
            etiqueta.get_style_context().add_class('dia')
            dias.attach(etiqueta, i % 7, 1 + i // 7, 1, 1)
            self.dias.append(etiqueta)
        self.pila.add_named(dias, 'dias')

        self.meses = self.rejilla('meses', self.elegir_mes)
        self.anios = self.rejilla('anios', self.elegir_anio)

        caja.add(self.boton('Hoy', 'Volver a la fecha de hoy', self.ir_a_hoy, 'hoy-boton'))

        self.add_events(Gdk.EventMask.SCROLL_MASK)
        self.connect('scroll-event', self.al_rodar)
        self.connect('key-press-event', self.al_teclear)
        self.connect('focus-out-event', lambda *_: self.destroy())
        caja.show_all()
        self.ir_a_hoy()

    # --- construcción ---------------------------------------------------------
    def boton(self, texto, ayuda, accion, clase='flecha'):
        b = Gtk.Button(label=texto, tooltip_text=ayuda, can_focus=False)
        b.get_style_context().add_class(clase)
        b.connect('clicked', lambda *_: accion())
        return b

    def rejilla(self, nombre, accion):
        g = Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                     row_spacing=4, column_spacing=4)
        botones = []
        for i in range(12):
            b = Gtk.Button(can_focus=False, hexpand=True, vexpand=True)
            b.get_style_context().add_class('opcion')
            b.connect('clicked', lambda _, n=i: accion(n))
            g.attach(b, i % 3, i // 3, 1, 1)
            botones.append(b)
        self.pila.add_named(g, nombre)
        return botones

    # --- navegación -----------------------------------------------------------
    def ir_a_hoy(self):
        hoy = datetime.date.today()
        self.anio, self.mes, self.vista = hoy.year, hoy.month, 'dias'
        self.pintar()

    def mover(self, meses):
        self.anio, self.mes = fechas.mover(self.anio, self.mes, meses)
        self.pintar()

    def saltar(self, sentido):
        """« y »: un año, o doce en la vista de años."""
        self.mover(sentido * (144 if self.vista == 'anios' else 12))

    def cambiar_vista(self):
        self.vista = {'dias': 'meses', 'meses': 'anios', 'anios': 'dias'}[self.vista]
        self.pintar()

    def elegir_mes(self, i):
        self.mes, self.vista = i + 1, 'dias'
        self.pintar()

    def elegir_anio(self, i):
        self.anio, self.vista = fechas.bloque_anios(self.anio)[i], 'meses'
        self.pintar()

    # --- dibujo ---------------------------------------------------------------
    @staticmethod
    def marcar(widget, clase, activa):
        ctx = widget.get_style_context()
        (ctx.add_class if activa else ctx.remove_class)(clase)

    def pintar(self):
        hoy = datetime.date.today()
        self.fecha.set_text(hoy.strftime('%A, %-d %B').capitalize())
        en_dias = self.vista == 'dias'
        self.mes_ant.set_visible(en_dias)
        self.mes_sig.set_visible(en_dias)
        for b, texto in ((self.anio_ant, 'anteriores'), (self.anio_sig, 'siguientes')):
            sing = 'Año anterior' if texto == 'anteriores' else 'Año siguiente'
            b.set_tooltip_text(f'12 años {texto}' if self.vista == 'anios' else sing)

        bloque = fechas.bloque_anios(self.anio)
        self.titulo.set_label({
            'dias': f'{calendar.month_name[self.mes].capitalize()} {self.anio}',
            'meses': str(self.anio),
            'anios': f'{bloque[0]} – {bloque[-1]}'}[self.vista])

        dias = fechas.cuadricula(self.anio, self.mes, self.primer_dia)
        for etiqueta, dia in zip(self.dias, dias):
            etiqueta.set_text(str(dia.day))
            self.marcar(etiqueta, 'fuera', dia.month != self.mes)
            self.marcar(etiqueta, 'hoy', dia == hoy)
        for i, b in enumerate(self.meses):
            b.set_label(calendar.month_abbr[i + 1].strip('.').capitalize())
            self.marcar(b, 'hoy', (self.anio, i + 1) == (hoy.year, hoy.month))
        for b, anio in zip(self.anios, bloque):
            b.set_label(str(anio))
            b.set_sensitive(anio <= fechas.ANIO_MAX)
            self.marcar(b, 'hoy', anio == hoy.year)
        self.pila.set_visible_child_name(self.vista)

    # --- eventos --------------------------------------------------------------
    def al_rodar(self, _, ev):
        sentido = {Gdk.ScrollDirection.UP: -1, Gdk.ScrollDirection.DOWN: 1}.get(ev.direction)
        if sentido:
            if ev.state & Gdk.ModifierType.CONTROL_MASK or self.vista != 'dias':
                self.saltar(sentido)
            else:
                self.mover(sentido)
        return True

    def al_teclear(self, _, ev):
        accion = {
            Gdk.KEY_Escape: self.destroy,
            Gdk.KEY_Left: lambda: self.mover(-1),
            Gdk.KEY_Right: lambda: self.mover(1),
            Gdk.KEY_Up: lambda: self.saltar(-1),
            Gdk.KEY_Down: lambda: self.saltar(1),
            Gdk.KEY_Home: self.ir_a_hoy,
        }.get(ev.keyval)
        if accion:
            accion()
        return bool(accion)

    def mostrar(self):
        """Junto al puntero, pegado al borde del panel y dentro de la pantalla."""
        pantalla = Gdk.Display.get_default()
        _, x, y = pantalla.get_default_seat().get_pointer().get_position()
        monitor = pantalla.get_monitor_at_point(x, y)
        area, total = monitor.get_workarea(), monitor.get_geometry()
        tam = self.get_preferred_size()[1]
        px = max(area.x + MARGEN, min(x - tam.width // 2,
                                      area.x + area.width - tam.width - MARGEN))
        abajo = y > total.y + total.height // 2
        py = area.y + area.height - tam.height - MARGEN if abajo else area.y + MARGEN
        self.move(px, py)
        self.show()
        # Hora real del servidor: sin ella xfwm4 puede negarle el foco
        self.present_with_time(GdkX11.x11_get_server_time(self.get_window()))


class Calendario(Gtk.Application):
    def __init__(self):
        super().__init__(application_id='io.github.barra_xfce.Calendario',
                         flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.ventana = None

    def do_activate(self):
        if self.ventana:  # segundo clic en el reloj: cerrar
            self.ventana.destroy()
            return
        css = Gtk.CssProvider()
        css.load_from_path(str(pathlib.Path(__file__).resolve().parent / 'calendario.css'))
        # Por encima de gtk.css del usuario: se ve igual con cualquier tema
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        self.ventana = Ventana(self, 6 if '--domingo' in sys.argv else 0)
        self.ventana.mostrar()


if __name__ == '__main__':
    if {'-h', '--help'} & set(sys.argv):
        sys.exit(print(__doc__))
    try:
        locale.setlocale(locale.LC_ALL, '')
    except locale.Error:
        pass
    GLib.set_prgname('calendario-barra')
    Calendario().run([sys.argv[0]])
