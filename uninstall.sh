#!/usr/bin/env bash
# Deja el panel como estaba antes de la primera instalación.
# Se pierden los cambios hechos al panel después de instalar la barra.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$REPO/scripts/comun.sh"
[ -s "$RESPALDO/xfce4-panel.gvariant" ] || error "no hay respaldo válido en $RESPALDO"

# Solo se quita nuestro bloque: se conserva cualquier otro cambio en gtk.css
python3 "$REPO/scripts/css-bloque.py" remove "$GTK_CSS"
trap arrancar_panel EXIT
cerrar_panel
"$REPO/scripts/xfconf-volcado.py" load "$CANAL" "$RESPALDO/xfce4-panel.gvariant"
rm -rf "$CONFIG/xfce4/panel"
if [ -d "$RESPALDO/panel" ]; then cp -a "$RESPALDO/panel" "$CONFIG/xfce4/panel"; fi
rm -rf "$DATOS/calendario"
echo "panel restaurado (el respaldo sigue en $RESPALDO)"
