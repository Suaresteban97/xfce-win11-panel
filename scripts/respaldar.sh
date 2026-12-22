#!/usr/bin/env bash
# Respalda la configuración original del panel (una sola vez, de forma atómica).
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$AQUI/comun.sh"
if [ -s "$RESPALDO/xfce4-panel.gvariant" ]; then echo "respaldo ya existe: $RESPALDO"; exit 0; fi
T="$RESPALDO.tmp"; rm -rf "$T"; mkdir -p "$T"
[ -d "$CONFIG/xfce4/panel" ] && cp -a "$CONFIG/xfce4/panel" "$T/panel"
[ -f "$GTK_CSS" ] && cp -a "$GTK_CSS" "$T/"
"$AQUI/xfconf-volcado.py" dump "$CANAL" "$T/xfce4-panel.gvariant"
[ -s "$T/xfce4-panel.gvariant" ]
rm -rf "$RESPALDO"; mv "$T" "$RESPALDO"
echo "respaldo creado: $RESPALDO"
