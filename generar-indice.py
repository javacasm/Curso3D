#!/usr/bin/env python3
"""Genera 0.0.0.indice.md con todos los capítulos del curso agrupados
por bloques. Ejecutar desde la raíz del repo al añadir capítulos, para
que el índice no se quede atrás respecto al contenido."""
import pathlib, re, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
EXCLUIR = {"README.md", "0.0.0.indice.md", "TODO.md", "Desarrollo_clases.md",
           "Cabecera.md", "Cabecera_latex.md", "LICENSE.md"}
BLOQUES = {
    "0": "0 · Introducción", "1": "1 · El proceso de impresión",
    "2": "2 · Modelos y filamentos", "3": "3 · Laminadores",
    "4": "4 · La impresora: estructura y montaje", "5": "5 · Uso de la impresora",
    "6": "6 · Mejoras y técnicas", "7": "7 · Mantenimiento y control",
    "8": "8 · Fallos de impresión", "9": "9 · Diseño 3D",
    "X": "Extras y notas", "P": "Objetivos y ejercicios",
}

def titulo(path):
    for linea in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^#{1,3}\s+(.+)", linea.strip())
        if m:
            t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(1))
            t = re.sub(r"https?://\S+", "", t)
            return re.sub(r"[*_`\[\]]", "", t).strip(" -–—")
    return re.sub(r"^\d+(\.\d+)+\.?", "", path.stem).replace("_", " ").strip()

def clave(path):
    return [(0, int(p)) if p.isdigit() else (1, p.lower())
            for p in re.findall(r"\d+|[^\d]+", path.name)]

capitulos = []
for p in sorted(ROOT.glob("*.md"), key=clave):
    if p.name not in EXCLUIR:
        capitulos.append((p.name[0] if p.name[0].isdigit() else "X", p))
pub = ROOT / "PublicacionBase"
if pub.is_dir():
    capitulos += [("P", p) for p in sorted(pub.glob("*.md"), key=clave)]

lineas = [
    "# Curso de introducción a la impresión 3D",
    "",
    "![](./images/portada_curso3D.png)",
    "",
    "### José Antonio Vacas @javacasm",
    "",
    "![CC BY-SA](images/CCbySQ_88x31.png)",
    "",
    "Web del curso: https://javacasm.github.io/Curso3D/ · "
    "Licencia [CC BY-SA 4.0](./LICENSE.md)",
    "",
    f"Índice generado con `generar-indice.py`: {len(capitulos)} documentos.",
]
bloque = None
for b, p in capitulos:
    if b != bloque:
        bloque = b
        lineas += ["", f"## {BLOQUES[b]}", ""]
    ruta = urllib.parse.quote(str(p.relative_to(ROOT)))
    lineas.append(f"* [{titulo(p)}](./{ruta})")

(ROOT / "0.0.0.indice.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
print(f"Índice generado: {len(capitulos)} documentos")
