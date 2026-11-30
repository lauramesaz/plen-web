#!/usr/bin/env python3
"""Arma llms-full.txt SOLO con el texto visible de las páginas ya construidas. Uso: python3 build.py && python3 generar-llms-full.py"""
import re, html
from pathlib import Path
R = Path(__file__).parent

def texto(f):
    m = re.search(r'<main>(.*)</main>', (R / f).read_text(), re.S).group(1)
    m = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', '', m, flags=re.S)
    m = re.sub(r'<div class="cinta".*?</div></div>', '', m, flags=re.S)
    m = re.sub(r'<(h1|h2|h3|summary)[^>]*>', r'\n\n## ', m)
    m = re.sub(r'<(p|li|tr|details)[^>]*>', '\n', m)
    m = re.sub(r'</td><td>', ': ', m)
    m = html.unescape(re.sub(r'<[^>]+>', '', m))
    m = re.sub(r'\[\d+\]', '', m)
    m = re.sub(r'[ \t]+', ' ', m)
    return re.sub(r'\n\s*\n+', '\n\n', m).strip()

cab = (R / 'llms.txt').read_text().split('\n', 2)[2].split('## Páginas')[0].strip()
partes = ['# Plen Wellness · versión larga para IA', '', cab, '',
          'Nota: este archivo repite lo que dicen las páginas de la web. No incluye precio ni número de unidades por frasco a propósito: la presentación está en revisión.', '']
for f, n in [('que-es-plen.html', '¿Qué es Plen?'), ('preguntas-frecuentes.html', 'Preguntas frecuentes'), ('guia-magnesio-zinc.html', 'Guía: magnesio y zinc en bisglicinato')]:
    partes += ['', '=' * 60, f'# {n}', f'URL: https://lauramesaz.github.io/plen-web/{f}', '', texto(f)]
(R / 'llms-full.txt').write_text('\n'.join(partes) + '\n', encoding='utf-8')
print('✓ llms-full.txt')
