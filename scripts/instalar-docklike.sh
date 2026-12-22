#!/usr/bin/env bash
# Compila e instala xfce4-docklike-plugin 0.4.2 desde su repositorio oficial.
# Es la última versión basada en libwnck (las 0.5.x exigen libxfce4windowing,
# que Xfce 4.18 no trae). Pide la contraseña de sudo.
set -euo pipefail
TAG=xfce4-docklike-plugin-0.4.2
S="${XDG_CACHE_HOME:-$HOME/.cache}/barra-xfce/xfce4-docklike-plugin"

sudo apt-get install -y git build-essential xfce4-dev-tools libxfce4panel-2.0-dev \
  libxfce4ui-2-dev libwnck-3-dev libgtk-3-dev libx11-dev intltool gettext

mkdir -p "$(dirname "$S")"
[ -d "$S/.git" ] || git clone https://gitlab.xfce.org/panel-plugins/xfce4-docklike-plugin.git "$S"
cd "$S"
git fetch -q --tags
git checkout -q "$TAG"
./autogen.sh --prefix=/usr --libdir="$(pkg-config --variable=libdir libxfce4panel-2.0)"
make -j"$(nproc)"
sudo make install
echo "docklike instalado"
