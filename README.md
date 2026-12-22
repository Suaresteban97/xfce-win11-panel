# barra-xfce

Barra de tareas estilo Windows 11 para XFCE: menú y apps centradas, bandeja y
reloj a la derecha, y un calendario oscuro para moverse rápido entre meses y años.

![Barra y calendario](captura.png)

## Requisitos

- XFCE 4.18 (probado en Linux Mint 22 / Ubuntu 24.04)
- `sudo apt install git python3-gi gir1.2-gtk-3.0`
- Recomendado: `sudo apt install xfce4-whiskermenu-plugin xfce4-pulseaudio-plugin`

Los plugins que no tengas instalados se omiten con un aviso.

## Instalar

```bash
git clone URL_DEL_REPO barra-xfce
cd barra-xfce
nano apps.conf      # opcional: elige tus apps fijadas
./install.sh
```

| Opción | Qué hace |
|---|---|
| `--con-docklike` | Compila [docklike](https://gitlab.xfce.org/panel-plugins/xfce4-docklike-plugin): un botón por app y miniaturas de las ventanas. Pide `sudo`. |
| `--solo-calendario` | Instala solo el calendario en tu reloj actual, sin cambiar el panel. |
| `--domingo` | La semana empieza en domingo. |

**La instalación reemplaza tu panel actual.** Antes guarda una copia en
`~/.local/share/barra-xfce/respaldo-original`. Puedes repetirla cuando cambies
`apps.conf`; los plugins que hayas añadido a mano a la barra saldrán de ella.

## Deshacer

```bash
./uninstall.sh
```

Deja el panel como estaba antes de la primera instalación.

## Calendario

Se abre y se cierra con un clic en el reloj.

| Acción | Ratón | Teclado |
|---|---|---|
| Cambiar de mes | `‹` `›` o rueda | `←` `→` |
| Cambiar de año | `«` `»` o Ctrl + rueda | `↑` `↓` |
| Saltar a un mes o año | clic en el título: meses; otro clic: años | |
| Volver a hoy | botón **Hoy** | `Inicio` |
| Cerrar | clic en otra ventana | `Esc` |

## Personalizar

- Apps fijadas: `apps.conf`
- Colores de la barra: `estilo/barra.css`
- Colores del calendario: `calendario/calendario.css`

Después de editar, ejecuta `./install.sh` otra vez.

## Pruebas

```bash
python3 tests/test_fechas.py
```

## Licencia

MIT. Docklike no se incluye aquí: se descarga de su repositorio y tiene su propia licencia.
