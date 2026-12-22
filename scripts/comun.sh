# Funciones compartidas por install.sh y uninstall.sh (se carga con source).
CANAL=xfce4-panel
DATOS="${XDG_DATA_HOME:-$HOME/.local/share}/barra-xfce"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
RESPALDO="$DATOS/respaldo-original"
GTK_CSS="$CONFIG/gtk-3.0/gtk.css"

error() { echo "ERROR: $*" >&2; exit 1; }
aviso() { echo "AVISO: $*" >&2; }

reset() { xfconf-query -c "$CANAL" -p "$1" -r -R 2>/dev/null || true; }
setp()  { reset "$1"; xfconf-query -c "$CANAL" -p "$1" -n -t "$2" -s "$3"; }
seta()  { # seta PROP TIPO v1 v2 ...
  local p=$1 t=$2 v args=(); shift 2; reset "$p"
  for v in "$@"; do args+=(-t "$t" -s "$v"); done
  xfconf-query -c "$CANAL" -p "$p" -n -a "${args[@]}"
}

# ¿Hay un panel en ESTA sesión? Se pregunta a D-Bus, no por nombre de proceso.
panel_vivo() {
  gdbus call --session --dest org.freedesktop.DBus --object-path /org/freedesktop/DBus \
    --method org.freedesktop.DBus.NameHasOwner org.xfce.Panel 2>/dev/null | grep -q true
}
esperar_panel() { # esperar_panel si|no : hasta 10 s
  local i
  for i in $(seq 100); do
    if panel_vivo; then [ "$1" = si ] && return 0; else [ "$1" = no ] && return 0; fi
    sleep 0.1
  done
  return 1
}
cerrar_panel()   { if panel_vivo; then xfce4-panel --quit || true; esperar_panel no || error "el panel no se cerró"; fi; }
arrancar_panel() { panel_vivo || setsid xfce4-panel >/dev/null 2>&1 </dev/null & esperar_panel si || aviso "el panel no arrancó; ejecuta: xfce4-panel &"; }
