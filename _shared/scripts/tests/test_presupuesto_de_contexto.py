"""Tests de `presupuesto_de_contexto.py`. Sin modelos ni red.

Tres tipos: que el repo real pasa con las excepciones vigentes, que cada tope
sale de `_shared/presupuesto-de-contexto.md` (y cambia con él), y un caso de
comportamiento por cada regla, sobre un repo sintético en un directorio
temporal con el presupuesto real y las cifras cambiadas a pequeñas.
"""
import itertools
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent
REPO = TESTS.parents[2]
VENV_PY = REPO / ".venv" / "bin" / "python3"
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable
sys.path.insert(0, str(SCRIPTS))

import presupuesto_de_contexto as P  # noqa: E402

PRES_HOY = (REPO / P.PRESUPUESTO).read_text(encoding="utf-8")
PEQUENOS = {"entrada": 50, "routing": 40, "contrato": 60, "referencia": 100, "config": 100,
            "compartido": 100, "carga": 250, "cadena": 200, "excepciones": 0}
_n = itertools.count()


def texto(n):
    """n palabras que no se repiten entre llamadas, en líneas de diez."""
    ws = [f"w{next(_n)}" for _ in range(n)]
    return "\n".join(" ".join(ws[i:i + 10]) for i in range(0, n, 10)) + "\n"


def _cifra(v):
    return f"{v:,}".replace(",", ".")


def con_tope(txt, clave, valor):
    """El presupuesto con la cifra de un tope cambiada en todas las frases que la dicen."""
    patron, _ = P.TOPES[clave]
    return re.sub(patron, lambda m: m.group(0)[:m.start(1) - m.start(0)] + _cifra(valor)
                  + m.group(0)[m.end(1) - m.start(0):], txt, flags=re.M)


def con_excepciones(txt, filas):
    cabeza = txt[:txt.index("| Ruta | Tope temporal | Quién la quita |")]
    tabla = ["| Ruta | Tope temporal | Quién la quita |", "|---|---|---|"]
    tabla += [f"| `{r}`{f' ({t})' if t != 'archivo' else ''} | {_cifra(v)} | `{i}` |" for r, t, v, i in filas]
    return cabeza + "\n".join(tabla) + "\n"


def presupuesto(tmp, filas=(), n=None, **topes):
    txt = PRES_HOY
    for clave, v in (PEQUENOS | {"excepciones": len(filas) if n is None else n} | topes).items():
        txt = con_tope(txt, clave, v)
    p = Path(tmp) / "presupuesto.md"
    p.write_text(con_excepciones(txt, filas), encoding="utf-8")
    return p


CONTRATO = "dep/pipelines/p/stages/01_a/CONTEXT.md"
REF = "dep/pipelines/p/stages/01_a/references/r.md"
CONFIG = "dep/pipelines/p/_config/c.md"
ENTRADAS = """# 01_a

## Entradas
| Fuente | Ubicación | Alcance | Para qué |
|---|---|---|---|
| De esta ejecución | ../00_b/output/<slug>/x.md | completo | lo que se procesa |
| Referencia | references/r.md | completo | cómo |
| Referencia | ../../_config/c.md | una sección | cuánto |

## Proceso
"""


def fabrica(tmp, **archivos):
    """Un repo mínimo que cabe en los topes pequeños, más `archivos` (ruta → texto, None borra)."""
    base = {
        "AGENTS.md": texto(20), "CONTEXT.md": texto(10), "dep/CONTEXT.md": texto(10),
        "dep/pipelines/CONTEXT.md": texto(10), "dep/pipelines/p/CONTEXT.md": texto(10),
        CONTRATO: ENTRADAS + texto(10), REF: texto(20), CONFIG: texto(20),
        "_shared/roles.md": texto(20), "_desarrollo/ini/plan.md": texto(5),
    } | archivos
    raiz = Path(tmp) / "repo"
    for ruta, contenido in base.items():
        if contenido is not None:
            (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
            (raiz / ruta).write_text(contenido, encoding="utf-8")
    return raiz


def medir(raiz, pres):
    return P.medir(raiz, pres)


def reglas(fallos, ruta=None):
    return {f.regla for f in fallos if ruta is None or ruta in f.rutas}


class Tmp(unittest.TestCase):
    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.tmp = self._d.name

    def tearDown(self):
        self._d.cleanup()


class TestElRepoRealPasa(unittest.TestCase):
    def test_el_repo_pasa_con_las_excepciones_vigentes(self):
        inf = P.medir(REPO)
        self.assertEqual([str(f) for f in inf.errores], [],
                         "un archivo de fábrica no cabe en _shared/presupuesto-de-contexto.md: "
                         "se recorta con su regla de corte o, si ya cabe, se quita su excepción")

    def test_externo_y_fuera_dicen_lo_mismo_en_el_script_y_en_el_md(self):
        for clase, etiqueta in (("externo", "Externo"), ("fuera", "Fuera")):
            parrafo = re.search(rf"^\*\*{etiqueta}\*\*[^\n]*", PRES_HOY, re.M).group(0)
            del_md = set(re.findall(r"`([^`]+)`", parrafo))
            del_script = {g for c, g in P.CLASES if c == clase}
            self.assertEqual(del_md, del_script, clase)


class TestElMdEsLaFuente(Tmp):
    def _casos(self):
        """Por cada tope: el repo que lo pone a prueba y la ruta de la que se mide."""
        return {
            "entrada": ({"AGENTS.md": texto(45)}, "AGENTS.md", "palabras"),
            "routing": ({"dep/CONTEXT.md": texto(35)}, "dep/CONTEXT.md", "palabras"),
            "contrato": ({CONTRATO: ENTRADAS + texto(20)}, CONTRATO, "palabras"),
            "referencia": ({REF: texto(90)}, REF, "palabras"),
            "config": ({CONFIG: texto(90)}, CONFIG, "palabras"),
            "compartido": ({"_shared/roles.md": texto(90)}, "_shared/roles.md", "palabras"),
            "carga": ({REF: texto(90), CONFIG: texto(90)}, CONTRATO, "cargas"),
            "cadena": ({"AGENTS.md": texto(45), "CONTEXT.md": texto(35), "dep/CONTEXT.md": texto(35)},
                       "dep/pipelines/p/CONTEXT.md", "cadenas"),
            "excepciones": ({"AGENTS.md": texto(60)}, None, None),
        }

    def test_cada_tope_mueve_su_comprobacion(self):
        casos = self._casos()
        self.assertEqual(set(casos), set(P.TOPES))
        for clave, (archivos, ruta, medida) in casos.items():
            with self.subTest(clave):
                raiz = fabrica(Path(self.tmp) / clave, **archivos)
                if clave == "excepciones":
                    filas = [("AGENTS.md", "archivo", 60, "ini")]
                    self.assertFalse(medir(raiz, presupuesto(self.tmp, filas, n=1)).errores)
                    self.assertIn("demasiadas excepciones", reglas(medir(raiz, presupuesto(self.tmp, filas, n=0)).errores))
                    continue
                v = getattr(medir(raiz, presupuesto(self.tmp, **{clave: 10_000})), medida)[ruta]
                self.assertFalse(medir(raiz, presupuesto(self.tmp, **{clave: v})).errores, clave)
                self.assertIn("sobre tope", reglas(medir(raiz, presupuesto(self.tmp, **{clave: v - 1})).errores, ruta))

    def test_sin_tope_se_para(self):
        raiz = fabrica(self.tmp)
        for clave, (patron, dicho) in P.TOPES.items():
            with self.subTest(clave):
                p = presupuesto(self.tmp)
                p.write_text(re.sub(patron, "", p.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
                with self.assertRaisesRegex(P.PresupuestoError, re.escape(dicho)):
                    medir(raiz, p)
        r = subprocess.run([PY, str(SCRIPTS / "presupuesto_de_contexto.py"), "--raiz", str(raiz),
                            "--presupuesto", str(p)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn('"ok": false', r.stdout)

    def test_dos_cifras_distintas_se_para(self):
        p = presupuesto(self.tmp)
        p.write_text(p.read_text(encoding="utf-8") + "\nLa carga de una etapa cabe en 999 palabras.\n", encoding="utf-8")
        with self.assertRaisesRegex(P.PresupuestoError, "cifras distintas"):
            medir(fabrica(self.tmp), p)

    def test_bajar_un_tope_en_una_copia_del_real_falla_nombrando_el_archivo(self):
        p = Path(self.tmp) / "real.md"
        p.write_text(con_tope(PRES_HOY, "routing", 100), encoding="utf-8")
        errores = P.medir(REPO, p).errores
        self.assertIn("_shared/CONTEXT.md", {f.rutas[0] for f in errores if f.regla == "sobre tope"})


class TestExcepciones(Tmp):
    def setUp(self):
        super().setUp()
        self.raiz = fabrica(self.tmp, **{"AGENTS.md": texto(70)})

    def errores(self, filas, **kw):
        return medir(self.raiz, presupuesto(self.tmp, filas, **kw)).errores

    def test_la_excepcion_cubre(self):
        self.assertEqual(self.errores([("AGENTS.md", "archivo", 70, "ini")]), [])

    def test_borrarla_falla(self):
        self.assertIn("sobre tope", reglas(self.errores([]), "AGENTS.md"))

    def test_crecer_falla(self):
        self.assertIn("sobre su tope temporal", reglas(self.errores([("AGENTS.md", "archivo", 69, "ini")]), "AGENTS.md"))

    def test_caducada_falla(self):
        filas = [("AGENTS.md", "archivo", 70, "ini"), ("CONTEXT.md", "archivo", 10, "ini")]
        self.assertEqual(reglas(self.errores(filas)), {"excepción caducada"})

    def test_sin_iniciativa_falla(self):
        self.assertIn("excepción sin iniciativa", reglas(self.errores([("AGENTS.md", "archivo", 70, "no-existe")])))

    def test_aceptada_no_pide_iniciativa_pero_no_deja_crecer_ni_sobrevive_a_caber(self):
        self.assertEqual(self.errores([("AGENTS.md", "archivo", 70, P.ACEPTADA)]), [])
        self.assertIn("sobre su tope temporal", reglas(self.errores([("AGENTS.md", "archivo", 69, P.ACEPTADA)])))
        filas = [("AGENTS.md", "archivo", 70, "ini"), ("CONTEXT.md", "archivo", 10, P.ACEPTADA)]
        self.assertEqual(reglas(self.errores(filas)), {"excepción caducada"})

    def test_aceptada_es_la_palabra_del_presupuesto(self):
        self.assertIn(f"`{P.ACEPTADA}`", PRES_HOY.split("## Excepciones vigentes")[1])

    def test_mas_que_n_falla(self):
        self.assertIn("demasiadas excepciones", reglas(self.errores([("AGENTS.md", "archivo", 70, "ini")], n=0)))

    def test_bajar_avisa_de_bajar_el_tope_temporal(self):
        inf = medir(self.raiz, presupuesto(self.tmp, [("AGENTS.md", "archivo", 80, "ini")]))
        self.assertEqual(inf.errores, [])
        self.assertIn("tope temporal alto", reglas(inf.avisos, "AGENTS.md"))

    def test_una_de_carga_por_la_ruta_del_contrato(self):
        raiz = fabrica(Path(self.tmp) / "carga", **{REF: texto(100), CONFIG: texto(100)})
        carga = medir(raiz, presupuesto(self.tmp, carga=10_000)).cargas[CONTRATO]
        self.assertIn("sobre tope", reglas(medir(raiz, presupuesto(self.tmp)).errores, CONTRATO))
        cubierta = medir(raiz, presupuesto(self.tmp, [(CONTRATO, "carga", carga, "ini")]))
        self.assertEqual(cubierta.errores, [])
        # la fila del archivo no cubre la carga: son dos medidas
        solo_archivo = medir(raiz, presupuesto(self.tmp, [(CONTRATO, "archivo", 999, "ini")])).errores
        self.assertIn("sobre tope", reglas(solo_archivo, CONTRATO))

    def test_justo_en_el_tope_ya_es_caducada(self):
        raiz = fabrica(Path(self.tmp) / "justo", **{"AGENTS.md": texto(50)})
        errores = medir(raiz, presupuesto(self.tmp, [("AGENTS.md", "archivo", 50, "ini")])).errores
        self.assertEqual(reglas(errores), {"excepción caducada"})

    def test_una_fila_sobre_algo_que_no_se_mide_es_error(self):
        raiz = fabrica(Path(self.tmp) / "sin", **{"AGENTS.md": texto(20), "_shared/estilo-oriol.md": texto(20)})
        for fila in (("dep/pipelines/p/CONTEXT.md", "carga", 99, "ini"), ("_shared/estilo-oriol.md", "archivo", 99, "ini"),
                     (CONTRATO, "cadena", 99, "ini"), ("dep/movido.md", "archivo", 99, "ini")):
            with self.subTest(fila):
                self.assertIn("excepción sin medida", reglas(medir(raiz, presupuesto(self.tmp, [fila])).errores, fila[0]))

    def test_fila_que_no_se_entiende_se_para(self):
        p = presupuesto(self.tmp, [("AGENTS.md", "archivo", 70, "ini")])
        p.write_text(p.read_text(encoding="utf-8").replace("| 70 |", "| setenta |"), encoding="utf-8")
        with self.assertRaisesRegex(P.PresupuestoError, "no se entiende"):
            medir(self.raiz, p)

    def test_dos_filas_de_la_misma_ruta_se_para(self):
        filas = [("AGENTS.md", "archivo", 70, "ini")] * 2
        with self.assertRaisesRegex(P.PresupuestoError, "dos filas"):
            medir(self.raiz, presupuesto(self.tmp, filas))


class TestCarga(Tmp):
    def carga(self, **archivos):
        inf = medir(fabrica(self.tmp, **archivos), presupuesto(self.tmp, carga=10_000))
        return inf, inf.cargas.get(CONTRATO)

    def test_suma_solo_lo_citado(self):
        inf, carga = self.carga(**{"dep/pipelines/p/stages/01_a/references/no-citada.md": texto(50)})
        self.assertEqual(carga, inf.palabras[CONTRATO] + inf.palabras[REF] + inf.palabras[CONFIG])

    def test_citada_dos_veces_cuenta_una(self):
        contrato = ENTRADAS.replace("## Proceso", "| Referencia | references/r.md | otra vez | x |\n\n## Proceso")
        inf, carga = self.carga(**{CONTRATO: contrato})
        self.assertEqual(carga, inf.palabras[CONTRATO] + inf.palabras[REF] + inf.palabras[CONFIG])

    def test_lo_de_fuera_citado_cuenta_en_la_carga(self):
        contrato = ENTRADAS.replace("## Proceso", "| Referencia | ../../../../../_shared/credentials/README.md | x | y |\n\n## Proceso")
        inf, carga = self.carga(**{CONTRATO: contrato, "_shared/credentials/README.md": texto(40)})
        self.assertNotIn("_shared/credentials/README.md", inf.palabras)
        self.assertEqual(carga, inf.palabras[CONTRATO] + inf.palabras[REF] + inf.palabras[CONFIG] + 40)

    def test_una_cita_que_no_es_ruta_a_un_md_es_error(self):
        for celda in ("references/", "references/*.md", "extra.md", "references/mi extra.md"):
            with self.subTest(celda):
                contrato = ENTRADAS.replace("## Proceso", f"| Referencia | {celda} | completo | x |\n\n## Proceso")
                inf, _ = self.carga(**{CONTRATO: contrato, "dep/pipelines/p/stages/01_a/references/mi extra.md": None})
                self.assertIn("entrada que no se puede medir", reglas(inf.errores, CONTRATO))

    def test_una_credencial_que_no_es_md_no_es_error(self):
        contrato = ENTRADAS.replace("## Proceso", "| Credencial | ../../../../../_shared/credentials/shortio.env | `KEY` | x |\n\n## Proceso")
        inf, _ = self.carga(**{CONTRATO: contrato})
        self.assertEqual(inf.errores, [])

    def test_entrada_que_no_existe_es_error(self):
        inf, _ = self.carga(**{REF: None})
        self.assertIn("entrada que no existe", reglas(inf.errores, CONTRATO))

    def test_output_no_cuenta(self):
        contrato = ENTRADAS.replace("## Proceso", "| De esta ejecución | ../00_b/output/158-mada/x.md | completo | lo anterior |\n\n## Proceso")
        inf, carga = self.carga(**{CONTRATO: contrato, "dep/pipelines/p/stages/00_b/output/158-mada/x.md": texto(500)})
        self.assertEqual(carga, inf.palabras[CONTRATO] + inf.palabras[REF] + inf.palabras[CONFIG])
        self.assertNotIn("dep/pipelines/p/stages/00_b/output/158-mada/x.md", inf.palabras)

    def test_lo_externo_cuenta_y_no_tiene_tope(self):
        contrato = ENTRADAS.replace("## Proceso", "| Referencia | ../../../../../_shared/estilo-oriol.md | completo | voz |\n\n## Proceso")
        inf, carga = self.carga(**{CONTRATO: contrato + texto(5), "_shared/estilo-oriol.md": texto(3000)})
        self.assertEqual(inf.clases["_shared/estilo-oriol.md"], "externo")
        self.assertNotIn("_shared/estilo-oriol.md", {r for f in inf.errores for r in f.rutas})
        self.assertEqual(carga, sum(inf.palabras[r] for r in (CONTRATO, REF, CONFIG, "_shared/estilo-oriol.md")))

    def test_un_contrato_sin_tabla_de_entradas_legible_es_error(self):
        for contrato in ("# 01_a\n\n## Proceso\n" + texto(5),
                         ENTRADAS.replace("| Fuente | Ubicación |", "| Fuente | Ruta |")):
            with self.subTest(contrato[:30]):
                inf, _ = self.carga(**{CONTRATO: contrato})
                self.assertIn("sin tabla de Entradas", reglas(inf.errores, CONTRATO))

    def test_una_referencia_con_un_marcador_en_la_ruta_es_error_no_se_salta(self):
        contrato = ENTRADAS.replace("## Proceso", "| Referencia | ../../../<otro>/stages/07_c/references/esquema.md | completo | forma |\n\n## Proceso")
        inf, _ = self.carga(**{CONTRATO: contrato})
        self.assertIn("entrada que no existe", reglas(inf.errores, CONTRATO))

    def test_una_referencia_de_otro_pipeline_se_resuelve_entera(self):
        otra = "dep/pipelines/q/stages/07_c/references/esquema.md"
        contrato = ENTRADAS.replace("## Proceso", f"| Referencia | ../../../q/stages/07_c/references/esquema.md | completo | forma |\n\n## Proceso")
        inf, carga = self.carga(**{CONTRATO: contrato, otra: texto(40)})
        self.assertEqual(reglas(inf.errores), set())
        self.assertEqual(carga, sum(inf.palabras[r] for r in (CONTRATO, REF, CONFIG, otra)))


class TestAlternativas(Tmp):
    S = "dep/pipelines/p/stages/01_a/references/s.md"
    T = "dep/pipelines/p/stages/01_a/references/todo.md"

    def carga(self, celda, **archivos):
        contrato = ENTRADAS.replace("| references/r.md |", f"| {celda} |")
        inf = medir(fabrica(self.tmp, **{CONTRATO: contrato} | archivos), presupuesto(self.tmp, carga=10_000))
        return inf, inf.cargas.get(CONTRATO)

    def test_la_o_es_la_palabra_del_presupuesto(self):
        self.assertIn(f"los grupos separados por «{P.ALTERNATIVA}»", P._seccion(PRES_HOY, "Cómo se cuenta"))

    def test_dos_alternativas_cuentan_la_mayor(self):
        for celda in ("references/r.md o references/s.md", "references/s.md o references/r.md"):
            with self.subTest(celda):
                inf, carga = self.carga(celda, **{REF: texto(20), self.S: texto(50)})
                self.assertEqual(carga, inf.palabras[CONTRATO] + 50 + inf.palabras[CONFIG])
                self.assertEqual(set(inf.partes[(CONTRATO, "carga")]), {self.S, CONFIG})
                self.assertEqual(inf.errores, [])

    def test_una_alternativa_de_varios_archivos_suma_dentro(self):
        inf, carga = self.carga("references/r.md o references/s.md references/todo.md",
                                **{REF: texto(50), self.S: texto(30), self.T: texto(30)})
        self.assertEqual(carga, inf.palabras[CONTRATO] + 60 + inf.palabras[CONFIG])
        self.assertEqual(set(inf.partes[(CONTRATO, "carga")]), {self.S, self.T, CONFIG})

    def test_una_celda_sin_o_mide_igual_que_antes(self):
        for celda in ("references/r.md references/todo.md", "references/r.md, references/todo.md y nada más"):
            with self.subTest(celda):
                inf, carga = self.carga(celda, **{REF: texto(20), self.T: texto(30)})
                self.assertEqual(carga, inf.palabras[CONTRATO] + 50 + inf.palabras[CONFIG])
                self.assertEqual(inf.alternativas, {})

    def test_una_o_entre_texto_sin_rutas_no_es_alternativa(self):
        contrato = ENTRADAS.replace("| De esta ejecución | ../00_b/output/<slug>/x.md |",
                                    "| De esta ejecución | ../../../episodios/<carpeta>/DT/ o POST/ |")
        inf = medir(fabrica(self.tmp, **{CONTRATO: contrato}), presupuesto(self.tmp, carga=10_000))
        self.assertEqual(inf.alternativas, {})
        self.assertEqual(inf.errores, [])

    def test_un_archivo_que_falta_en_cualquier_grupo_es_error(self):
        for celda in ("references/r.md o references/falta.md", "references/falta.md o references/r.md",
                      "references/r.md o references/s.md references/falta.md"):
            with self.subTest(celda):
                inf, _ = self.carga(celda, **{REF: texto(50), self.S: texto(10)})
                self.assertIn("entrada que no existe", reglas(inf.errores, CONTRATO))
        inf, _ = self.carga("references/r.md o references/", **{REF: texto(50)})
        self.assertIn("entrada que no se puede medir", reglas(inf.errores, CONTRATO))

    def test_un_archivo_que_falta_en_dos_grupos_es_un_error(self):
        inf, _ = self.carga("references/r.md references/falta.md o references/s.md references/falta.md",
                            **{REF: texto(50), self.S: texto(10)})
        self.assertEqual([f.regla for f in inf.errores], ["entrada que no existe"])

    def test_una_alternativa_en_output_no_cuenta_y_las_otras_si(self):
        celda = "references/r.md o ../00_b/output/<slug>/y.md"
        inf, _ = self.carga(celda, **{REF: None})
        self.assertIn("entrada que no existe", reglas(inf.errores, CONTRATO))
        inf, carga = self.carga(celda, **{REF: texto(20)})
        self.assertEqual(carga, inf.palabras[CONTRATO] + 20 + inf.palabras[CONFIG])

    def test_el_mismo_conjunto_en_otro_orden_es_un_grupo(self):
        contrato = ENTRADAS.replace("| references/r.md |", "| references/r.md o references/s.md |").replace(
            "## Proceso", "| Referencia | references/s.md o references/r.md | x | y |\n\n## Proceso")
        inf = medir(fabrica(self.tmp, **{CONTRATO: contrato, self.S: texto(10)}), presupuesto(self.tmp, carga=10_000))
        self.assertEqual(len(inf.alternativas[CONTRATO]), 3)

    def test_solo_sobre_una_alternativa_que_no_conto_ve_la_carga(self):
        raiz = fabrica(self.tmp, **{CONTRATO: ENTRADAS.replace("| references/r.md |", "| references/r.md o references/s.md |"),
                                    REF: texto(20), self.S: texto(50)})
        r = subprocess.run([PY, str(SCRIPTS / "presupuesto_de_contexto.py"), "--raiz", str(raiz), "--presupuesto",
                            str(presupuesto(self.tmp, carga=10_000)), "--solo", REF], capture_output=True, text=True)
        res = json.loads(r.stdout.strip().splitlines()[-1][len("RESULT: "):])
        self.assertEqual(list(res["cargas"]), [CONTRATO])
        self.assertEqual(res["grupo_mas_pesado"], {CONTRATO: [self.S, CONFIG]})

    def test_el_informe_nombra_el_grupo_que_conto(self):
        raiz = fabrica(self.tmp, **{CONTRATO: ENTRADAS.replace("| references/r.md |", "| references/r.md o references/s.md |"),
                                    REF: texto(20), self.S: texto(50)})
        r = subprocess.run([PY, str(SCRIPTS / "presupuesto_de_contexto.py"), "--raiz", str(raiz),
                            "--presupuesto", str(presupuesto(self.tmp, carga=10_000))], capture_output=True, text=True)
        res = json.loads(r.stdout.strip().splitlines()[-1][len("RESULT: "):])
        self.assertEqual(res["grupo_mas_pesado"], {CONTRATO: [self.S, CONFIG]})
        linea = next(l for l in r.stdout.splitlines() if l.startswith(f"- {CONTRATO}: "))
        self.assertIn(f"el más pesado de 2 grupos: {self.S}, {CONFIG}", linea)


class TestCadena(Tmp):
    def test_suma_agents_y_los_cuatro_routing(self):
        inf = medir(fabrica(self.tmp), presupuesto(self.tmp))
        cadena = ["AGENTS.md", "CONTEXT.md", "dep/CONTEXT.md", "dep/pipelines/CONTEXT.md", "dep/pipelines/p/CONTEXT.md"]
        self.assertEqual(inf.cadenas, {"dep/pipelines/p/CONTEXT.md": sum(inf.palabras[r] for r in cadena)})

    def test_incompleta_avisa(self):
        inf = medir(fabrica(self.tmp, **{"dep/pipelines/CONTEXT.md": None}), presupuesto(self.tmp))
        self.assertIn("cadena de entrada incompleta", reglas(inf.avisos, "dep/pipelines/p/CONTEXT.md"))


class TestClases(Tmp):
    def test_una_ruta_por_clase(self):
        casos = {
            "AGENTS.md": "entrada", "CONTEXT.md": "routing", "_shared/CONTEXT.md": "routing",
            "dep/_shared/CONTEXT.md": "routing", "dep/pipelines/CONTEXT.md": "routing",
            "dep/pipelines/p/CONTEXT.md": "routing",
            "dep/pipelines/p/stages/01_x/CONTEXT.md": "contrato",
            "dep/pipelines/p/stages/01_x/references/r.md": "referencia",
            "dep/pipelines/p/_config/umbrales.md": "config",
            "_shared/roles.md": "compartido", "dep/_shared/regla.md": "compartido",
            "_shared/external-systems/sistema.md": "compartido",
            "_shared/estilo-oriol.md": "externo", "README.md": "fuera", "_shared/aprendizajes.md": "fuera",
            "dep/pipelines/p/stages/01_x/output/slug/salida.md": "fuera",
            "_shared/scripts/tests/fixtures/a.md": "fuera",
        }
        for ruta, clase in casos.items():
            self.assertEqual(P.clase_de(ruta), clase, ruta)

    def test_un_md_sin_clase_es_error(self):
        inf = medir(fabrica(self.tmp, **{"dep/notas.md": texto(5)}), presupuesto(self.tmp))
        self.assertIn("sin clase", reglas(inf.errores, "dep/notas.md"))

    def test_un_md_en_mayusculas_no_se_escapa(self):
        inf = medir(fabrica(self.tmp, **{"dep/pipelines/p/stages/01_a/references/x.MD": texto(5)}), presupuesto(self.tmp))
        self.assertIn("sin clase", reglas(inf.errores, "dep/pipelines/p/stages/01_a/references/x.MD"))

    def test_un_md_que_no_es_utf8_no_revienta(self):
        raiz = fabrica(self.tmp)
        (raiz / CONFIG).write_bytes(b"caf\xe9 " * 10)
        self.assertEqual(medir(raiz, presupuesto(self.tmp)).palabras[CONFIG], 10)

    def test_lo_de_fuera_no_se_mide(self):
        inf = medir(fabrica(self.tmp, **{"_desarrollo/ini/plan.md": texto(5000)}), presupuesto(self.tmp))
        self.assertEqual(inf.errores, [])
        self.assertNotIn("_desarrollo/ini/plan.md", inf.palabras)


class TestRepetidas(Tmp):
    FRASE = "la cuña cabe en doscientos caracteres contando la url completa"

    def avisos(self, a, b, ruta_a=CONTRATO, ruta_b=REF):
        archivos = {ruta_a: (ENTRADAS if ruta_a == CONTRATO else "") + a + "\n" + texto(5),
                    ruta_b: b + "\n" + texto(5)}
        inf = medir(fabrica(self.tmp, **archivos), presupuesto(self.tmp, carga=10_000))
        return [f for f in inf.avisos if f.regla == "frase repetida"]

    def test_ocho_palabras_avisan_con_las_dos_rutas_y_lineas(self):
        ocho = " ".join(self.FRASE.split()[:8])
        avisos = self.avisos(f"Aquí {ocho} y más.", f"{ocho}.")
        self.assertEqual(len(avisos), 1)
        self.assertEqual(set(avisos[0].rutas), {CONTRATO, REF})
        self.assertRegex(avisos[0].detalle, r"líneas \d+↔\d+")

    def test_sin_contrato_basta_referencia_o_config(self):
        self.assertEqual(len(self.avisos(self.FRASE, self.FRASE, CONFIG, REF)), 1)

    def test_no_distingue_mayusculas(self):
        self.assertEqual(len(self.avisos(self.FRASE.upper(), self.FRASE)), 1)

    def test_dentro_de_un_mismo_archivo_no(self):
        avisos = self.avisos(f"{self.FRASE}\n{self.FRASE}", self.FRASE)
        self.assertEqual([set(f.rutas) for f in avisos], [{CONTRATO, REF}])

    def test_siete_no(self):
        siete = " ".join(self.FRASE.split()[:7])
        self.assertEqual(self.avisos(f"Aquí {siete} y más.", f"Allí {siete} o menos."), [])

    def test_en_una_fila_de_tabla_no(self):
        self.assertEqual(self.avisos(f"| a | {self.FRASE} |", self.FRASE), [])

    def test_en_un_bloque_de_codigo_no(self):
        self.assertEqual(self.avisos(f"```\n{self.FRASE}\n```", self.FRASE), [])

    def test_en_un_encabezado_no(self):
        self.assertEqual(self.avisos(f"## {self.FRASE}", self.FRASE), [])

    def test_routing_con_routing_no(self):
        self.assertEqual(self.avisos(self.FRASE, self.FRASE, "dep/CONTEXT.md", "dep/pipelines/CONTEXT.md"), [])

    def test_sin_contrato_referencia_ni_config_no(self):
        self.assertEqual(self.avisos(self.FRASE, self.FRASE, "AGENTS.md", "_shared/roles.md"), [])


class TestSeccionGorda(Tmp):
    def avisos(self, ruta, n):
        contenido = (ENTRADAS if ruta == CONTRATO else "# r\n\n") + f"## Corta\n{texto(10)}\n## Larga\n{texto(n)}"
        inf = medir(fabrica(self.tmp, **{ruta: contenido}),
                    presupuesto(self.tmp, [(ruta, "archivo", 10_000, "ini")] if n > 90 else [], carga=10_000))
        return [str(f) for f in inf.avisos if f.regla == "sección gorda"]

    def test_una_referencia_sobre_tope_nombra_su_seccion_mas_gorda(self):
        avisos = self.avisos(REF, 150)
        self.assertEqual(len(avisos), 1)
        self.assertIn("«Larga» tiene 152", avisos[0])

    def test_bajo_tope_no(self):
        self.assertEqual(self.avisos(REF, 50), [])

    def test_config_y_compartido_sobre_tope_la_nombran(self):
        for ruta in (CONFIG, "_shared/roles.md"):
            self.assertEqual(len(self.avisos(ruta, 150)), 1, ruta)

    def test_contrato_routing_y_entrada_sobre_tope_no(self):
        for ruta in (CONTRATO, "dep/CONTEXT.md", "AGENTS.md"):
            self.assertEqual(self.avisos(ruta, 150), [], ruta)


class TestEntrada(Tmp):
    def cli(self, raiz, pres, *args):
        r = subprocess.run([PY, str(SCRIPTS / "presupuesto_de_contexto.py"), "--raiz", str(raiz),
                            "--presupuesto", str(pres), *args], capture_output=True, text=True)
        self.assertTrue(r.stdout.strip().splitlines()[-1].startswith("RESULT: "), r.stdout + r.stderr)
        return r.returncode, json.loads(r.stdout.strip().splitlines()[-1][len("RESULT: "):]), r.stdout

    def test_cli(self):
        raiz = fabrica(self.tmp)
        codigo, res, _ = self.cli(raiz, presupuesto(self.tmp))
        self.assertEqual(codigo, 0)
        self.assertEqual(set(res), {"ok", "errores", "avisos", "archivos", "palabras", "sobre_tope",
                                    "excepciones", "cargas", "grupo_mas_pesado", "cadena_entrada"})
        self.assertEqual(set(res["excepciones"]), {"vigentes", "tope", "caducadas"})
        self.assertTrue(res["ok"])

        raiz = fabrica(self.tmp, **{"AGENTS.md": texto(70)})
        codigo, res, salida = self.cli(raiz, presupuesto(self.tmp))
        self.assertEqual((codigo, res["ok"], res["sobre_tope"]), (1, False, ["AGENTS.md"]))
        self.assertIn("AGENTS.md: sobre tope", salida)

        codigo, res, _ = self.cli(raiz, presupuesto(self.tmp, [("AGENTS.md", "archivo", 70, "ini"),
                                                               ("CONTEXT.md", "archivo", 10, "ini")]))
        self.assertEqual(res["excepciones"], {"vigentes": 2, "tope": 2, "caducadas": ["CONTEXT.md"]})

    def test_solo(self):
        raiz = fabrica(self.tmp, **{"AGENTS.md": texto(70)})
        pres = presupuesto(self.tmp)
        codigo, res, _ = self.cli(raiz, pres, "--solo", CONTRATO)
        self.assertEqual((codigo, res["archivos"], list(res["cargas"])), (0, 1, [CONTRATO]))
        codigo, res, _ = self.cli(raiz, pres, "--solo", "dep/pipelines/p")
        self.assertEqual(codigo, 0)
        self.assertEqual(res["archivos"], 4)
        codigo, res, _ = self.cli(raiz, pres, "--solo", "AGENTS.md")
        self.assertEqual((codigo, res["errores"]), (1, 1))
        codigo, res, _ = self.cli(raiz, pres, "--solo", "no/existe")
        self.assertEqual(codigo, 2)
        codigo, res, _ = self.cli(raiz, pres, "--solo", str(Path(self.tmp)))
        self.assertEqual((codigo, res["ok"]), (2, False))

    def test_solo_no_confunde_carpetas_con_el_mismo_prefijo(self):
        raiz = fabrica(self.tmp, **{"dep/pipelines/p2/_config/c.md": texto(500)})
        codigo, res, _ = self.cli(raiz, presupuesto(self.tmp), "--solo", "dep/pipelines/p")
        self.assertEqual((codigo, res["errores"]), (0, 0))
        codigo, res, _ = self.cli(raiz, presupuesto(self.tmp), "--solo", ".")
        self.assertEqual((codigo, res["archivos"]), (1, 10))

    def test_solo_sobre_un_archivo_citado_ve_la_carga_que_rompe(self):
        raiz = fabrica(self.tmp, **{REF: texto(300)})
        codigo, res, salida = self.cli(raiz, presupuesto(self.tmp, [(REF, "archivo", 300, "ini")]), "--solo", REF)
        self.assertEqual(codigo, 1)
        self.assertIn(f"{CONTRATO}: sobre tope: carga de la etapa", salida)
        self.assertIn(CONTRATO, res["cargas"])

    def test_solo_sobre_un_routing_ve_la_cadena_que_rompe(self):
        raiz = fabrica(self.tmp, **{"CONTEXT.md": texto(39) + "\n" + texto(0)})
        pres = presupuesto(self.tmp, cadena=60)
        codigo, _, salida = self.cli(raiz, pres, "--solo", "CONTEXT.md")
        self.assertEqual(codigo, 1)
        self.assertIn("cadena de entrada", salida)

    def test_solo_sobre_el_presupuesto_ve_los_errores_de_sus_filas(self):
        raiz = fabrica(self.tmp, **{"AGENTS.md": texto(70)})
        (raiz / "_shared" / "presupuesto-de-contexto.md").write_text("x", encoding="utf-8")
        pres = presupuesto(self.tmp, [("AGENTS.md", "archivo", 70, "no-existe")])
        codigo, _, salida = self.cli(raiz, pres, "--solo", "_shared/presupuesto-de-contexto.md")
        self.assertEqual(codigo, 1)
        self.assertIn("excepción sin iniciativa", salida)

    def test_solo_busca_repeticiones_contra_todo_el_repo(self):
        frase = "la cuña cabe en doscientos caracteres contando la url completa"
        raiz = fabrica(self.tmp, **{REF: frase + "\n", "dep/pipelines/q/stages/01_z/CONTEXT.md": frase + "\n"})
        _, res, salida = self.cli(raiz, presupuesto(self.tmp), "--solo", REF)
        self.assertEqual(res["avisos"], 1)
        self.assertIn("dep/pipelines/q/stages/01_z/CONTEXT.md", salida)


if __name__ == "__main__":
    unittest.main()
