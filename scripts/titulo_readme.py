"""
SUME DOCBLOCK

Nombre: titulo_readme
Tipo: Herramienta de documentación

Entradas:
- Ninguna: los contornos de las letras, los colores y el texto están escritos aquí.

Acciones:
- Dibuja el título del README con letras de bloque en 3D: cada letra es un
  contorno vectorial en una caja de 88 x 128, con cara posterior desplazada,
  caras de profundidad en los bordes visibles y cara frontal con degradado.
  No usa fuentes, así que se ve igual en cualquier equipo.

Salidas:
- docs/media/titulo.svg. Con --comprobar no escribe nada y falla si el fichero
  no coincide con lo que genera este script.
"""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALIDA = ROOT / "docs" / "media" / "titulo.svg"

ANCHO_LETRA, ALTO_LETRA = 88, 128
FONDO_X, FONDO_Y = 20, -20  # hacia dónde se ve la profundidad
ESPACIO, ESPACIO_PALABRA = 12, 42

# Contornos exteriores en sentido horario (en coordenadas de pantalla) y huecos
# en sentido contrario: así side_faces() sabe qué bordes muestran profundidad.
LETRAS = {
    "A": [[(0, 128), (0, 28), (26, 0), (62, 0), (88, 28), (88, 128), (62, 128), (62, 91), (26, 91), (26, 128)],
          [(26, 31), (26, 65), (62, 65), (62, 31)]],
    "C": [[(26, 0), (88, 0), (88, 28), (26, 28), (26, 100), (88, 100), (88, 128), (26, 128), (0, 102), (0, 26)]],
    "D": [[(0, 0), (62, 0), (88, 26), (88, 102), (62, 128), (0, 128)],
          [(26, 28), (26, 100), (62, 100), (62, 28)]],
    "E": [[(0, 0), (88, 0), (88, 28), (26, 28), (26, 50), (70, 50), (70, 78), (26, 78), (26, 100), (88, 100),
           (88, 128), (0, 128)]],
    "H": [[(0, 0), (26, 0), (26, 50), (62, 50), (62, 0), (88, 0), (88, 128), (62, 128), (62, 78), (26, 78),
           (26, 128), (0, 128)]],
    "I": [[(0, 0), (88, 0), (88, 28), (57, 28), (57, 100), (88, 100), (88, 128), (0, 128), (0, 100), (31, 100),
           (31, 28), (0, 28)]],
    "M": [[(0, 128), (0, 0), (26, 0), (44, 30), (62, 0), (88, 0), (88, 128), (62, 128), (62, 58), (44, 86),
           (26, 58), (26, 128)]],
    "N": [[(0, 128), (0, 0), (26, 0), (62, 66), (62, 0), (88, 0), (88, 128), (62, 128), (26, 62), (26, 128)]],
    "O": [[(0, 0), (88, 0), (88, 128), (0, 128)], [(26, 32), (26, 96), (62, 96), (62, 32)]],
    "P": [[(0, 0), (62, 0), (88, 26), (88, 66), (62, 90), (26, 90), (26, 128), (0, 128)],
          [(26, 28), (26, 62), (62, 62), (62, 28)]],
    "R": [[(0, 0), (62, 0), (88, 26), (88, 66), (67, 84), (88, 128), (58, 128), (39, 90), (26, 90), (26, 128),
           (0, 128)], [(26, 28), (26, 62), (62, 62), (62, 28)]],
    "S": [[(88, 0), (88, 28), (26, 28), (26, 49), (62, 49), (88, 74), (88, 103), (62, 128), (0, 128), (0, 100),
           (62, 100), (62, 79), (26, 79), (0, 54), (0, 25), (26, 0)]],
}

# Los colores siguen la paleta «océano» de la animación del README.
TONOS = {
    "turquesa": {"frente": ("#2dd4bf", "#0d9488"), "arriba": "#99f6e4", "lado": "#0f766e",
                 "borde": "#064e47", "fondo": "#115e59"},
    "hielo": {"frente": ("#9bdaf2", "#65bae0"), "arriba": "#b9e8f8", "lado": "#397d9d",
              "borde": "#0e4868", "fondo": "#145b82"},
    "azul": {"frente": ("#35aae0", "#1686c2"), "arriba": "#8bd4f2", "lado": "#176b98",
             "borde": "#0e4868", "fondo": "#145b82"},
}
FILAS = [  # (palabras con su tono)
    [("ANDROID", "turquesa"), ("MCP", "hielo")],
    [("HARNESS", "azul")],
]
LEMA = "Servidor MCP local · semántica, no coordenadas · evidencia de cada acción"


def _trazo(contornos: list[list[tuple[int, int]]]) -> str:
    return " ".join("M" + " L".join(f"{x},{y}" for x, y in c) + " Z" for c in contornos)


def _caras(contornos: list[list[tuple[int, int]]], tono: dict) -> str:
    """Une cada borde visible de la cara frontal con la posterior."""

    caras = []
    for contorno in contornos:
        for p, q in zip(contorno, contorno[1:] + contorno[:1]):
            dx, dy = q[0] - p[0], q[1] - p[1]
            if dy * FONDO_X - dx * FONDO_Y <= 0:
                continue
            puntos = [p, q, (q[0] + FONDO_X, q[1] + FONDO_Y), (p[0] + FONDO_X, p[1] + FONDO_Y)]
            color = tono["arriba"] if dy <= 0 else tono["lado"]
            caras.append(f'<polygon points="{" ".join(f"{x},{y}" for x, y in puntos)}" fill="{color}" '
                         f'stroke="{tono["borde"]}" stroke-width="1.4" stroke-linejoin="round"/>')
    return "".join(caras)


def _fila(palabras: list[tuple[str, str]]) -> tuple[str, int]:
    """Dibuja una fila de palabras y devuelve el SVG y su ancho en unidades de letra."""

    partes, cursor = [], 0
    for i, (palabra, nombre_tono) in enumerate(palabras):
        if i:
            cursor += ESPACIO_PALABRA - ESPACIO
        for letra in palabra:
            contornos, tono = LETRAS[letra], TONOS[nombre_tono]
            d = _trazo(contornos)
            partes.append(
                f'<g transform="translate({cursor} 0)">'
                f'<path d="{d}" transform="translate({FONDO_X} {FONDO_Y})" fill="{tono["fondo"]}" fill-rule="evenodd"/>'
                + _caras(contornos, tono)
                + f'<path d="{d}" fill="url(#{nombre_tono})" fill-rule="evenodd" stroke="{tono["borde"]}" '
                  'stroke-width="2" stroke-linejoin="round"/></g>'
            )
            cursor += ANCHO_LETRA + ESPACIO
    return "".join(partes), cursor - ESPACIO + FONDO_X


def dibujar() -> str:
    filas = [_fila(f) for f in FILAS]
    escala = 1080 / max(ancho for _, ancho in filas)
    alto_fila = (ALTO_LETRA - FONDO_Y) * escala
    separacion = 34
    arriba = 46
    capas = []
    for i, (svg, ancho) in enumerate(filas):
        x = (1200 - ancho * escala) / 2
        y = arriba + i * (alto_fila + separacion) - FONDO_Y * escala
        capas.append(f'<g transform="translate({x:.2f} {y:.2f}) scale({escala:.5f})">{svg}</g>')
    lema_y = arriba + len(filas) * alto_fila + (len(filas) - 1) * separacion + 52
    alto = round(lema_y + 34)
    degradados = "".join(
        f'<linearGradient id="{n}" x2="0" y2="1"><stop stop-color="{t["frente"][0]}"/>'
        f'<stop offset="1" stop-color="{t["frente"][1]}"/></linearGradient>'
        for n, t in TONOS.items()
    )
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{alto}" viewBox="0 0 1200 {alto}" '
        'role="img" aria-labelledby="titulo descripcion">',
        '<title id="titulo">ANDROID MCP HARNESS</title>',
        '<desc id="descripcion">Letras de bloque en 3D, turquesa, celeste y azul, sobre fondo casi negro. '
        f'{LEMA}.</desc>',
        f"<defs>{degradados}</defs>",
        f'<rect width="1200" height="{alto}" fill="#0d1117"/>',
        *capas,
        f'<text x="600" y="{lema_y:.0f}" text-anchor="middle" fill="#f4f8fc" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="25" font-weight="500">{LEMA}</text>',
        "</svg>",
    ]) + "\n"


def main(argv: list[str]) -> int:
    svg = dibujar()
    if "--comprobar" in argv:
        if not SALIDA.is_file() or SALIDA.read_text(encoding="utf-8") != svg:
            print(f"{SALIDA.name} está desactualizado. Ejecuta python scripts/titulo_readme.py")
            return 1
        return 0
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{SALIDA.relative_to(ROOT).as_posix()}  {len(svg.encode()) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
