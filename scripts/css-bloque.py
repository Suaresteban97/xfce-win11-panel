#!/usr/bin/env python3
"""Inserta o quita el bloque BARRA-W11 en gtk.css.
Uso: css-bloque.py insert GTK_CSS BLOQUE_CSS | css-bloque.py remove GTK_CSS"""
import os, re, sys
PAT = re.compile(r'\n*/\* BARRA-W11 INICIO.*?/\* BARRA-W11 FIN \*/\n?', re.S)
op, css_path = sys.argv[1], sys.argv[2]
css = open(css_path, encoding='utf-8').read() if os.path.exists(css_path) else ''
if css.count('BARRA-W11 INICIO') != css.count('BARRA-W11 FIN'):
    sys.exit(f'ERROR: marcadores BARRA-W11 desparejados en {css_path}; revísalo a mano')
css = PAT.sub('\n', css).strip('\n')
if op == 'insert':
    css = (css + '\n\n' if css else '') + open(sys.argv[3], encoding='utf-8').read().strip()
os.makedirs(os.path.dirname(css_path), exist_ok=True)
tmp = css_path + '.tmp'
with open(tmp, 'w', encoding='utf-8') as f:
    f.write(css + '\n' if css else '')
os.replace(tmp, css_path)
