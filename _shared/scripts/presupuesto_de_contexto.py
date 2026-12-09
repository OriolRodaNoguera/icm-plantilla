"""Presupuesto de contexto: cuenta las palabras de los archivos de fábrica.

Mide cada archivo de fábrica contra el tope de su clase, la carga de cada etapa
(su contrato más las `references/`, `_config/` y `_shared/` que cita su tabla
de Entradas; de las alternativas que separa « o » en una celda, el grupo más
pesado) y la cadena de entrada de cada pipeline, y lo compara con
`_shared/presupuesto-de-contexto.md`. Los topes y las excepciones vigentes se
leen de ese archivo en cada ejecución, por la frase que los dice; si no la
encuentra, o la encuentra con dos cifras distintas, se para y dice qué buscó.

La clase de cada archivo sale de su ruta (`CLASES`, la primera que casa gana).
Un `.md` sin clase es error: una carpeta nueva se declara al nacer.

Errores: archivo, carga o cadena sobre tope sin excepción; archivo que pasa de
su tope temporal; excepción caducada (ya cabe); excepción cuya iniciativa no
existe en `_desarrollo/` (salvo `aceptada`); más excepciones de las permitidas; entrada citada que
no existe o que no es una ruta a un `.md`; contrato sin tabla de Entradas
legible; `.md` sin clase. Un error de carga o de cadena nombra también los
archivos que la suman, y uno de excepción, el presupuesto: así `--solo` sobre
un archivo citado o sobre el presupuesto los ve.

Avisos: frase de 8 palabras repetida entre dos archivos de fábrica, fuera de
tablas, bloques de código y encabezados (el índice de un pipeline repite a
propósito el título de cada contrato); la sección `##` más gorda de una
referencia, `_config/` o compartido sobre tope; excepción cuyo archivo ya bajó
de su tope temporal.

Sale un informe legible y una última línea `RESULT: {json}`. Código 0 sin
errores, 1 con errores, 2 si no puede leer el presupuesto o la ruta de --solo.

Uso:
    presupuesto_de_contexto.py [--raiz <dir>] [--presupuesto <md>] [--solo <ruta o carpeta>]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from itertools import chain, combinations, product
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PRESUPUESTO = Path("_shared/presupuesto-de-contexto.md")
ACEPTADA = "aceptada"  # «quién la quita» de una excepción que se queda
ALTERNATIVA = " o "  # en una celda «Ubicación», separa grupos de los que una ejecución carga uno
PODADAS = {".git", ".venv", "node_modules", "__pycache__"}

# La primera que casa gana. `*` es un segmento, `**` cualquier profundidad.
CLASES = [
    ("fuera", "README.md"),
    ("fuera", "_shared/aprendizajes.md"),
    ("fuera", "_shared/business-brief.md"),
    ("fuera", ".claude/**"),
    ("fuera", "_desarrollo/**"),
    ("fuera", "_shared/_templates/**"),
    ("fuera", "_shared/credentials/**"),
    ("fuera", "**/output/**"),
    ("fuera", "**/fixtures/**"),
    ("externo", "_shared/estilo-oriol.md"),
    ("externo", "_shared/copywriting-oriol.md"),
    ("entrada", "AGENTS.md"),
    ("entrada", "CLAUDE.md"),
    ("entrada", "GEMINI.md"),
    ("routing", "CONTEXT.md"),
    ("routing", "*/CONTEXT.md"),
    ("routing", "*/_shared/CONTEXT.md"),
    ("routing", "*/pipelines/CONTEXT.md"),
    ("routing", "*/pipelines/*/CONTEXT.md"),
    ("contrato", "*/pipelines/*/stages/*/CONTEXT.md"),
    ("referencia", "*/pipelines/*/stages/*/references/*.md"),
    ("config", "*/pipelines/*/_config/*.md"),
    ("compartido", "_shared/*.md"),
    ("compartido", "_shared/external-systems/*.md"),
    ("compartido", "*/_shared/*.md"),
]
CON_TOPE = ("entrada", "routing", "contrato", "referencia", "config", "compartido")
SE_REPITEN = {"contrato", "referencia", "config"}  # uno de los dos; así routing–routing y CLAUDE–GEMINI no avisan
N_GRAMA = 8


def _patron_de(glob: str) -> re.Pattern:
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]+", i + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + r"\Z")


_CLASES_RE = [(c, _patron_de(g)) for c, g in CLASES]


def clase_de(ruta: str) -> str | None:
    return next((c for c, p in _CLASES_RE if p.match(ruta)), None)


# ---------------------------------------------------------------- el presupuesto

class PresupuestoError(ValueError):
    """El presupuesto no dice algo que el script necesita, con la frase buscada."""


_CIFRA = r"(\d{1,3}(?:\.\d{3})*|\d+)"


def _fila_de(clase: str) -> tuple[str, str]:
    return (rf"^\|\s*`?{clase}`?\s*\|[^\n]*?hasta {_CIFRA} palabras",
            f"la fila «{clase}» de «Presupuesto por clase» con «hasta N palabras»")


TOPES = {c: _fila_de(c) for c in CON_TOPE} | {
    "carga": (rf"La carga de una etapa cabe en {_CIFRA} palabras", "«La carga de una etapa cabe en N palabras»"),
    "cadena": (rf"La cadena de entrada cabe en {_CIFRA} palabras", "«La cadena de entrada cabe en N palabras»"),
    "excepciones": (rf"Como mucho {_CIFRA} excepciones vigentes", "«Como mucho N excepciones vigentes»"),
}


@dataclass
class Excepcion:
    ruta: str
    tipo: str  # archivo, carga o cadena
    tope: int
    iniciativa: str


@dataclass
class Presupuesto:
    topes: dict[str, int]
    excepciones: list[Excepcion]


def _entero(s: str) -> int:
    return int(s.replace(".", ""))


def _seccion(texto: str, titulo: str) -> str | None:
    m = re.search(rf"^## {re.escape(titulo)}[^\n]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else None


def leer_excepciones(texto: str, path: Path) -> list[Excepcion]:
    seccion = _seccion(texto, "Excepciones vigentes")
    if seccion is None:
        raise PresupuestoError(f"no se encuentra la sección «## Excepciones vigentes» en {path}")
    out, vistas = [], set()
    for linea in seccion.splitlines():
        if not linea.lstrip().startswith("|") or re.match(r"^\s*\|[\s:|-]+\|\s*$", linea):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if celdas[0].lower() == "ruta":
            continue
        m_ruta = re.fullmatch(r"`([^`]+)`(?:\s*\((carga|cadena)\))?", celdas[0])
        m_tope = re.fullmatch(_CIFRA, celdas[1]) if len(celdas) == 3 else None
        m_ini = re.fullmatch(r"`([\w-]+)`", celdas[2]) if len(celdas) == 3 else None
        if not (m_ruta and m_tope and m_ini):
            raise PresupuestoError(f"fila de «Excepciones vigentes» que no se entiende: «{linea.strip()}». "
                                   "Forma: | `ruta` [(carga) o (cadena)] | cifra | `iniciativa` |")
        e = Excepcion(m_ruta.group(1), m_ruta.group(2) or "archivo", _entero(m_tope.group(1)), m_ini.group(1))
        if (e.ruta, e.tipo) in vistas:
            raise PresupuestoError(f"dos filas de «Excepciones vigentes» para {e.ruta} ({e.tipo}) en {path}")
        vistas.add((e.ruta, e.tipo))
        out.append(e)
    return out


def leer_presupuesto(path: Path) -> Presupuesto:
    if not path.is_file():
        raise PresupuestoError(f"no se encuentra el presupuesto: se buscó {path}")
    texto = path.read_text(encoding="utf-8")
    topes = {}
    for clave, (patron, dicho) in TOPES.items():
        cifras = {_entero(c) for c in re.findall(patron, texto, re.M)}
        if not cifras:
            raise PresupuestoError(f"el presupuesto no dice el tope de {clave}: se buscó {dicho} en {path}")
        if len(cifras) > 1:
            raise PresupuestoError(f"el presupuesto da cifras distintas para el tope de {clave} "
                                   f"({', '.join(map(str, sorted(cifras)))}): se buscó {dicho} en {path}")
        topes[clave] = cifras.pop()
    return Presupuesto(topes, leer_excepciones(texto, path))


# ---------------------------------------------------------------- medir

def palabras(texto: str) -> int:
    return len(texto.split())


def leer(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def archivos_md(raiz: Path) -> list[str]:
    out = []
    for d, dirs, files in os.walk(raiz):
        dirs[:] = sorted(x for x in dirs if x not in PODADAS)
        out += [Path(d, f).relative_to(raiz).as_posix() for f in files if f.lower().endswith(".md")]
    return sorted(out)


_RUTA_RE = re.compile(r"(?:\.\./)*[\w.-]+(?:/[\w.-]+)*\.md\b", re.I)
_CARPETAS = {"references", "_config", "_shared"}
_MENCION_RE = re.compile(r"[^\s`|()]*(?:references|_config|_shared)/[^\s`|()]*")
_ALTERNATIVA_RE = re.compile(rf"\s+{re.escape(ALTERNATIVA.strip())}\s+")


def entradas_de(contrato: Path, raiz: Path) -> tuple[list[list[str]] | None, list[str], list[str]]:
    """Las `references/`, `_config/` y `_shared/` que cita la columna
    «Ubicación» de `## Entradas`, resueltas desde la carpeta del contrato.
    Una celda con « o » da alternativas, de las que una ejecución carga una;
    una celda o una alternativa que apunta a `output/` no cuenta. Devuelve
    (grupos: lo que puede cargar una ejecución, existentes y sin repetir, uno
    por conjunto distinto; citadas que no existen, en cualquier grupo; citas
    que no son una ruta a un `.md` de esas carpetas y no se pueden medir), como
    rutas desde la raíz; sin tabla con columna «Ubicación», (None, [], [])."""
    seccion = _seccion(leer(contrato), "Entradas") or ""
    filas = [[c.strip() for c in l.strip().strip("|").split("|")]
             for l in seccion.splitlines() if l.lstrip().startswith("|")]
    col = next((i for i, c in enumerate(filas[0]) if c.lower() == "ubicación"), None) if filas else None
    if col is None:
        return None, [], []
    por_fila, faltan, sueltas = [], [], []
    for celdas in filas[1:]:
        if col >= len(celdas):
            continue
        alternativas = []
        for celda in _ALTERNATIVA_RE.split(celdas[col]):
            hay = []
            if "output/" in celda:
                alternativas.append(hay)
                continue
            citas = _RUTA_RE.findall(celda)
            for m in _MENCION_RE.findall(celda):
                m = m.rstrip(".,;:")
                if not any(m.endswith(c) or c.endswith(m) for c in citas) and not re.search(r"\.(?!md$)\w+$", m, re.I):
                    sueltas.append(m)
            for cita in citas:
                if not _CARPETAS & set(cita.split("/")):
                    sueltas.append(cita)
                    continue
                destino = (contrato.parent / cita).resolve()
                try:
                    rel = destino.relative_to(raiz.resolve()).as_posix()
                except ValueError:
                    faltan.append(cita)
                    continue
                (hay if destino.is_file() else faltan).append(rel if destino.is_file() else cita)
            alternativas.append(hay)
        por_fila.append(alternativas)
    grupos = {}
    for c in product(*por_fila):
        g = list(dict.fromkeys(chain.from_iterable(c)))
        grupos.setdefault(frozenset(g), g)
    return list(grupos.values()), list(dict.fromkeys(faltan)), list(dict.fromkeys(sueltas))


@dataclass
class Fallo:
    rutas: tuple[str, ...]
    regla: str
    detalle: str

    def __str__(self) -> str:
        return f"{self.rutas[0]}: {self.regla}: {self.detalle}"


@dataclass
class Informe:
    presupuesto: Presupuesto
    clases: dict[str, str] = field(default_factory=dict)      # ruta → clase (sin «fuera»)
    palabras: dict[str, int] = field(default_factory=dict)
    cargas: dict[str, int] = field(default_factory=dict)      # contrato → palabras
    cadenas: dict[str, int] = field(default_factory=dict)     # CONTEXT.md del pipeline → palabras
    partes: dict[tuple[str, str], list[str]] = field(default_factory=dict)  # (ruta, carga|cadena) → lo que suma
    alternativas: dict[str, list[list[str]]] = field(default_factory=dict)  # contrato con alternativas → sus grupos
    errores: list[Fallo] = field(default_factory=list)
    avisos: list[Fallo] = field(default_factory=list)

    def error(self, rutas, regla: str, detalle: str) -> None:
        self.errores.append(Fallo(tuple([rutas] if isinstance(rutas, str) else rutas), regla, detalle))

    def aviso(self, rutas, regla: str, detalle: str) -> None:
        self.avisos.append(Fallo(tuple([rutas] if isinstance(rutas, str) else rutas), regla, detalle))

    def sobre_tope(self) -> list[str]:
        t = self.presupuesto.topes
        return [r for r, c in self.clases.items() if c in CON_TOPE and self.palabras[r] > t[c]]

    def filtrado(self, dentro) -> "Informe":
        inf = Informe(self.presupuesto)
        inf.clases = {r: c for r, c in self.clases.items() if dentro(r)}
        inf.palabras = {r: self.palabras[r] for r in inf.clases}
        suma = lambda r, tipo: dentro(r) or any(map(dentro, self.partes.get((r, tipo), []))) or (
            tipo == "carga" and any(map(dentro, chain.from_iterable(self.alternativas.get(r, [])))))
        inf.cargas = {r: v for r, v in self.cargas.items() if suma(r, "carga")}
        inf.cadenas = {r: v for r, v in self.cadenas.items() if suma(r, "cadena")}
        inf.partes = self.partes
        inf.alternativas = {r: v for r, v in self.alternativas.items() if r in inf.cargas}
        inf.errores = [f for f in self.errores if any(map(dentro, f.rutas))]
        inf.avisos = [f for f in self.avisos if any(map(dentro, f.rutas))]
        return inf

    def resultado(self) -> dict:
        ex = self.presupuesto.excepciones
        caducadas = sorted({f.rutas[0] for f in self.errores if f.regla == "excepción caducada"})
        return {"ok": not self.errores, "errores": len(self.errores), "avisos": len(self.avisos),
                "archivos": len(self.clases), "palabras": sum(self.palabras.values()),
                "sobre_tope": self.sobre_tope(),
                "excepciones": {"vigentes": len(ex), "tope": self.presupuesto.topes["excepciones"],
                                "caducadas": caducadas},
                "cargas": self.cargas, "grupo_mas_pesado": {r: self.partes[(r, "carga")] for r in self.alternativas},
                "cadena_entrada": self.cadenas}


def _tokens(linea: str) -> list[str]:
    return [t for t in (w.strip(".,;:!?¿¡()[]«»\"'`*_").lower() for w in linea.split()) if t]


def repetidas(inf: Informe, textos: dict[str, str]) -> None:
    visto: dict[tuple, set] = {}
    for ruta, texto in textos.items():
        codigo = False
        for n, linea in enumerate(texto.splitlines(), 1):
            if linea.lstrip().startswith("```"):
                codigo = not codigo
                continue
            if codigo or linea.lstrip().startswith(("|", "#")):
                continue
            t = _tokens(linea)
            for i in range(len(t) - N_GRAMA + 1):
                visto.setdefault(tuple(t[i:i + N_GRAMA]), set()).add((ruta, n))
    pares: dict[tuple[str, str], set] = {}
    for sitios in visto.values():
        if len({r for r, _ in sitios}) < 2:
            continue
        for (ra, la), (rb, lb) in combinations(sorted(sitios), 2):
            if ra != rb and {inf.clases[ra], inf.clases[rb]} & SE_REPITEN:
                pares.setdefault((ra, rb), set()).add((la, lb))
    for (ra, rb), lineas in sorted(pares.items()):
        muestra = ", ".join(f"{la}↔{lb}" for la, lb in sorted(lineas)[:6])
        inf.aviso((ra, rb), "frase repetida",
                  f"{len(lineas)} línea{'s' if len(lineas) > 1 else ''} con una frase de {N_GRAMA}+ palabras "
                  f"igual en {rb} (líneas {muestra}"
                  f"{', …' if len(lineas) > 6 else ''})")


def seccion_gorda(inf: Informe, ruta: str, texto: str) -> None:
    trozos = re.split(r"^(?=## )", texto, flags=re.M)
    secciones = [(t.splitlines()[0].lstrip("# ").strip(), palabras(t)) for t in trozos if t.startswith("## ")]
    if secciones:
        nombre, n = max(secciones, key=lambda s: s[1])
        inf.aviso(ruta, "sección gorda", f"«{nombre}» tiene {n} de sus {inf.palabras[ruta]} palabras")


def medir(raiz: Path = RAIZ, presupuesto: Path | None = None) -> Informe:
    """Lanza `PresupuestoError` si el presupuesto no dice lo que el script necesita."""
    raiz = Path(raiz)
    p = leer_presupuesto(presupuesto if presupuesto else raiz / PRESUPUESTO)
    t = p.topes
    inf = Informe(p)
    textos = {}
    for ruta in archivos_md(raiz):
        c = clase_de(ruta)
        if c is None:
            inf.error(ruta, "sin clase",
                      "ningún patrón de CLASES casa con esta ruta: o sigue la estructura de un departamento "
                      "(CONTEXT.md, stages/*/references/, _config/, _shared/), o se declara «externo» o «fuera» "
                      "en _shared/presupuesto-de-contexto.md y en CLASES de presupuesto_de_contexto.py")
            continue
        if c == "fuera":
            continue
        textos[ruta] = leer(raiz / ruta)
        inf.clases[ruta], inf.palabras[ruta] = c, palabras(textos[ruta])

    for ruta, c in inf.clases.items():
        if c != "contrato":
            continue
        grupos, faltan, sueltas = entradas_de(raiz / ruta, raiz)
        if grupos is None:
            inf.error(ruta, "sin tabla de Entradas",
                      "no hay «## Entradas» con una tabla cuya cabecera tenga la columna «Ubicación»: "
                      "su carga no se puede medir")
            grupos = [[]]
        for cita in faltan:
            inf.error(ruta, "entrada que no existe", f"la tabla de Entradas cita {cita} y no está")
        for cita in sueltas:
            inf.error(ruta, "entrada que no se puede medir",
                      f"la tabla de Entradas cita «{cita}», que no es una ruta a un .md de references/, _config/ "
                      "o _shared/: se cita cada archivo por su ruta relativa")
        peso = lambda g: sum(inf.palabras[r] if r in inf.palabras else palabras(leer(raiz / r)) for r in g)
        hay = max(grupos, key=peso)
        if len(grupos) > 1:
            inf.alternativas[ruta] = grupos
        inf.partes[(ruta, "carga")] = hay
        inf.cargas[ruta] = inf.palabras[ruta] + peso(hay)

    for ruta in inf.clases:
        m = re.fullmatch(r"([^/]+)/pipelines/[^/]+/CONTEXT\.md", ruta)
        if not m:
            continue
        cadena = ["AGENTS.md", "CONTEXT.md", f"{m.group(1)}/CONTEXT.md", f"{m.group(1)}/pipelines/CONTEXT.md", ruta]
        for r in cadena:
            if r not in inf.palabras:
                inf.aviso(ruta, "cadena de entrada incompleta", f"no se encuentra {r}")
        inf.partes[(ruta, "cadena")] = cadena
        inf.cadenas[ruta] = sum(inf.palabras.get(r, 0) for r in cadena)

    medidas = {"archivo": inf.palabras, "carga": inf.cargas, "cadena": inf.cadenas}
    tope_de = {"archivo": lambda r: t.get(inf.clases.get(r, ""), None), "carga": lambda r: t["carga"],
               "cadena": lambda r: t["cadena"]}
    pres = PRESUPUESTO.as_posix()
    rutas = lambda r, tipo: (r, *inf.partes.get((r, tipo), []))
    que_mide = {"archivo": "un archivo de fábrica con tope", "carga": "la carga de un contrato",
                "cadena": "la cadena de entrada del CONTEXT.md de un pipeline"}
    cubiertas = set()
    for e in p.excepciones:
        cubiertas.add((e.ruta, e.tipo))
        valor, tope = medidas[e.tipo].get(e.ruta), tope_de[e.tipo](e.ruta)
        que = "" if e.tipo == "archivo" else f"la {e.tipo} de "
        donde = (*rutas(e.ruta, e.tipo), pres)
        if e.iniciativa != ACEPTADA and not (raiz / "_desarrollo" / e.iniciativa).is_dir():
            inf.error(donde, "excepción sin iniciativa",
                      f"«quién la quita» dice {e.iniciativa} y no existe _desarrollo/{e.iniciativa}/")
        if valor is None or tope is None:
            inf.error(donde, "excepción sin medida",
                      f"la fila ({e.tipo}) pide medir {que_mide[e.tipo]} y {e.ruta} no lo es")
        elif valor <= tope:
            inf.error(donde, "excepción caducada",
                      f"{que}{e.ruta} ya cabe ({valor} de {tope} palabras): quita su fila de «Excepciones vigentes» "
                      "y baja «Como mucho N»")
        elif valor > e.tope:
            inf.error(donde, "sobre su tope temporal",
                      f"{que}{e.ruta} tiene {valor} palabras y su excepción permite {e.tope}: la excepción no deja crecer")
        elif valor < e.tope:
            inf.aviso(donde, "tope temporal alto",
                      f"{que}{e.ruta} bajó a {valor} palabras; baja su tope temporal de {e.tope} a {valor}")
    if len(p.excepciones) > t["excepciones"]:
        inf.error(pres, "demasiadas excepciones",
                  f"{len(p.excepciones)} filas en «Excepciones vigentes» y el tope es {t['excepciones']}")

    for tipo, medida in medidas.items():
        for ruta, valor in medida.items():
            tope = tope_de[tipo](ruta)
            if tope is not None and valor > tope and (ruta, tipo) not in cubiertas:
                que = {"archivo": f"clase {inf.clases[ruta]}", "carga": "carga de la etapa",
                       "cadena": "cadena de entrada"}[tipo]
                inf.error(rutas(ruta, tipo), "sobre tope", f"{que}: {valor} palabras y el tope es {tope}")

    for ruta in inf.sobre_tope():
        if inf.clases[ruta] in ("referencia", "config", "compartido"):
            seccion_gorda(inf, ruta, textos[ruta])
    repetidas(inf, textos)
    return inf


# ---------------------------------------------------------------- salida

def render(inf: Informe, que: str) -> str:
    t = inf.presupuesto.topes
    L = [f"# Presupuesto de contexto — {que}", "",
         f"{len(inf.errores)} errores, {len(inf.avisos)} avisos. {len(inf.clases)} archivos de fábrica, "
         f"{sum(inf.palabras.values())} palabras. {len(inf.presupuesto.excepciones)} excepciones vigentes "
         f"de {t['excepciones']}.", ""]
    L += ["## Errores", ""] + ([f"- {f}" for f in inf.errores] or ["Ninguno."])
    L += ["", "## Avisos", ""] + ([f"- {f}" for f in inf.avisos] or ["Ninguno."])
    L += ["", "## Sobre tope", ""] + ([f"- {r} ({inf.clases[r]}): {inf.palabras[r]} de {t[inf.clases[r]]}"
                                       for r in inf.sobre_tope()] or ["Ninguno."])
    grupo = lambda r: (f" (el más pesado de {len(inf.alternativas[r])} grupos: "
                       f"{', '.join(inf.partes[(r, 'carga')])})" if r in inf.alternativas else "")
    L += ["", f"## Carga por etapa (tope {t['carga']})", ""] + (
        [f"- {r}: {v}{grupo(r)}{'  ← sobre tope' if v > t['carga'] else ''}" for r, v in inf.cargas.items()]
        or ["Ninguna."])
    L += ["", f"## Cadena de entrada (tope {t['cadena']})", ""] + (
        [f"- {r}: {v}" for r, v in inf.cadenas.items()] or ["Ninguna."])
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--raiz", default=str(RAIZ), help="raíz del repo; por defecto, la de este script")
    ap.add_argument("--presupuesto", help="presupuesto del que se leen los topes; por defecto, el del espacio")
    ap.add_argument("--solo", help="ruta o carpeta, desde la raíz: solo se informa de lo que hay dentro")
    args = ap.parse_args()
    raiz = Path(args.raiz).resolve()
    solo = None
    if args.solo:
        solo = Path(args.solo)
        solo = (solo if solo.is_absolute() else raiz / solo).resolve()
        if not solo.exists() or not solo.is_relative_to(raiz):
            error = f"no se encuentra {solo}" if not solo.exists() else f"{solo} está fuera de {raiz}"
            print(f"--solo: {error}", file=sys.stderr)
            print(f"RESULT: {json.dumps({'ok': False, 'error': error}, ensure_ascii=False)}")
            return 2
    try:
        inf = medir(raiz, Path(args.presupuesto) if args.presupuesto else None)
    except PresupuestoError as e:
        print(f"no se puede medir: {e}", file=sys.stderr)
        print(f"RESULT: {json.dumps({'ok': False, 'error': str(e)}, ensure_ascii=False)}")
        return 2
    que = "todo el espacio"
    if solo:
        base = solo.relative_to(raiz).as_posix()
        base = "" if base == "." else base
        que = base or que
        if base and solo.is_file() and clase_de(base) == "fuera":
            print(f"{base} está fuera del presupuesto: no se mide.")
        inf = inf.filtrado(lambda r: not base or r == base or r.startswith(base.rstrip("/") + "/"))
    print(render(inf, que))
    print(f"RESULT: {json.dumps(inf.resultado(), ensure_ascii=False)}")
    return 1 if inf.errores else 0


if __name__ == "__main__":
    sys.exit(main())
