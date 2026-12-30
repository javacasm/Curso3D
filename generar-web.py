#!/usr/bin/env python3
"""Genera docs/index.html del curso de impresión 3D (javacasm/curso3D)
con el formato de publicación de javacasm: índice a la izquierda
(desplegable en móvil), versión en cabecera, tema claro/oscuro y
botones A-/A+, recordados en el navegador (como la web del curso IA).

Uso: ejecutar desde la raíz del repo curso3D. Lee los .md de la raíz y
de PublicacionBase/, y escribe docs/index.html en una sola página.
Las imágenes se enlazan a raw.githubusercontent.com para no duplicar
los 212 MB de images/ dentro de docs/.
"""
import html, os, re, unicodedata, urllib.parse, pathlib

VERSION = "0.5.13"
FECHA = "28/12/2026"
REPO = "https://github.com/javacasm/curso3D"
RAW = "https://raw.githubusercontent.com/javacasm/curso3D/main/"
ROOT = pathlib.Path(__file__).resolve().parent
# En la copia de trabajo los fuentes están en ../revision-curso3D
SRC = ROOT if (ROOT / "0.0.0.indice.md").exists() else ROOT.parent / "revision-curso3D"

EXCLUIR = {"README.md", "0.0.0.indice.md", "TODO.md", "Desarrollo_clases.md",
           "Cabecera.md", "Cabecera_latex.md", "LICENSE.md"}
# Enlaces rotos conocidos -> destino correcto (informe de revisión v1)
ARREGLOS = {
    "2.0.Repositorios.md": "2.0.0.Repositorios.md",
    "3.2.Prusaslicer.md": "3.2.PrusaSlicer.md",
    "3.4.ReparacionPiezas.md": "3.4.ReparacionPiezas_v2.md",
    "5.1.0.Impresoras3D.md": "4.1.7.Impresoras3D_variantes.md",
    "4.1.0.Geometrías.md": "4.1.0.Geometrias.md",
    "4.2.Montaje_Ender3.md": "4.2.1.Montaje_Ender3.md",
    "6.9.0.MejoraCalidad.md": "6.0.0.Mejoras.md",
    "9.9.2d-To-3D.md": "9.9.2d-To-3D_v2.md",
    "2d-To-3D.md": "9.9.2d-To-3D_v2.md",
    "0.4.ComprarImpresora3D.md": "0.4.ComprarImpresora3d.md",
    "4.0.Filamentos.md": "2.5.Filamentos.md",
    "7.5.FallosImpresion.md": "8.0.0.FallosImpresion.md",
}
BLOQUES = {
    "0": "0 · Introducción", "1": "1 · El proceso de impresión",
    "2": "2 · Modelos y filamentos", "3": "3 · Laminadores",
    "4": "4 · La impresora: estructura y montaje", "5": "5 · Uso de la impresora",
    "6": "6 · Mejoras y técnicas", "7": "7 · Mantenimiento y control",
    "8": "8 · Fallos de impresión", "9": "9 · Diseño 3D",
    "X": "Extras y notas", "P": "Objetivos y ejercicios",
}

def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "capitulo"

def titulo_de(path, texto):
    for linea in texto.splitlines():
        m = re.match(r"^#{1,3}\s+(.+)", linea.strip())
        if m:
            t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(1))
            t = re.sub(r"https?://\S+", "", t)
            return re.sub(r"[*_`\[\]]", "", t).strip(" -–—")
    nombre = re.sub(r"^\d+(\.\d+)+\.?", "", path.stem)
    return nombre.replace("_", " ").replace("-", " ").strip() or path.stem

def clave_orden(path):
    partes = re.findall(r"\d+|[^\d]+", path.name)
    return [(0, int(p)) if p.isdigit() else (1, p.lower()) for p in partes]

# --- recoger capítulos ---
capitulos = []  # (bloque, path, titulo, ancla, texto)
for p in sorted(SRC.glob("*.md"), key=clave_orden):
    if p.name in EXCLUIR:
        continue
    texto = p.read_text(encoding="utf-8", errors="replace")
    bloque = p.name[0] if p.name[0].isdigit() else "X"
    capitulos.append([bloque, p, titulo_de(p, texto), "cap-" + slug(p.stem), texto])
pub = SRC / "PublicacionBase"
if pub.is_dir():
    for p in sorted(pub.glob("*.md"), key=clave_orden):
        texto = p.read_text(encoding="utf-8", errors="replace")
        capitulos.append(["P", p, titulo_de(p, texto),
                          "cap-" + slug("publicacionbase-" + p.stem), texto])
ancla_por_fichero = {p.name: a for _, p, _, a, _ in capitulos}

def url_imagen(destino, base_dir):
    ruta = os.path.normpath(os.path.join(base_dir, urllib.parse.unquote(destino)))
    if not (SRC / ruta).exists():
        return None
    return RAW + urllib.parse.quote(ruta.replace(os.sep, "/"))

def inline(t, base_dir):
    t = html.escape(t)
    t = re.sub(r"\[\[([^\]]+)\]\]\(", r"[\1](", t)  # enlaces tipo wiki [[texto]](url)
    # imágenes
    def img(m):
        alt, destino = m.group(1), html.unescape(m.group(2))
        if destino.startswith(("http://", "https://")):
            return f'<img src="{destino}" alt="{alt}" loading="lazy">'
        u = url_imagen(destino, base_dir)
        if u:
            return f'<img src="{u}" alt="{alt}" loading="lazy">'
        return f'<span class="falta">[imagen no encontrada: {html.escape(destino)}]</span>'
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", img, t)
    # enlaces
    def enlace(m):
        texto, destino = m.group(1), html.unescape(m.group(2))
        destino = destino.replace("https:/", "https://", 1) if destino.startswith("https:/") and not destino.startswith("https://") else destino
        if destino.startswith("ps://"):
            destino = "htt" + destino
        if destino.startswith(("http://", "https://")):
            return f'<a href="{destino}" target="_blank" rel="noopener">{texto}</a>'
        fichero = urllib.parse.unquote(destino.split("#")[0]).lstrip("./")
        fichero = ARREGLOS.get(fichero, fichero)
        if fichero in ancla_por_fichero:
            return f'<a href="#{ancla_por_fichero[fichero]}">{texto}</a>'
        if fichero.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".stl", ".pdf")):
            u = url_imagen(destino, base_dir)
            if u:
                return f'<a href="{u}" target="_blank" rel="noopener">{texto}</a>'
        return f'<span class="falta">{texto}</span>'
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", enlace, t)
    t = re.sub(r"(?<![\w/\"=])(https?://[^\s<)]+)",
               r'<a href="\1" target="_blank" rel="noopener">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t

def md_a_html(texto, base_dir):
    lineas = texto.splitlines()
    out, i = [], 0
    pila = []  # listas abiertas: (sangría, "ul"/"ol")
    def cierra_lista():
        while pila:
            out.append(f"</li></{pila.pop()[1]}>")
    while i < len(lineas):
        l = lineas[i]
        if l.strip().startswith("```"):
            cierra_lista(); i += 1; codigo = []
            while i < len(lineas) and not lineas[i].strip().startswith("```"):
                codigo.append(lineas[i]); i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(codigo)) + "</code></pre>")
            continue
        if l.strip().startswith("|") and l.strip().endswith("|"):
            cierra_lista(); filas = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                celdas = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in celdas):
                    filas.append(celdas)
                i += 1
            out.append('<div class="tabla"><table>')
            for r, fila in enumerate(filas):
                tag = "th" if r == 0 else "td"
                out.append("<tr>" + "".join(f"<{tag}>{inline(c, base_dir)}</{tag}>" for c in fila) + "</tr>")
            out.append("</table></div>")
            continue
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)", l)
        if m:
            sangria = len(m.group(1).expandtabs(4))
            tipo = "ol" if m.group(2)[0].isdigit() else "ul"
            # Un ítem sin sangría tras subítems vuelve al nivel principal;
            # los subítems con viñeta cuelgan del ítem numerado anterior.
            if pila and sangria == 0 and pila[0][1] == "ol" and tipo == "ul":
                sangria = 2
            while pila and (sangria < pila[-1][0]
                            or (sangria == pila[-1][0] and tipo != pila[-1][1])):
                out.append(f"</li></{pila.pop()[1]}>")
            if not pila or sangria > pila[-1][0]:
                inicio = ""
                if tipo == "ol":
                    n = int(m.group(2).rstrip("."))
                    if n != 1:
                        inicio = f' start="{n}"'
                out.append(f"<{tipo}{inicio}>"); pila.append((sangria, tipo))
            else:
                out.append("</li>")
            item = m.group(3)
            while i + 1 < len(lineas) and re.match(r"^\s{2,}\S", lineas[i+1]) \
                    and not re.match(r"^\s*(?:[-*+]|\d+\.)\s", lineas[i+1]):
                i += 1; item += " " + lineas[i].strip()
            out.append(f"<li>{inline(item, base_dir)}"); i += 1; continue
        cierra_lista()
        m = re.match(r"^(#{1,6})\s+(.+)", l)
        if m:
            nivel = min(len(m.group(1)) + 1, 5)  # el título del capítulo es h2
            out.append(f"<h{nivel}>{inline(m.group(2).strip(), base_dir)}</h{nivel}>")
            i += 1; continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", l):
            out.append("<hr>"); i += 1; continue
        if l.strip().startswith(">"):
            cita = l.strip().lstrip("> ").strip()
            while i + 1 < len(lineas) and lineas[i+1].strip().startswith(">"):
                i += 1; cita += " " + lineas[i].strip().lstrip("> ").strip()
            out.append(f"<blockquote><p>{inline(cita, base_dir)}</p></blockquote>")
            i += 1; continue
        if l.strip():
            p = l.strip()
            while i + 1 < len(lineas) and lineas[i+1].strip() and \
                    not re.match(r"^(#{1,6}\s|[-*+]\s|\d+\.\s|\||>|```)", lineas[i+1].strip()):
                i += 1; p += " " + lineas[i].strip()
            out.append(f"<p>{inline(p, base_dir)}</p>")
        i += 1
    cierra_lista()
    return "\n".join(out)

# --- índice y cuerpo ---
nav, cuerpo, bloque_actual = [], [], None
for bloque, p, titulo, ancla, texto in capitulos:
    if bloque != bloque_actual:
        bloque_actual = bloque
        nav.append(f'<div class="bloque">{BLOQUES[bloque]}</div>')
        cuerpo.append(f'<h2 class="bloque-titulo">{BLOQUES[bloque]}</h2>')
    nav.append(f'<a href="#{ancla}">{html.escape(titulo)}</a>')
    base_dir = "" if p.parent == SRC else "PublicacionBase"
    # quitar el primer encabezado si repite el título del capítulo
    lineas = texto.splitlines()
    for j, l in enumerate(lineas[:5]):
        if re.match(r"^#{1,3}\s+", l.strip()):
            lineas[j] = ""
            break
    cuerpo.append(f'<section class="capitulo" id="{ancla}">'
                  f'<h3>{html.escape(titulo)} '
                  f'<a class="fuente" href="{REPO}/blob/main/'
                  f'{urllib.parse.quote(str(p.relative_to(SRC)))}" '
                  f'target="_blank" rel="noopener" title="Ver el Markdown en GitHub">✎</a></h3>'
                  + md_a_html("\n".join(lineas), base_dir) + "</section>")

portada = RAW + "images/portada_curso3D.png"
pagina = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Curso de impresión y diseño 3D · javacasm</title>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0e3a45">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Curso 3D">
<meta name="description" content="Curso de introducción a la impresión y el diseño 3D de José Antonio Vacas (@javacasm), en abierto con licencia CC BY-SA.">
<style>
:root{{--fondo:#fdfbf7;--texto:#22201c;--acento:#1d6fb8;--borde:#ddd5c7;--tarjeta:#fff;--cab:#f3eee3}}
html.oscuro{{--fondo:#17181c;--texto:#ece9e2;--acento:#7cc0f5;--borde:#3a3d46;--tarjeta:#1f2127;--cab:#1f2127}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--fondo);color:var(--texto);font-family:system-ui,sans-serif;line-height:1.55}}
header{{position:sticky;top:0;z-index:10;background:var(--cab);border-bottom:1px solid var(--borde);
 display:flex;align-items:center;gap:.5rem;padding:.5rem 1rem;flex-wrap:nowrap}}
header .titulo{{font-weight:700;margin-right:auto;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
header button{{background:var(--tarjeta);color:var(--texto);border:1px solid var(--borde);
 border-radius:8px;padding:.35rem .65rem;font-size:1rem;cursor:pointer;flex:none}}
.version{{color:var(--acento);font-weight:600;flex:none}}
.layout{{display:flex;max-width:1250px;margin:auto}}
nav{{width:280px;flex:none;padding:1rem;position:sticky;top:3.2rem;height:calc(100vh - 3.2rem);overflow:auto}}
nav a{{display:block;color:var(--texto);text-decoration:none;padding:.22rem .4rem;border-radius:6px;font-size:.93em}}
nav a:hover{{background:var(--tarjeta);color:var(--acento)}}
nav .bloque{{font-weight:700;margin:1rem 0 .3rem;color:var(--acento)}}
#buscador{{width:100%;padding:.45rem .6rem;border:1px solid var(--borde);border-radius:8px;
 background:var(--tarjeta);color:var(--texto);font-size:.95em}}
main{{flex:1;min-width:0;padding:0 1.2rem 3rem}}
.portada{{max-width:640px;width:100%;height:auto;border-radius:12px;border:1px solid var(--borde)}}
h2.bloque-titulo{{border-bottom:2px solid var(--borde);padding-bottom:.3rem;margin-top:2.6rem;scroll-margin-top:4rem}}
section.capitulo{{scroll-margin-top:4rem}}
section.capitulo>h3{{background:var(--tarjeta);border:1px solid var(--borde);border-radius:10px;
 padding:.7rem 1rem;margin-top:1.8rem}}
a{{color:var(--acento);overflow-wrap:anywhere}}
a.fuente{{text-decoration:none;font-size:.8em;opacity:.6}}
.tabla{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.9rem}}
th,td{{border:1px solid var(--borde);padding:.45rem .6rem;text-align:left;vertical-align:top}}
th{{background:var(--tarjeta)}}
main img{{max-width:100%;height:auto;border-radius:10px;border:1px solid var(--borde)}}
pre{{overflow-x:auto;background:var(--tarjeta);border:1px solid var(--borde);border-radius:8px;padding:.8rem}}
code{{background:var(--tarjeta);padding:.05rem .3rem;border-radius:4px}}
blockquote{{border-left:3px solid var(--acento);margin-left:0;padding-left:1rem;opacity:.9}}
.falta{{color:#c0392b;font-style:italic}}
footer{{text-align:center;padding:1.5rem 1rem;border-top:1px solid var(--borde)}}
#indice-btn{{display:none}}
@media (max-width:760px){{
 nav{{display:none;position:fixed;left:0;top:3.2rem;z-index:9;background:var(--fondo);
  border-right:1px solid var(--borde);width:80vw;max-width:310px}}
 nav.abierto{{display:block}} #indice-btn{{display:inline-block}}
 header .titulo{{font-size:.95em}}
}}
</style></head><body>
<header>
<button id="indice-btn" aria-label="Abrir índice">☰</button>
<span class="titulo">🧵 Curso de impresión 3D</span>
<span class="version">v{VERSION}</span>
<button id="menos" aria-label="Reducir tamaño">A−</button>
<button id="mas" aria-label="Ampliar tamaño">A+</button>
<button id="instalar" aria-label="Instalar la aplicación" hidden>📲</button>
<button id="tema" aria-label="Cambiar tema">🌙</button>
</header>
<div class="layout">
<nav id="indice">
<input id="buscador" type="search" placeholder="Buscar en el índice…" aria-label="Buscar en el índice">
{chr(10).join(nav)}
</nav>
<main>
<h1>Curso de introducción a la impresión y el diseño 3D</h1>
<p><img class="portada" src="{portada}" alt="Portada del curso de impresión 3D"></p>
<p><strong>José Antonio Vacas · @javacasm</strong> · Curso práctico para aprender a diseñar en 3D
y a trabajar con impresoras 3D, con software abierto. {len(capitulos)} documentos en una sola
página: usa el índice de la izquierda (☰ en el móvil) o el buscador para saltar a cada capítulo.
El ✎ junto a cada título abre su Markdown en GitHub.</p>
<p>Fuentes en <a href="{REPO}" target="_blank" rel="noopener">github.com/javacasm/curso3D</a> ·
Licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">CC BY-SA 4.0</a></p>
{chr(10).join(cuerpo)}
</main>
</div>
<footer>Curso de impresión y diseño 3D · José Antonio Vacas (@javacasm) · CC BY-SA 4.0 ·
Web v{VERSION} ({FECHA}), generada desde los Markdown del repositorio</footer>
<script>
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
let avisoInstalar = null;
addEventListener("beforeinstallprompt", e => {{
  e.preventDefault(); avisoInstalar = e;
  document.getElementById("instalar").hidden = false;
}});
document.getElementById("instalar").onclick = async () => {{
  if (!avisoInstalar) return;
  avisoInstalar.prompt(); await avisoInstalar.userChoice;
  avisoInstalar = null; document.getElementById("instalar").hidden = true;
}};
const raiz=document.documentElement;
if(localStorage.getItem('curso3d-tema')==='oscuro'){{raiz.classList.add('oscuro');document.getElementById('tema').textContent='☀️';}}
let tam=parseFloat(localStorage.getItem('curso3d-tam')||'1');
function aplicaTam(){{document.body.style.fontSize=(tam*100)+'%';localStorage.setItem('curso3d-tam',tam);}}
aplicaTam();
document.getElementById('tema').onclick=e=>{{
  const oscuro=raiz.classList.toggle('oscuro');
  e.target.textContent=oscuro?'☀️':'🌙';
  localStorage.setItem('curso3d-tema',oscuro?'oscuro':'claro');}};
document.getElementById('mas').onclick=()=>{{tam=Math.min(1.5,tam+0.1);aplicaTam();}};
document.getElementById('menos').onclick=()=>{{tam=Math.max(0.8,tam-0.1);aplicaTam();}};
const nav=document.getElementById('indice');
document.getElementById('indice-btn').onclick=()=>nav.classList.toggle('abierto');
nav.addEventListener('click',e=>{{if(e.target.tagName==='A')nav.classList.remove('abierto');}});
document.getElementById('buscador').addEventListener('input',e=>{{
  const q=e.target.value.toLowerCase();
  nav.querySelectorAll('a').forEach(a=>{{
    a.style.display=a.textContent.toLowerCase().includes(q)?'':'none';}});
  nav.querySelectorAll('.bloque').forEach(b=>b.style.display=q?'none':'');}});
</script>
</body></html>
"""

salida = ROOT / "docs" / "index.html"
salida.parent.mkdir(exist_ok=True)
salida.write_text(pagina, encoding="utf-8")
manifiesto = {
    "name": "Curso de impresión y diseño 3D",
    "short_name": "Curso 3D",
    "description": "Curso de introducción a la impresión y el diseño 3D, de José Antonio Vacas (@javacasm).",
    "lang": "es",
    "start_url": ".",
    "scope": ".",
    "display": "standalone",
    "background_color": "#0e3a45",
    "theme_color": "#0e3a45",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
(salida.parent / "manifest.webmanifest").write_text(
    __import__("json").dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8")
sw = """const CACHE = "curso3d-v""" + VERSION + """";
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll([".", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"])).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).then(r => {
    const copia = r.clone();
    caches.open(CACHE).then(c => c.put(e.request, copia));
    return r;
  }).catch(() => caches.match(e.request)));
});
"""
(salida.parent / "sw.js").write_text(sw, encoding="utf-8")
print(f"{len(capitulos)} capítulos -> {salida} ({salida.stat().st_size//1024} KB)")
