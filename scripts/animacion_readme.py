"""
SUME DOCBLOCK

Nombre: animacion_readme
Tipo: Herramienta de documentación

Entradas:
- Ninguna: la escena, los tiempos y la paleta están escritos aquí.

Acciones:
- Genera la animación SVG del README: una llamada MCP recorriendo el sistema
  entero en tres actos (observar, actuar, rechazar), con el bloqueo único, el
  techo del ejecutor y la evidencia a la vista. Solo CSS dentro del SVG, sin
  scripts, para que GitHub la anime dentro de una etiqueta <img>.

Salidas:
- docs/media/arnes-en-accion.svg. Con --comprobar no escribe nada y falla si el
  fichero no coincide con lo que genera este script.
"""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALIDA = ROOT / "docs" / "media" / "arnes-en-accion.svg"

CICLO = 18.0  # segundos de un bucle completo

# Tarjeta oscura propia: se ve igual sobre el tema claro y el oscuro de GitHub.
# Cambiar de paleta es cambiar PALETA; el test exige que el SVG publicado coincida.
_BASE = {"texto": "#e5e7eb", "tenue": "#94a3b8", "linea": "#ffffff22", "cristal": "#ffffff0a"}
PALETAS = {
    "oceano": {**_BASE, "fondo1": "#021a1f", "fondo2": "#07223f", "primario": "#2dd4bf",
               "secundario": "#60a5fa", "medio": "#0ea5e9", "verde": "#a3e635", "ambar": "#fbbf24",
               "rojo": "#fb7185", "halo1": "#14b8a6", "halo2": "#3b82f6", "onda": "#0d9488"},
    "neon": {**_BASE, "fondo1": "#0a0f1f", "fondo2": "#160b33", "primario": "#a78bfa",
             "secundario": "#22d3ee", "medio": "#6366f1", "verde": "#34d399", "ambar": "#fbbf24",
             "rojo": "#fb7185", "halo1": "#7c3aed", "halo2": "#06b6d4", "onda": "#7c3aed"},
    "atardecer": {**_BASE, "fondo1": "#1c0a14", "fondo2": "#2a1033", "primario": "#f472b6",
                  "secundario": "#fb923c", "medio": "#e879f9", "verde": "#4ade80", "ambar": "#fde047",
                  "rojo": "#ef4444", "halo1": "#db2777", "halo2": "#ea580c", "onda": "#db2777"},
}
PALETA = "oceano"
C = PALETAS[PALETA]
SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


# --- Tiempos -----------------------------------------------------------------

def _pc(t: float) -> str:
    return f"{max(0.0, min(CICLO, t)) / CICLO * 100:.3f}%"


class Escena:
    """Acumula keyframes y reglas CSS mientras se dibuja el SVG."""

    def __init__(self) -> None:
        self.css: list[str] = []
        self._n = 0

    def _nombre(self, base: str) -> str:
        self._n += 1
        return f"{base}{self._n}"

    def ventana(self, tramos: list[tuple[float, float]], tope: float = 1.0, rampa: float = 0.15) -> str:
        """Clase que muestra un elemento solo en los tramos dados."""

        nombre = self._nombre("v")
        marcas = {0.0: 0.0, CICLO: 0.0}
        for a, b in tramos:
            marcas.setdefault(max(0.0, a - rampa), 0.0)
            marcas[a] = tope
            marcas[b] = tope
            # Un tramo que llega al final del ciclo sigue encendido al dar la vuelta.
            if b + rampa < CICLO:
                marcas[b + rampa] = 0.0
        cuerpo = " ".join(f"{_pc(t)}{{opacity:{v:g}}}" for t, v in sorted(marcas.items()))
        self.css.append(f"@keyframes {nombre}{{{cuerpo}}}")
        self.css.append(f".{nombre}{{opacity:0;animation:{nombre} {CICLO:g}s linear infinite}}")
        return nombre

    def recorrido(self, puntos: list[tuple[float, float, float]]) -> str:
        """Clase que lleva un elemento por los puntos (t, x, y) y lo oculta fuera de ellos."""

        nombre = self._nombre("r")
        (t0, x0, y0), (t1, x1, y1) = puntos[0], puntos[-1]
        marcas = [(0.0, x0, y0, 0), (t0 - 0.05, x0, y0, 0)]
        marcas += [(t, x, y, 1) for t, x, y in puntos]
        marcas += [(t1 + 0.1, x1, y1, 0), (CICLO, x1, y1, 0)]
        cuerpo = " ".join(
            f"{_pc(t)}{{transform:translate({x:g}px,{y:g}px);opacity:{o}}}" for t, x, y, o in marcas
        )
        self.css.append(f"@keyframes {nombre}{{{cuerpo}}}")
        self.css.append(f".{nombre}{{opacity:0;animation:{nombre} {CICLO:g}s ease-in-out infinite}}")
        return nombre

    def propio(self, base: str, keyframes: str, extra: str = "", duracion: float = CICLO,
               curva: str = "linear") -> str:
        """Clase con keyframes escritos a mano (escalas, giros, sacudidas)."""

        nombre = self._nombre(base)
        self.css.append(f"@keyframes {nombre}{{{keyframes}}}")
        self.css.append(f".{nombre}{{{extra}animation:{nombre} {duracion:g}s {curva} infinite}}")
        return nombre


# --- Piezas de dibujo ----------------------------------------------------------

def _texto(x: float, y: float, contenido: str, tam: float, color: str, *, peso: int = 400,
           ancla: str = "middle", fuente: str = SANS, clase: str = "", extra: str = "") -> str:
    c = f' class="{clase}"' if clase else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{fuente}" font-size="{tam:g}" '
            f'font-weight="{peso}" fill="{color}" text-anchor="{ancla}"{c}{extra}>{escape(contenido)}</text>')


def _cristal(x: float, y: float, w: float, h: float, *, rx: float = 14, borde: str | None = None,
             relleno: str | None = None, clase: str = "", grosor: float = 1.2, filtro: str = "") -> str:
    c = f' class="{clase}"' if clase else ""
    f = f' filter="url(#{filtro})"' if filtro else ""
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" '
            f'fill="{relleno or C["cristal"]}" stroke="{borde or C["linea"]}" stroke-width="{grosor:g}"{c}{f}/>')


def _brillo(x: float, y: float, w: float, h: float, color: str, clase: str, rx: float = 14) -> str:
    """Contorno de neón que se enciende al paso del paquete."""

    return (f'<g class="{clase}"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" '
            f'fill="{color}" fill-opacity=".12" stroke="{color}" stroke-width="2" filter="url(#brillo)"/></g>')


def _cable(puntos: list[tuple[float, float]], fluye: str) -> str:
    """Una conexión tenue con un hilo de datos que corre siempre por encima."""

    d = " ".join(f"{'M' if i == 0 else 'L'}{x:g} {y:g}" for i, (x, y) in enumerate(puntos))
    return (f'<path d="{d}" fill="none" stroke="{C["linea"]}" stroke-width="2"/>'
            f'<path d="{d}" fill="none" stroke="{C["primario"]}" stroke-opacity=".55" stroke-width="2" '
            f'stroke-dasharray="3 11" stroke-linecap="round" class="{fluye}"/>')


def _paquete(e: Escena, puntos: list[tuple[float, float, float]], color: str) -> str:
    """Un orbe con estela: cuatro copias del mismo recorrido, cada una un poco detrás."""

    clase = e.recorrido(puntos)
    capas = []
    for i in range(4, 0, -1):
        capas.append(f'<circle class="{clase}" style="animation-delay:{i * 0.045:.3f}s" '
                     f'r="{7 - i * 1.2:.1f}" fill="{color}" opacity="{0.5 - i * 0.1:.1f}"/>')
    capas.append(f'<g class="{clase}"><circle r="13" fill="{color}" opacity=".35" filter="url(#brillo)"/>'
                 f'<circle r="7.5" fill="{color}"/><circle r="3.2" fill="#ffffff"/></g>')
    return "".join(capas)


# Iconos de 20 px centrados en (0, 0).
ICONOS = {
    "Contratos": '<rect x="-7" y="-9" width="14" height="18" rx="2.5" fill="none" stroke="{c}" stroke-width="1.8"/>'
                 '<path d="M-3.5 -3.5h7M-3.5 0.5h7M-3.5 4.5h4" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>',
    "Guardias": '<path d="M0 -10 L8 -6.5 V0 C8 5 4.5 8.5 0 10 C-4.5 8.5 -8 5 -8 0 V-6.5 Z" fill="none" '
                'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'
                '<path d="M-3.5 0 L-1 2.6 L4 -2.6" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
    "Ejecutor": '<circle r="8.5" fill="none" stroke="{c}" stroke-width="1.8"/>'
                '<path d="M-2.5 -12h5" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
}
ESTACIONES = [  # (centro x, nombre, subtítulo, ancho)
    (310, "Contratos", "valida la intención", 108),
    (430, "Guardias", "solo emulador local", 108),
    (550, "Bloqueo", None, 108),
    (682, "Ejecutor", "techo de 90 s", 124),
]
Y_EST = 205
CLIENTE = (200, 205)
APPIUM, UIA2, ADB = (872, 172), (872, 250), (872, 328)
TOQUE = (1046, 222)  # la fila «Calendar» del móvil


def dibujar() -> str:
    e = Escena()
    capas: list[str] = []
    add = capas.append
    fluye = e.propio("f", "from{stroke-dashoffset:0}to{stroke-dashoffset:-28}", duracion=0.9)

    # Fondo: degradado profundo, dos halos y una rejilla de puntos.
    add('<rect width="1200" height="600" rx="20" fill="url(#fondo)"/>')
    add('<rect width="1200" height="600" rx="20" fill="url(#puntos)"/>')
    add('<circle cx="420" cy="230" r="330" fill="url(#halo-1)"/>')
    add('<circle cx="1040" cy="300" r="260" fill="url(#halo-2)"/>')
    add('<rect x=".75" y=".75" width="1198.5" height="598.5" rx="19.5" fill="none" stroke="#ffffff14"/>')

    # Título.
    add(_texto(1176, 46, "android-mcp-harness", 22, "url(#degradado-titulo)", peso=800, ancla="end"))
    add(_texto(1176, 68, "una llamada MCP, de principio a fin", 13, C["tenue"], ancla="end"))

    # Clientes.
    add(_cristal(20, 150, 180, 110))
    add('<g transform="translate(110 178)"><path d="M0 -11 C1.5 -3 3 -1.5 11 0 C3 1.5 1.5 3 0 11 '
        f'C-1.5 3 -3 1.5 -11 0 C-3 -1.5 -1.5 -3 0 -11Z" fill="{C["primario"]}" filter="url(#brillo)"/></g>')
    add(_texto(110, 214, "Cliente MCP", 18, C["texto"], peso=700))
    add(_texto(110, 236, "el modelo", 13, C["tenue"]))
    add(_cristal(20, 330, 180, 58))
    add(_texto(110, 355, "otro cliente", 14, C["texto"], peso=700))
    add(_texto(110, 375, "a la vez", 12.5, C["tenue"]))
    add(_texto(220, 194, "stdio", 12, C["tenue"]))

    # Arnés.
    add(f'<rect x="240" y="118" width="522" height="348" rx="18" fill="#ffffff06" '
        f'stroke="url(#degradado-marco)" stroke-width="2"/>')
    add(_texto(258, 146, "ARNÉS MCP", 13, C["primario"], peso=800, ancla="start",
               extra=' letter-spacing="2.5"'))
    add(_cable([(200, 205), (256, 205)], fluye))
    for (a, _, _, wa), (b, _, _, wb) in zip(ESTACIONES, ESTACIONES[1:]):
        add(_cable([(a + wa / 2, Y_EST), (b - wb / 2, Y_EST)], fluye))

    pasos = {310: [(0.9, 1.2), (5.8, 6.1)], 430: [(1.2, 1.5), (6.1, 6.4)],
             550: [(1.5, 1.8), (6.4, 6.7)], 682: [(6.7, 7.0)]}
    color_paso = {310: C["secundario"], 430: C["secundario"], 550: C["ambar"], 682: C["primario"]}
    for cx, nombre, sub, ancho in ESTACIONES:
        x = cx - ancho / 2
        add(_cristal(x, 166, ancho, 80, rx=14))
        add(_brillo(x, 166, ancho, 80, color_paso[cx], e.ventana(pasos[cx])))
        if nombre in ICONOS:
            add(f'<g transform="translate({cx} 186)">' + ICONOS[nombre].format(c=C["tenue"]) + "</g>")
        add(_texto(cx, 216, nombre, 15, C["texto"], peso=700))
        if sub:
            add(_texto(cx, 234, sub, 11.5, C["tenue"]))

    # Bloqueo: el candado se cierra mientras alguien es dueño del emulador.
    ocupado = [(1.6, 3.95), (6.5, 11.0)]
    libre = [(0, 1.45), (4.1, 6.35), (11.15, CICLO)]
    cuerpo = '<rect x="-7.5" y="-2" width="15" height="12" rx="2.5" fill="{c}"/>'
    add(f'<g transform="translate(550 184)" class="{e.ventana(libre)}">'
        + cuerpo.format(c=C["verde"])
        + f'<path d="M-4.5 -2 V-6 A4.5 4.5 0 0 1 4.5 -6 V-4" fill="none" stroke="{C["verde"]}" '
          'stroke-width="2.2" transform="translate(0 -3)"/></g>')
    add(f'<g transform="translate(550 184)" class="{e.ventana(ocupado)}" filter="url(#brillo)">'
        + cuerpo.format(c=C["ambar"])
        + f'<path d="M-4.5 -2 V-6 A4.5 4.5 0 0 1 4.5 -6 V-2" fill="none" stroke="{C["ambar"]}" stroke-width="2.2"/></g>')
    add(_texto(550, 234, "● libre", 12, C["verde"], peso=700, clase=e.ventana(libre)))
    add(_texto(550, 234, "● ocupado", 12, C["ambar"], peso=700, clase=e.ventana(ocupado)))

    # Ejecutor: la aguja del cronómetro gira mientras dura la acción.
    aguja = e.propio(
        "g", f"0%{{transform:rotate(0)}} {_pc(6.8)}{{transform:rotate(0)}} {_pc(10.0)}{{transform:rotate(320deg)}} "
             f"{_pc(10.05)}{{transform:rotate(0)}} 100%{{transform:rotate(0)}}",
        "transform-box:view-box;transform-origin:682px 186px;",
    )
    add(f'<path d="M682 186 V180" stroke="{C["ambar"]}" stroke-width="2" stroke-linecap="round" class="{aguja}"/>')

    # Marcas de paso del acto 2.
    for cx, t in ((310, 5.95), (430, 6.25), (550, 6.55), (682, 6.85)):
        add(f'<g class="{e.ventana([(t, 10.9)])}"><circle cx="{cx + 44 if cx != 682 else cx + 52}" cy="172" r="9" '
            f'fill="{C["verde"]}" filter="url(#brillo)"/>'
            f'<path d="M{(cx + 44 if cx != 682 else cx + 52) - 4} 172 l3 3 l5 -6" fill="none" stroke="#0b1020" '
            'stroke-width="2.2" stroke-linecap="round"/></g>')

    # Rechazo del acto 3: el contrato se enciende en rojo y sacude la llamada.
    sacude = e.propio(
        "s", f"0%{{transform:translateX(0)}} {_pc(13.45)}{{transform:translateX(0)}} "
             + " ".join(f"{_pc(13.45 + i * 0.06)}{{transform:translateX({d}px)}}"
                        for i, d in enumerate((-7, 7, -6, 6, -4, 4, -2, 0), start=1))
             + " 100%{transform:translateX(0)}",
    )
    add(f'<g class="{e.ventana([(13.45, 15.7)])}"><g class="{sacude}">'
        + f'<rect x="256" y="166" width="108" height="80" rx="14" fill="#2a0f1c" stroke="{C["rojo"]}" '
          'stroke-width="2" filter="url(#brillo)"/>'
        + f'<path d="M302 178 l16 16 M318 178 l-16 16" stroke="{C["rojo"]}" stroke-width="3.2" stroke-linecap="round"/>'
        + _texto(310, 216, "Contratos", 15, C["rojo"], peso=700)
        + _texto(310, 234, "no es un selector", 11.5, C["rojo"]) + "</g></g>")

    # Camino de observación: ADB de solo lectura, sin pasar por Appium.
    add(_cable([(550, 246), (550, 328), (802, 328)], fluye))
    add(_texto(566, 318, "observar · ADB de solo lectura", 12.5, C["secundario"], ancla="start"))

    # Evidencia.
    add(_cristal(498, 362, 248, 90))
    add(_brillo(498, 362, 248, 90, C["verde"], e.ventana([(9.6, 10.6)])))
    add(_texto(514, 388, "Evidencia", 15, C["texto"], peso=700, ancla="start"))
    add(_texto(590, 388, "artifacts/", 12.5, C["tenue"], fuente=MONO, ancla="start"))
    add(_texto(514, 412, "artifact://…-ui-tap.png", 13, C["verde"], fuente=MONO, ancla="start",
               clase=e.ventana([(9.6, 12.3)])))
    add(_texto(514, 436, "un PNG plano no es prueba", 12, C["tenue"], ancla="start"))
    add(f'<g class="{e.ventana([(9.6, 12.3)])}"><rect x="702" y="376" width="30" height="52" rx="6" '
        f'fill="#f8fafc"/><rect x="706" y="382" width="22" height="8" rx="2" fill="#3b82f6"/>'
        '<rect x="706" y="394" width="22" height="5" rx="2" fill="#cbd5e1"/>'
        '<rect x="706" y="402" width="22" height="5" rx="2" fill="#cbd5e1"/></g>')

    # EMULATOR_BUSY: el otro cliente rebota contra el bloqueo.
    onda_choque = e.propio(
        "c", f"0%{{transform:scale(.2);opacity:0}} {_pc(7.52)}{{transform:scale(.2);opacity:0}} "
             f"{_pc(7.56)}{{transform:scale(.3);opacity:.9}} {_pc(8.2)}{{transform:scale(2.4);opacity:0}} "
             "100%{transform:scale(2.4);opacity:0}",
        "transform-box:fill-box;transform-origin:center;opacity:0;",
    )
    add(f'<circle cx="545" cy="250" r="14" fill="none" stroke="{C["rojo"]}" stroke-width="3" class="{onda_choque}"/>')
    add(f'<g class="{e.ventana([(7.6, 9.6)])}">'
        + _texto(262, 416, "EMULATOR_BUSY", 15, C["rojo"], peso=800, fuente=MONO, ancla="start",
                 extra=' filter="url(#brillo)"')
        + _texto(262, 438, "al instante, sin cola", 13, C["tenue"], ancla="start") + "</g>")

    # Cadena hacia el dispositivo.
    add(_cable([(744, 205), (772, 205), (772, 172), (802, 172)], fluye))
    add(_cable([(872, 197), (872, 225)], fluye))
    add(_cable([(872, 275), (872, 303)], fluye))
    add(_cable([(942, 328), (980, 328)], fluye))
    for (cx, cy), titulo, sub, tramos in (
        (APPIUM, "Appium", "127.0.0.1:4723", [(7.15, 7.45)]),
        (UIA2, "UiAutomator2", "pulsa por semántica", [(7.45, 7.75)]),
        (ADB, "ADB", "comandos fijos", [(2.3, 2.6), (3.25, 3.5), (7.75, 8.05)]),
    ):
        add(_cristal(cx - 70, cy - 25, 140, 50, rx=12))
        add(_brillo(cx - 70, cy - 25, 140, 50, C["secundario"] if cx and titulo == "ADB" else C["primario"],
                    e.ventana(tramos), rx=12))
        add(_texto(cx, cy - 3, titulo, 14, C["texto"], peso=700))
        add(_texto(cx, cy + 15, sub, 11.5, C["tenue"]))

    # El móvil.
    add('<rect x="980" y="94" width="190" height="402" rx="32" fill="url(#marco-movil)" '
        'stroke="#ffffff30" stroke-width="1.5"/>')
    add('<rect x="992" y="106" width="166" height="378" rx="22" fill="#f8fafc"/>')
    add('<rect x="1052" y="114" width="46" height="10" rx="5" fill="#0b1020"/>')
    add(_texto(1006, 140, "12:00", 10.5, "#64748b", peso=600, ancla="start"))
    add(_texto(1006, 172, "Apps", 19, "#0f172a", peso=800, ancla="start"))
    apps = (("Calendar", "#3b82f6"), ("Clock", "#f59e0b"), ("Contacts", "#10b981"),
            ("Maps", "#ef4444"), ("Settings", "#64748b"))
    for i, (app, color) in enumerate(apps):
        y = 202 + i * 48
        add(f'<rect x="1000" y="{y}" width="150" height="42" rx="10" fill="#ffffff" stroke="#e2e8f0"/>')
        add(f'<rect x="1009" y="{y + 9}" width="24" height="24" rx="7" fill="{color}"/>')
        add(_texto(1042, y + 26, app, 14, "#0f172a", peso=600, ancla="start"))
    add(f'<rect x="1000" y="202" width="150" height="42" rx="10" fill="{C["primario"]}" '
        f'class="{e.ventana([(8.0, 8.6)], tope=0.35)}"/>')
    for retraso in (0.0, 0.12):
        onda = e.propio(
            "o", f"0%{{transform:scale(.2);opacity:0}} {_pc(8.05 + retraso)}{{transform:scale(.2);opacity:0}} "
                 f"{_pc(8.1 + retraso)}{{transform:scale(.3);opacity:.7}} {_pc(8.75 + retraso)}{{transform:scale(2);opacity:0}} "
                 "100%{transform:scale(2);opacity:0}",
            "transform-box:fill-box;transform-origin:center;opacity:0;",
        )
        add(f'<circle cx="{TOQUE[0]}" cy="{TOQUE[1]}" r="16" fill="none" stroke="{C['onda']}" stroke-width="3" class="{onda}"/>')
    # Pantalla nueva tras pulsar «Calendar».
    add(f'<g class="{e.ventana([(8.6, 12.3)])}">'
        '<rect x="992" y="106" width="166" height="378" rx="22" fill="#f8fafc"/>'
        '<path d="M992 128 a22 22 0 0 1 22 -22 h122 a22 22 0 0 1 22 22 v80 h-166 Z" fill="url(#cabecera-app)"/>'
        '<rect x="1052" y="114" width="46" height="10" rx="5" fill="#0b1020"/>'
        '<rect x="1006" y="146" width="34" height="34" rx="10" fill="#ffffff" fill-opacity=".95"/>'
        '<rect x="1012" y="156" width="22" height="18" rx="3" fill="#3b82f6"/>'
        + _texto(1048, 162, "Calendar", 16, "#ffffff", peso=800, ancla="start")
        + _texto(1048, 178, "App info", 11, "#e0e7ff", ancla="start")
        + "".join(
            f'<rect x="1000" y="{y}" width="150" height="40" rx="10" fill="#ffffff" stroke="#e2e8f0"/>'
            + _texto(1012, y + 25, t, 13, "#0f172a", peso=600, ancla="start")
            for y, t in ((222, "Abrir"), (268, "Notificaciones"), (314, "Permisos"), (360, "Almacenamiento"))
        )
        + "</g>")
    # Lectura del acto 1: un barrido cian recorre la pantalla.
    barrido = e.recorrido([(2.3, 992, 108), (3.0, 992, 452)])
    add(f'<g class="{barrido}"><rect width="166" height="30" fill="url(#barrido)"/>'
        f'<rect y="28" width="166" height="2.5" fill="{C["secundario"]}" filter="url(#brillo)"/></g>')
    # Captura del acto 2: un destello de cámara.
    add('<rect x="992" y="106" width="166" height="378" rx="22" fill="#ffffff" '
        f'class="{e.ventana([(8.85, 8.95)], tope=0.9, rampa=0.12)}"/>')

    # Paquetes con estela.
    add(_paquete(e, [(0.6, *CLIENTE), (1.0, 310, Y_EST), (1.3, 430, Y_EST), (1.6, 550, Y_EST),
                     (1.95, 550, 328), (2.3, *ADB), (2.7, 985, 328)], C["secundario"]))
    add(_paquete(e, [(3.05, 985, 328), (3.35, *ADB), (3.65, 550, 328), (3.85, 550, Y_EST),
                     (4.25, *CLIENTE)], C["verde"]))
    add(_paquete(e, [(5.5, *CLIENTE), (5.9, 310, Y_EST), (6.2, 430, Y_EST), (6.5, 550, Y_EST),
                     (6.8, 682, Y_EST), (7.15, *APPIUM), (7.45, *UIA2), (7.75, *ADB), (8.05, *TOQUE)],
                 C["primario"]))
    add(_paquete(e, [(7.0, 200, 358), (7.55, 545, 250), (8.15, 200, 358)], C["rojo"]))
    png = e.recorrido([(8.95, 1066, 300), (9.6, 716, 402)])
    add(f'<g class="{png}"><g transform="rotate(-10)" filter="url(#brillo)">'
        f'<rect x="-15" y="-19" width="30" height="38" rx="4" fill="{C["verde"]}"/>'
        + _texto(0, 4, "PNG", 9.5, "#06281c", peso=800) + "</g></g>")
    add(_paquete(e, [(9.8, 682, Y_EST), (10.1, 550, Y_EST), (10.4, 430, Y_EST), (10.7, 310, Y_EST),
                     (11.0, *CLIENTE)], C["verde"]))
    add(_paquete(e, [(13.0, *CLIENTE), (13.45, 300, Y_EST)], C["rojo"]))
    add(_paquete(e, [(14.0, 300, Y_EST), (14.6, *CLIENTE)], C["rojo"]))

    # Bocadillos de la conversación.
    bocadillos = [
        ((0.3, 3.9), "→ ui.get_tree", C["secundario"], C["texto"]),
        ((4.1, 4.95), '← actions: [{"text": "Calendar"}, …]', C["verde"], C["texto"]),
        ((5.2, 10.85), '→ ui.tap {"text": "Calendar"}', C["primario"], C["texto"]),
        ((11.0, 12.4), "← ok: true · artifact://…-ui-tap.png", C["verde"], C["texto"]),
        ((12.75, 14.55), '→ ui.tap {"x": 540, "y": 900}', C["primario"], C["texto"]),
        ((14.6, 17.7), "← INVALID_SELECTOR", C["rojo"], C["rojo"]),
    ]
    for tramo, frase, borde, color in bocadillos:
        add(f'<g class="{e.ventana([tramo])}">'
            + f'<rect x="20" y="40" width="430" height="50" rx="14" fill="#0b1020cc" stroke="{borde}" '
              'stroke-width="1.6" filter="url(#brillo)"/>'
            + f'<rect x="20" y="40" width="430" height="50" rx="14" fill="{borde}" fill-opacity=".08"/>'
            + _texto(38, 71, frase, 15.5, color, fuente=MONO, ancla="start", peso=600) + "</g>")

    # Rótulos de abajo: qué está pasando.
    add(_cristal(20, 498, 1160, 86, rx=16))
    rotulos = [
        ((0, 5.0), "1 · Observar", C["secundario"],
         "ui.get_tree lee la pantalla por ADB de solo lectura y la devuelve como selectores listos para usar."),
        ((5.0, 7.45), "2 · Actuar", C["primario"],
         "El selector pasa contrato, guardias y bloqueo; Appium pulsa «Calendar» por semántica, sin coordenadas."),
        ((7.45, 9.6), "2 · Actuar", C["primario"],
         "Mientras tanto, otra llamada recibe EMULATOR_BUSY al instante: el emulador tiene un solo dueño."),
        ((9.6, 12.5), "2 · Actuar", C["primario"],
         "Queda una captura en artifacts/ como prueba, y la respuesta vuelve con su artifact_id."),
        ((12.5, 17.8), "3 · Rechazar", C["rojo"],
         "Unas coordenadas no son un selector: mueren en el contrato y nunca llegan al teléfono."),
    ]
    for tramo, titulo, color, frase in rotulos:
        add(f'<g class="{e.ventana([tramo], rampa=0.25)}">'
            + _texto(44, 532, titulo, 18, color, peso=800, ancla="start")
            + _texto(44, 563, frase, 17, C["texto"], ancla="start") + "</g>")
    for i, (etiqueta, tramo, color) in enumerate((("Observar", (0, 5.0), C["secundario"]),
                                                   ("Actuar", (5.0, 12.5), C["primario"]),
                                                   ("Rechazar", (12.5, 17.8), C["rojo"]))):
        x = 880 + i * 98
        add(f'<rect x="{x}" y="514" width="90" height="26" rx="13" fill="none" stroke="{C["linea"]}"/>')
        add(f'<rect x="{x}" y="514" width="90" height="26" rx="13" fill="{color}" filter="url(#brillo)" '
            f'class="{e.ventana([tramo], rampa=0.25)}"/>')
        add(_texto(x + 45, 532, etiqueta, 13, C["tenue"], peso=600))
        add(_texto(x + 45, 532, etiqueta, 13, "#0b1020", peso=800, clase=e.ventana([tramo], rampa=0.25)))

    defs = f"""<defs>
<linearGradient id="fondo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['fondo1']}"/><stop offset="1" stop-color="{C['fondo2']}"/></linearGradient>
<radialGradient id="halo-1"><stop offset="0" stop-color="{C['halo1']}" stop-opacity=".28"/><stop offset="1" stop-color="{C['halo1']}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo-2"><stop offset="0" stop-color="{C['halo2']}" stop-opacity=".22"/><stop offset="1" stop-color="{C['halo2']}" stop-opacity="0"/></radialGradient>
<pattern id="puntos" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#ffffff" fill-opacity=".07"/></pattern>
<linearGradient id="degradado-titulo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C['primario']}"/><stop offset="1" stop-color="{C['secundario']}"/></linearGradient>
<linearGradient id="degradado-marco" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['primario']}"/><stop offset=".6" stop-color="{C['medio']}" stop-opacity=".5"/><stop offset="1" stop-color="{C['secundario']}"/></linearGradient>
<linearGradient id="marco-movil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#334155"/><stop offset="1" stop-color="#0b1020"/></linearGradient>
<linearGradient id="cabecera-app" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['primario']}"/><stop offset="1" stop-color="{C['secundario']}"/></linearGradient>
<linearGradient id="barrido" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C['secundario']}" stop-opacity="0"/><stop offset="1" stop-color="{C['secundario']}" stop-opacity=".35"/></linearGradient>
<filter id="brillo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""
    estilo = "\n".join(e.css)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" width="1200" height="600" '
        'role="img" aria-labelledby="titulo descripcion">\n'
        '<title id="titulo">Android MCP Harness: una llamada de principio a fin</title>\n'
        '<desc id="descripcion">Un cliente MCP observa la pantalla por ADB de solo lectura, pulsa '
        '«Calendar» por semántica a través de contratos, guardias, bloqueo, ejecutor, Appium, '
        'UiAutomator2 y ADB, deja una captura como evidencia, otro cliente recibe EMULATOR_BUSY, '
        'y unas coordenadas son rechazadas por el contrato con INVALID_SELECTOR.</desc>\n'
        f"{defs}\n<style>\n{estilo}\n</style>\n" + "\n".join(capas) + "\n</svg>\n"
    )


def main(argv: list[str]) -> int:
    svg = dibujar()
    if "--comprobar" in argv:
        if not SALIDA.is_file() or SALIDA.read_text(encoding="utf-8") != svg:
            print(f"{SALIDA.name} está desactualizado. Ejecuta python scripts/animacion_readme.py")
            return 1
        return 0
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{SALIDA.relative_to(ROOT).as_posix()}  {len(svg.encode()) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
