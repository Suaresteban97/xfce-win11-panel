#!/usr/bin/env bash
# Barra estilo Windows 11 para XFCE. Se puede ejecutar las veces que haga falta.
#   ./install.sh                    toda la barra
#   ./install.sh --con-docklike     además compila docklike (miniaturas; pide sudo)
#   ./install.sh --solo-calendario  solo el calendario, sin tocar el resto del panel
#   --domingo                       la semana del calendario empieza en domingo
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$REPO/scripts/comun.sh"

DOCKLIKE=no SOLO_CAL=no DOMINGO=""
for a in "$@"; do case $a in
  --con-docklike) DOCKLIKE=si ;;
  --solo-calendario) SOLO_CAL=si ;;
  --domingo) DOMINGO=" --domingo" ;;
  -h|--help) sed -n '2,6s/^# \{0,1\}//p' "$0"; exit 0 ;;
  *) error "opción desconocida: $a (usa --help)" ;;
esac; done

# --- requisitos ---------------------------------------------------------------
[ "$(id -u)" -ne 0 ] || error "ejecútalo con tu usuario, sin sudo"
for c in xfce4-panel xfconf-query gdbus python3; do
  command -v "$c" >/dev/null || error "falta '$c'; esta barra es para XFCE"
done
python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk" 2>/dev/null \
  || error "falta PyGObject: sudo apt install python3-gi gir1.2-gtk-3.0"
[ "$DOCKLIKE" = no ] || "$REPO/scripts/instalar-docklike.sh"

"$REPO/scripts/respaldar.sh"

# --- calendario ---------------------------------------------------------------
mkdir -p "$DATOS/calendario"
cp "$REPO"/calendario/{calendario.py,fechas.py,calendario.css} "$DATOS/calendario/"
CAL="python3 \"$DATOS/calendario/calendario.py\"$DOMINGO"

# Plugins actuales: "ID TIPO" por línea
PLUGINS="$(xfconf-query -c "$CANAL" -p /plugins -lv 2>/dev/null \
  | sed -nE 's|^/plugins/plugin-([0-9]+) +([^ ]+)$|\1 \2|p')"

if [ "$SOLO_CAL" = si ]; then
  ids="$(awk '$2=="clock"{print $1}' <<<"$PLUGINS")"
  [ -n "$ids" ] || error "no hay ningún plugin Reloj (clock) en tu panel"
  for id in $ids; do setp "/plugins/plugin-$id/command" string "$CAL"; done
  echo "calendario instalado: haz clic en el reloj"
  exit 0
fi

# --- estilo ---------------------------------------------------------------------
python3 "$REPO/scripts/css-bloque.py" insert "$GTK_CSS" "$REPO/estilo/barra.css"

# Pase lo que pase a partir de aquí, el panel vuelve a arrancar
trap arrancar_panel EXIT
cerrar_panel

# --- plugins ------------------------------------------------------------------
# Los que ya existen se reutilizan (conservan sus ajustes); el resto se crea en
# IDs 101+, y los de uso interno (separadores y lanzadores) en 201+.
siguiente=101
hay()   { [ -f "/usr/share/xfce4/panel/plugins/$1.desktop" ]; }
plugin() { # plugin TIPO -> deja el ID en $ID; falla si no está instalado
  hay "$1" || { aviso "plugin '$1' no instalado, se omite"; return 1; }
  ID="$(awk -v t="$1" '$2==t{print $1; exit}' <<<"$PLUGINS")"
  if [ -z "$ID" ]; then
    while grep -q "^$siguiente " <<<"$PLUGINS"; do siguiente=$((siguiente+1)); done
    ID=$siguiente; siguiente=$((siguiente+1))
    setp "/plugins/plugin-$ID" string "$1"
  fi
}
for id in $(seq 201 260); do
  reset "/plugins/plugin-$id"; rm -rf "$CONFIG/xfce4/panel/launcher-$id"
done
sep() { setp "/plugins/plugin-$1" string separator
        setp "/plugins/plugin-$1/style" uint 0; setp "/plugins/plugin-$1/expand" bool "$2"; }
sep 201 true; sep 202 false; sep 203 true

# Izquierda y centro
ORDEN=()
if plugin showdesktop; then ORDEN+=("$ID"); fi
ORDEN+=(201)
if plugin whiskermenu || plugin applicationsmenu; then ORDEN+=("$ID"); fi

# Apps fijadas
APPS=()
while read -r app; do
  app="${app%%#*}"; app="${app//[[:space:]]/}"; app="${app%.desktop}"
  [ -n "$app" ] || continue
  archivo=""
  for d in "${XDG_DATA_HOME:-$HOME/.local/share}" /usr/local/share /usr/share /var/lib/flatpak/exports/share; do
    if [ -f "$d/applications/$app.desktop" ]; then archivo="$d/applications/$app.desktop"; break; fi
  done
  if [ -n "$archivo" ]; then APPS+=("$archivo"); else aviso "app '$app' no instalada, se omite"; fi
done < "$REPO/apps.conf"

mkdir -p "$CONFIG/xfce4/panel"
if hay docklike; then
  # Un botón por app, indicador de abierta y miniaturas al pasar el ratón
  plugin docklike; ORDEN+=("$ID")
  FIJADAS=""; for f in "${APPS[@]}"; do FIJADAS+="$(basename "$f" .desktop);"; done
  cat > "$CONFIG/xfce4/panel/docklike-$ID.rc" <<EOF
[user]
pinned=$FIJADAS
showPreviews=true
previewScale=0.18
noWindowsListIfSingle=false
onlyDisplayVisible=false
onlyDisplayScreen=false
showWindowCount=false
middleButtonBehavior=0
indicatorOrientation=0
indicatorStyle=0
inactiveIndicatorStyle=1
indicatorColorFromTheme=false
indicatorColor=rgb(82,148,226)
inactiveColor=rgba(200,200,200,0.8)
forceIconSize=true
iconSize=28
keyComboActive=false
keyAloneActive=false
EOF
else
  # Sin docklike: lanzadores + lista de ventanas clásica
  aviso "docklike no instalado: sin miniaturas (./install.sh --con-docklike las añade)"
  id=211
  for f in "${APPS[@]}"; do
    n="$(basename "$f")"; dir="$CONFIG/xfce4/panel/launcher-$id"
    mkdir -p "$dir"; cp "$f" "$dir/"
    setp "/plugins/plugin-$id" string launcher
    seta "/plugins/plugin-$id/items" string "$n"
    ORDEN+=("$id"); id=$((id+1))
  done
  T=/plugins/plugin-204
  setp $T string tasklist
  setp $T/show-labels bool false
  setp $T/grouping bool true
  setp $T/flat-buttons bool true
  setp $T/show-handle bool false
  setp $T/middle-click uint 1
  ORDEN+=(202 204)
fi

# Derecha
ORDEN+=(203)
if plugin systray; then
  setp "/plugins/plugin-$ID/single-row" bool true  # con 48 px usaría 2 filas
  ORDEN+=("$ID")
fi
for t in xapp-status-plugin pulseaudio power-manager-plugin notification-plugin; do
  if plugin "$t"; then ORDEN+=("$ID"); fi
done
if plugin clock; then
  K="/plugins/plugin-$ID"
  setp "$K/mode" uint 2
  setp "$K/digital-layout" uint 1
  setp "$K/digital-time-format" string "%H:%M"
  setp "$K/digital-time-font" string "Sans Bold 9"
  setp "$K/digital-date-font" string "Sans 8"
  setp "$K/command" string "$CAL"
  ORDEN+=("$ID")
fi

# --- panel ----------------------------------------------------------------------
reset /panels
P=/panels/panel-1
setp $P/position string "p=10;x=0;y=0"
setp $P/mode uint 0
setp $P/length uint 100
setp $P/size uint 48
setp $P/icon-size uint 28
setp $P/background-style uint 0
setp $P/background-alpha uint 85
setp $P/enter-opacity uint 100
setp $P/leave-opacity uint 100
setp $P/position-locked bool true
seta $P/plugin-ids int "${ORDEN[@]}"
setp /panels/dark-mode bool true
xfconf-query -c "$CANAL" -p /panels -n -a -t int -s 1

echo "barra instalada (para deshacer: ./uninstall.sh)"
