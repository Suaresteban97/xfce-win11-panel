#!/usr/bin/env python3
"""Volcado/carga tipada de un canal xfconf vía D-Bus.
Uso: xfconf-volcado.py dump CANAL FICHERO | load CANAL FICHERO"""
import sys
from gi.repository import Gio, GLib

bus = Gio.bus_get_sync(Gio.BusType.SESSION)
def call(method, args, rtype=None):
    return bus.call_sync('org.xfce.Xfconf', '/org/xfce/Xfconf', 'org.xfce.Xfconf',
                         method, args, rtype, Gio.DBusCallFlags.NONE, -1)

op, chan, path = sys.argv[1:4]
if op == 'dump':
    props = call('GetAllProperties', GLib.Variant('(ss)', (chan, '/')),
                 GLib.VariantType('(a{sv})')).get_child_value(0)
    with open(path, 'w') as f:
        f.write(props.print_(True) + '\n')
elif op == 'load':
    props = GLib.Variant.parse(GLib.VariantType('a{sv}'), open(path).read().strip())
    try:
        call('ResetProperty', GLib.Variant('(ssb)', (chan, '/', True)))
    except GLib.Error:
        pass  # canal vacío o inexistente
    for i in range(props.n_children()):
        kv = props.get_child_value(i)
        call('SetProperty', GLib.Variant('(ssv)', (chan, kv.get_child_value(0).get_string(),
                                                    kv.get_child_value(1).get_variant())))
    print(f'{props.n_children()} propiedades cargadas')
