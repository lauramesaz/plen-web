#!/usr/bin/env python3
"""Arma las páginas de Plen (header y footer compartidos). Uso: python3 build.py"""
import hashlib, json, re
from pathlib import Path

RAIZ = Path(__file__).parent
# Dirección pública de la web (GitHub Pages, sin dominio propio todavía). Si llega dominio, cambiar solo esta línea.
BASE = 'https://lauramesaz.github.io/plen-web/'
INSTAGRAM = 'https://www.instagram.com/plen.wellness/'
HOY = '2026-11-30'  # fecha real del último cambio de contenido (sitemap y dateModified)
SITEMAP = []  # (archivo, lastmod) de las páginas indexables; lo llena pagina()
FLECHA = '<svg class="flecha" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
MAS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 5v14M5 12h14"/></svg>'
# Render del frasco real (vidrio ámbar + etiqueta de PLEN MAGNESIUM CURVAS 2.ai). PENDIENTE: foto real de estudio.
FRASCO = 'assets/img/frasco.jpg'
# Sello de la etiqueta: aro + WELLNESS / HEALTHY + destello de rayos finos con 4 puntos
SELLO = ('<svg class="sello" viewBox="0 0 200 200" aria-hidden="true"><defs><path id="sello-arriba" d="M 36,100 A 64,64 0 0 1 164,100"/><path id="sello-abajo" d="M 22,100 A 78,78 0 0 0 178,100"/></defs>'
         '<circle class="aro" cx="100" cy="100" r="96"/><text><textPath href="#sello-arriba" startOffset="50%" text-anchor="middle">WELLNESS</textPath></text>'
         '<text><textPath href="#sello-abajo" startOffset="50%" text-anchor="middle">HEALTHY</textPath></text><circle class="punto" cx="22" cy="100" r="2.2"/><circle class="punto" cx="178" cy="100" r="2.2"/>'
         '<g class="destello"><line class="rayo" x1="100.00" y1="92.52" x2="100.00" y2="56.00"/><line class="rayo" x1="102.86" y1="93.09" x2="105.05" y2="87.80"/><line class="rayo" x1="105.29" y1="94.71" x2="113.07" y2="86.93"/><line class="rayo" x1="106.91" y1="97.14" x2="112.20" y2="94.95"/><line class="rayo" x1="107.48" y1="100.00" x2="127.28" y2="100.00"/><line class="rayo" x1="106.91" y1="102.86" x2="112.20" y2="105.05"/><line class="rayo" x1="105.29" y1="105.29" x2="113.07" y2="113.07"/><line class="rayo" x1="102.86" y1="106.91" x2="105.05" y2="112.20"/><line class="rayo" x1="100.00" y1="107.48" x2="100.00" y2="144.00"/><line class="rayo" x1="97.14" y1="106.91" x2="94.95" y2="112.20"/><line class="rayo" x1="94.71" y1="105.29" x2="86.93" y2="113.07"/><line class="rayo" x1="93.09" y1="102.86" x2="87.80" y2="105.05"/><line class="rayo" x1="92.52" y1="100.00" x2="72.72" y2="100.00"/><line class="rayo" x1="93.09" y1="97.14" x2="87.80" y2="94.95"/><line class="rayo" x1="94.71" y1="94.71" x2="86.93" y2="86.93"/><line class="rayo" x1="97.14" y1="93.09" x2="94.95" y2="87.80"/><circle class="punto" cx="118.67" cy="81.33" r="1.98"/><circle class="punto" cx="118.67" cy="118.67" r="1.98"/><circle class="punto" cx="81.33" cy="118.67" r="1.98"/><circle class="punto" cx="81.33" cy="81.33" r="1.98"/></g></svg>')


def versionar(texto):
    """Añade ?v=<huella> a fotos, CSS y JS para que ningún navegador muestre una copia vieja al cambiarlos."""
    def huella(m):
        ruta = RAIZ / m.group(0)
        return m.group(0) + '?v=' + hashlib.md5(ruta.read_bytes()).hexdigest()[:8] if ruta.exists() else m.group(0)
    return re.sub(r'(?:assets|marca)/[\w./-]+\.(?:jpg|png|webp|css|js)(?![?\w])', huella, texto)

def url_de(archivo):
    return BASE if archivo == 'index.html' else BASE + archivo


# Ficha de la marca para Google y las IA (la misma en todas las páginas)
ORGANIZACION = {
    '@type': 'Organization', '@id': BASE + '#organizacion', 'name': 'Plen Wellness', 'alternateName': 'Plen',
    'url': BASE, 'logo': BASE + 'marca/logo-plen.png',
    'description': 'Marca colombiana de bienestar. Su primer producto es Magnesio + Zinc: un alimento de gelatina con centro líquido con bisglicinato de magnesio y bisglicinato de zinc (registro sanitario NSA-4231-2026).',
    'slogan': 'Bienestar, sin ruido.', 'areaServed': {'@type': 'Country', 'name': 'Colombia'},
    'sameAs': [INSTAGRAM],
}
SITIO = {'@type': 'WebSite', '@id': BASE + '#sitio', 'name': 'Plen Wellness', 'url': BASE, 'inLanguage': 'es-CO', 'publisher': {'@id': BASE + '#organizacion'}}


def migas_ld(*pasos):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': url_de(a)} for i, (n, a) in enumerate(pasos)]}


def pagina(archivo, titulo, descripcion, cuerpo, pagina_id='', actual='', esquema=(), indexar=True, lastmod=HOY):
    canonica = url_de(archivo)
    grafo = [ORGANIZACION, SITIO, *esquema]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, indent=1)
    robots = '' if indexar else '\n<meta name="robots" content="noindex, follow">'
    if indexar:
        SITEMAP.append((archivo, lastmod))
    def nav(href, txt):
        cur = ' aria-current="page"' if href == actual else ''
        return f'<a href="{href}"{cur}>{txt}</a>'
    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">{robots}
<link rel="canonical" href="{canonica}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Plen Wellness">
<meta property="og:locale" content="es_CO">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{canonica}">
<meta property="og:image" content="{BASE}assets/img/frasco.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAFA">
<link rel="icon" type="image/png" sizes="64x64" href="marca/favicon-64.png">
<link rel="icon" type="image/png" sizes="32x32" href="marca/favicon-32.png">
<link rel="apple-touch-icon" href="marca/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Montserrat:wght@300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/plen.css">
<script src="assets/plen.js" defer></script>
<script type="application/ld+json">
{ld}
</script>
</head>
<body data-pagina="{pagina_id}">
<div class="aurora" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="refraccion" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="7" result="n"/><feGaussianBlur in="n" stdDeviation="2" result="b"/><feDisplacementMap in="SourceGraphic" in2="b" scale="38" xChannelSelector="R" yChannelSelector="G"/></filter><filter id="lente" x="0" y="0" width="44" height="44" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feImage href="assets/lente-mapa.png" x="0" y="0" width="44" height="44" preserveAspectRatio="none" result="m"/><feDisplacementMap in="SourceGraphic" in2="m" scale="17" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
<div class="lente" aria-hidden="true"><span class="lente__brillo"></span></div><div class="estela" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div class="anuncio">Envío gratis desde $150.000 a toda Colombia</div>
<header class="header"><div class="env header__in">
  <nav class="nav">{nav('tienda.html','Tienda')}{nav('magnesio.html','Magnesio')}{nav('index.html#filosofia','Nosotros')}</nav>
  <button class="icono-btn menu-btn" data-menu aria-label="Menú"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M4 8h16M4 16h11"/></svg></button>
  <a class="logo" href="index.html" aria-label="Plen Wellness, inicio"><img src="marca/logo-plen.png" alt="Plen Wellness"></a>
  <div class="acciones">
    <button class="icono-btn" data-abrir-carrito aria-label="Abrir bolsa"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg><span class="burbuja" data-contador>0</span></button>
  </div>
</div></header>
<div class="menu-movil">
  <button class="icono-btn cerrar" data-menu aria-label="Cerrar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  <a href="index.html">Inicio</a><a href="tienda.html">Tienda</a><a href="magnesio.html"><em>Magnesio</em></a><a href="index.html#filosofia">Nosotros</a>
</div>
<main>
{cuerpo}
</main>
<footer class="boletin"><div class="env">
  <div class="boletin__grid">
    <h2 class="display">Bienestar, <em>sin ruido.</em></h2>
    <div><p style="margin-bottom:18px;opacity:.8">Lanzamientos, rituales y 10% en tu primera compra.</p>
      <form class="form-linea" data-boletin><input type="email" required placeholder="Tu correo" aria-label="Tu correo"><button>Suscribirme</button></form>
      <p class="nota-legal">Al suscribirte aceptas nuestra política de datos.</p></div>
  </div>
  <div class="footer__grid">
    <div><img class="footer__logo" src="marca/logo-plen-claro.png" alt="Plen Wellness"><p style="opacity:.6;max-width:280px;font-size:14px">Bienestar esencial, formulado con intención. Hecho en Colombia.</p></div>
    <div><h4>Tienda</h4><a href="magnesio.html">Magnesio</a><a href="tienda.html">Todos los productos</a><a href="tienda.html#pronto">Próximamente</a></div>
    <div><h4>Ayuda</h4><a href="#">Envíos y entregas</a><a href="#">Cambios y devoluciones</a><a href="preguntas-frecuentes.html">Preguntas frecuentes</a><a href="#">Contacto</a></div>
    <div><h4>Plen</h4><a href="que-es-plen.html">¿Qué es Plen?</a><a href="guia-magnesio-zinc.html">Guía: magnesio y zinc</a><a href="{INSTAGRAM}" rel="noopener" target="_blank">Instagram</a><a href="#">TikTok</a><a href="#">Términos y condiciones</a></div>
  </div>
  <div class="footer__base"><span>© 2026 Plen Wellness · Magnesio + Zinc: registro sanitario NSA-4231-2026</span>
    <div class="pagos"><span>Visa</span><span>Mastercard</span><span>PSE</span><span>Nequi</span></div></div>
</div></footer>
</body>
</html>
'''
    html = versionar(html)
    (RAIZ / archivo).write_text(html, encoding='utf-8')
    print('✓', archivo)


def tarjeta_magnesio(extra=''):
    return f'''<article class="prod rev {extra}">
      <a class="prod__img" href="magnesio.html"><img src="{FRASCO}" alt="Magnesio + Zinc Plen Wellness" loading="lazy"><span class="prod__tag glass">Nuevo</span></a>
      <button class="prod__add" data-agregar="magnesio" aria-label="Agregar magnesio a la bolsa">{MAS}</button>
      <div class="prod__info"><div><h3>Magnesio + Zinc</h3><p>Bisglicinato · 100 unidades</p></div><span class="p">$89.000</span></div>
    </article>'''


def tarjeta_pronto(nombre, desc, extra=''):
    return f'''<article class="prod prod--pronto rev {extra}">
      <a class="prod__img" href="#" data-pronto><div class="frasco-sil"><span>{nombre.split()[0]}</span></div><span class="prod__tag glass">Muy pronto</span></a>
      <div class="prod__info"><div><h3>{nombre}</h3><p>{desc}</p></div><span class="p suave">—</span></div>
    </article>'''


PRONTO = [('Omega 3', 'Aceite de pescado'), ('Colágeno', 'Hidrolizado'), ('Vitamina D3 + K2', 'Gotas'),
          ('Ashwagandha', 'Adaptógeno'), ('Creatina', 'Monohidrato'), ('Probiótico', '10 cepas')]

ICONOS = {
    'musculo': '<svg viewBox="0 0 40 40"><path d="M8 26c4-10 10-14 16-14 4 0 7 2 8 5"/><path d="M8 26c6 3 14 3 20-2"/><circle cx="20" cy="20" r="17"/></svg>',
    'calma': '<svg viewBox="0 0 40 40"><path d="M26 8a13 13 0 1 0 6 18A11 11 0 0 1 26 8z"/></svg>',
    'absorcion': '<svg viewBox="0 0 40 40"><path d="M20 5c6 8 10 13 10 19a10 10 0 0 1-20 0c0-6 4-11 10-19z"/><path d="M15 25a5 5 0 0 0 5 5"/></svg>',
    'energia': '<svg viewBox="0 0 40 40"><path d="M20 4v10M20 26v10M4 20h10M26 20h10M9 9l6 6M25 25l6 6M31 9l-6 6M15 25l-6 6"/></svg>',
    'defensas': '<svg viewBox="0 0 40 40"><path d="M20 5l12 5v9c0 8-5 13-12 16C13 32 8 27 8 19v-9z"/><path d="M15 20l4 4 7-8"/></svg>',
    'dia': '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="15"/><path d="M20 11v9l6 4"/></svg>',
    'registro': '<svg viewBox="0 0 40 40"><rect x="9" y="6" width="22" height="28" rx="3"/><path d="M14 14h12M14 20h12M14 26h7"/></svg>',
}

# ------------------------------------------------------------------ INICIO
inicio = f'''
<section class="hero"><div class="env hero__grid">
  <div class="hero__txt">
    <p class="eyebrow rev">Nuevo · Magnesio + zinc</p>
    <h1 class="display rev d1">El ritual<span class="fina"><em>que tu cuerpo</em></span>te pedía</h1>
    <p class="rev d2">Bienestar esencial, formulado con intención. Empezamos por dos minerales que tu cuerpo usa todos los días: magnesio y zinc.</p>
    <div class="hero__cta rev d3"><a class="btn" href="magnesio.html">Comprar ahora {FLECHA}</a><a class="btn btn--glass" href="#filosofia">Conocer Plen</a></div>
  </div>
  <div class="hero__foto rev d1">
    <div class="arco"><img src="{FRASCO}" alt="Frasco de magnesio Plen Wellness"></div>
    {SELLO}
    <div class="gota gota--capsula" aria-hidden="true"></div><div class="gota gota--esfera" aria-hidden="true"></div>
    <div class="chip-flota glass"><b>100 unidades</b>Una al día, con un vaso de agua o tu bebida preferida.</div>
  </div>
</div><span class="scroll-v">Desliza</span></section>

<div class="cinta" aria-hidden="true"><div class="cinta__pista">
  {''.join('<span>Nuevo</span><span><i>magnesio + zinc</i></span><span>Bisglicinato</span><span>Una al día</span><span>Hecho en Colombia</span><span><i>bienestar, sin ruido</i></span>' for _ in range(4))}
</div></div>

<section class="sec"><div class="insignia rev"><div class="insignia__grid">
  <div class="capsula"><img src="assets/img/mano.jpg" alt="Mano sosteniendo una unidad de Plen Magnesio + Zinc" loading="lazy"></div>
  <div>
    <p class="eyebrow">Fórmula insignia · 01</p>
    <h2 class="display">Magnesio <em>+&nbsp;zinc</em></h2>
    <p>Bisglicinato de zinc y bisglicinato de magnesio: minerales unidos a glicina, un aminoácido. En una pequeña unidad de gelatina con centro líquido, una al día.</p>
    <ul class="lista-check"><li>Magnesio y zinc en forma bisglicinato</li><li>Contribuye al funcionamiento normal de los músculos</li><li>Una unidad al día</li><li>Registro sanitario NSA-4231-2026</li></ul>
    <div class="precio">$89.000 <small>100 unidades · 60 g</small></div>
    <div class="hero__cta"><button class="btn" data-agregar="magnesio">Agregar a la bolsa</button><a class="btn btn--glass" href="magnesio.html">Ver detalles</a></div>
  </div>
</div></div></section>

<section class="sec" style="padding-top:0"><div class="env">
  <div class="sec__cab"><h2 class="display rev">Por qué <em>magnesio</em></h2><p class="suave rev" style="max-width:360px">Participa en más de 300 procesos del cuerpo, y no siempre lo obtenemos de la comida.</p></div>
  <div class="beneficios">
    <div class="beneficio glass rev">{ICONOS['musculo']}<h3>Músculo</h3><p>El magnesio contribuye al funcionamiento normal de los músculos.</p></div>
    <div class="beneficio glass rev d1">{ICONOS['calma']}<h3>Calma</h3><p>El magnesio contribuye al funcionamiento normal del sistema nervioso.</p></div>
    <div class="beneficio glass rev d2">{ICONOS['energia']}<h3>Energía</h3><p>El magnesio contribuye a disminuir el cansancio y la fatiga.</p></div>
    <div class="beneficio glass rev d3">{ICONOS['defensas']}<h3>Defensas</h3><p>El zinc contribuye al funcionamiento normal del sistema inmunitario.</p></div>
  </div>
</div></section>

<section class="sec" id="filosofia" style="padding-top:0"><div class="env filo">
  <div class="filo__fotos rev"><div class="f1"><img src="assets/img/polvo.jpg" alt="Unidades de gelatina con centro líquido junto a magnesio en polvo" loading="lazy"></div><div class="f2"><img src="assets/img/mano.jpg" alt="" loading="lazy"></div></div>
  <div>
    <p class="eyebrow rev">Nuestra filosofía</p>
    <h2 class="display rev d1">Menos, <em>pero mejor</em></h2>
    <p class="rev d2">Plen nace de una idea sencilla: tu bienestar no necesita más ruido, necesita lo esencial bien hecho. Pocos ingredientes, las mejores formas, dosis honestas.</p>
    <p class="rev d2">Sin promesas milagrosas. Solo un ritual diario que se siente bien.</p>
    <div class="cifras rev d3"><div><b>02</b><span>Minerales clave</span></div><div><b>100</b><span>Unidades</span></div><div><b>01</b><span>Al día</span></div></div>
  </div>
</div></section>

<section class="editorial rev"><img src="assets/img/mar.jpg" alt="Mujer frente al mar" loading="lazy">
  <div class="editorial__txt"><div class="panel-glass glass"><p class="eyebrow">Plen Wellness</p><h2 class="display">el bienestar<br><em>es libertad</em></h2></div><a class="btn btn--glass" href="magnesio.html">Empieza tu ritual {FLECHA}</a></div>
</section>

<section class="sec"><div class="env">
  <div class="sec__cab"><h2 class="display rev">La <em>colección</em></h2><a class="aviso-link rev" href="tienda.html">Ver todo</a></div>
  <div class="productos">
    {tarjeta_magnesio()}
    {tarjeta_pronto(*PRONTO[0], 'd1')}
    {tarjeta_pronto(*PRONTO[1], 'd2')}
    {tarjeta_pronto(*PRONTO[2], 'd3')}
  </div>
</div></section>

<section class="sec" style="padding-top:0"><div class="env">
  <div class="sec__cab"><h2 class="display rev">Tu <em>ritual</em></h2></div>
  <div class="pasos">
    <div class="paso rev"><h3>Pide</h3><p>Elige compra única o suscríbete y ahorra 15% en cada envío.</p></div>
    <div class="paso rev d1"><h3>Recibe</h3><p>Te llega a casa en 2 a 5 días hábiles, en cualquier ciudad de Colombia.</p></div>
    <div class="paso rev d2"><h3>Disfruta</h3><p>Una unidad al día con un vaso de agua o tu bebida preferida. La constancia es la clave.</p></div>
  </div>
</div></section>
'''
pagina('index.html', 'Plen Wellness · Bienestar esencial', 'Plen Wellness, hecho en Colombia. Compra Magnesio + Zinc bisglicinato: 100 unidades de gelatina con centro líquido, una al día, con envío a todo el país.', inicio, 'inicio')

# ------------------------------------------------------------------ TIENDA
tienda = f'''
<section class="sec" style="padding-top:clamp(40px,6vw,80px)"><div class="env">
  <p class="eyebrow rev">Tienda</p>
  <div class="sec__cab"><h1 class="display rev d1" style="font-size:clamp(56px,8vw,120px)">Todo <em>Plen</em></h1><p class="suave rev" style="max-width:340px">Empezamos con lo esencial. Cada mes sumamos una nueva fórmula.</p></div>
  <div class="productos">{tarjeta_magnesio()}</div>
  <div class="sec__cab" id="pronto" style="margin-top:clamp(70px,9vw,120px)"><h2 class="display rev">Muy <em>pronto</em></h2></div>
  <div class="productos">{''.join(tarjeta_pronto(n, d, f'd{i % 4}') for i, (n, d) in enumerate(PRONTO))}</div>
  <div class="sec__cab" id="aprende" style="margin-top:clamp(70px,9vw,120px)"><h2 class="display rev">Antes de <em>elegir</em></h2><p class="suave rev" style="max-width:340px">Lo que necesitas saber, con fuentes abiertas.</p></div>
  <div class="pasos">
    <div class="paso rev"><h3>¿Qué es Plen?</h3><p>Quiénes somos, qué vendemos y qué significa nuestro registro sanitario.</p><p style="margin-top:14px"><a class="aviso-link" href="que-es-plen.html">Conocer Plen</a></p></div>
    <div class="paso rev d1"><h3>Guía: magnesio y zinc</h3><p>Qué es el bisglicinato, cuánto necesita un adulto y qué dicen los estudios.</p><p style="margin-top:14px"><a class="aviso-link" href="guia-magnesio-zinc.html">Leer la guía</a></p></div>
    <div class="paso rev d2"><h3>Preguntas frecuentes</h3><p>Cómo se toma, qué es un alimento con registro NSA y por qué gelatina con centro líquido.</p><p style="margin-top:14px"><a class="aviso-link" href="preguntas-frecuentes.html">Ver preguntas</a></p></div>
  </div>
</div></section>
'''
pagina('tienda.html', 'Tienda · Plen Wellness', 'Todos los productos Plen Wellness.', tienda, 'tienda', 'tienda.html',
       esquema=[migas_ld(('Inicio', 'index.html'), ('Tienda', 'tienda.html'))])

# ------------------------------------------------------------------ PRODUCTO
CHIPS = [('musculo', 'Músculo y nervios'), ('absorcion', 'Bisglicinato'), ('dia', 'Una al día'), ('registro', 'NSA-4231-2026')]
producto = f'''
<div class="env"><nav class="migas"><a href="index.html">Inicio</a> / <a href="tienda.html">Tienda</a> / Magnesio + Zinc</nav>
<section class="pdp">
  <div class="galeria">
    <div class="miniaturas">
      <button class="si" data-src="{FRASCO}"><img src="{FRASCO}" alt="Frasco"></button>
      <button data-src="assets/img/frasco-luz.jpg"><img src="assets/img/frasco-luz.jpg" alt="Frasco con luz de ventana"></button>
      <button data-src="assets/img/polvo.jpg"><img src="assets/img/polvo.jpg" alt="Unidades de gelatina con centro líquido"></button>
      <button data-src="assets/img/mano.jpg"><img src="assets/img/mano.jpg" alt="Una unidad en la mano"></button>
    </div>
    <div class="foto-grande"><img src="{FRASCO}" alt="Frasco de Magnesio + Zinc bisglicinato Plen Wellness"></div>
  </div>
  <div class="pdp__info">
    <p class="eyebrow">Alimento de gelatina con centro líquido</p>
    <h1 class="display">Magnesio <em>+&nbsp;zinc</em></h1>
    <p class="pdp__sub">Bisglicinato de zinc | bisglicinato de magnesio. 100 unidades de gelatina con centro líquido, una al día.</p>
    <div class="chips">{''.join(f'<div>{ICONOS[i]}{t}</div>' for i, t in CHIPS)}</div>
    <div class="opciones">
      <label class="opcion glass"><input type="radio" name="plan" value="suscripcion" checked>
        <div><b>Suscríbete y ahorra</b><small>Llega antes de que se acabe el tuyo · Pausa o cancela cuando quieras</small><span class="ahorro" style="display:inline-block;margin-top:10px">Ahorra 15%</span></div>
        <div class="val"><s>$89.000</s>$75.650</div></label>
      <label class="opcion glass"><input type="radio" name="plan" value="unica">
        <div><b>Compra única</b><small>Un frasco, sin compromiso</small></div>
        <div class="val">$89.000</div></label>
    </div>
    <div class="comprar">
      <div class="cant"><button data-cmenos aria-label="Menos">−</button><span data-cant>1</span><button data-cmas aria-label="Más">+</button></div>
      <button class="btn" data-comprar>Agregar · <span data-precio-btn>$75.650</span></button>
    </div>
    <p class="garantias">Envío gratis desde $150.000 · Pago seguro · Tarjeta, PSE y Nequi</p>
    <div class="acordeon">
      <details open><summary>Qué incluye <span class="mas"></span></summary><div class="resp">1 frasco de vidrio ámbar con 100 unidades de gelatina con centro líquido (60 g), con bisglicinato de zinc y bisglicinato de magnesio. Rinde 100 días, a una unidad al día.</div></details>
      <details><summary>Beneficios <span class="mas"></span></summary><div class="resp"><ul><li>El magnesio contribuye al funcionamiento normal de los músculos.</li><li>El magnesio contribuye al funcionamiento normal del sistema nervioso.</li><li>El magnesio contribuye a disminuir el cansancio y la fatiga.</li><li>El zinc contribuye al funcionamiento normal del sistema inmunitario.</li><li>Minerales en forma bisglicinato (unidos a glicina).</li></ul><p style="margin-top:10px;font-size:13px">Como parte de una alimentación variada y equilibrada y un estilo de vida saludable.</p></div></details>
      <details><summary>Cómo tomarlo <span class="mas"></span></summary><div class="resp">Toma 1 unidad al día con un vaso de agua o tu bebida preferida. Guárdalo en un lugar fresco y seco, protegido de la luz solar directa.</div></details>
      <details><summary>Ingredientes <span class="mas"></span></summary><div class="resp">
        <p>Gelatina con centro líquido, agua purificada, humectante glicerina, color (E 150a), bisglicinato de zinc, bisglicinato de magnesio.</p>
        <table class="tabla-nut" style="margin-top:12px"><tr><td>Presentación</td><td>Alimento de gelatina con centro líquido</td></tr><tr><td>Contenido neto</td><td>100 unidades · 60 g</td></tr><tr><td>Porciones por envase</td><td>100</td></tr><tr><td>Modo de uso</td><td>1 unidad al día</td></tr></table>
        <p style="margin-top:12px;font-size:13px">Registro sanitario NSA-4231-2026 · Elaborado por PRAME S.A.S. para OSANA NUTRACEUTICA, Sabaneta (Colombia).</p></div></details>
      <details><summary>Advertencias <span class="mas"></span></summary><div class="resp">Este producto es un alimento y debe comercializarse como tal. No usar si el sello de seguridad está roto o no lo tiene. Consulta a tu médico si estás en embarazo, lactancia o tomas medicamentos. Mantener fuera del alcance de los niños.</div></details>
    </div>
  </div>
</section></div>

<div class="cinta" aria-hidden="true" style="margin-top:60px"><div class="cinta__pista">
  {''.join('<span>Músculo</span><span><i>calma</i></span><span>Energía</span><span>Bisglicinato</span><span><i>una al día</i></span>' for _ in range(4))}
</div></div>

<section class="sec"><div class="env">
  <div class="sec__cab"><h2 class="display rev">Preguntas <em>frecuentes</em></h2></div>
  <div class="faq">
    <details class="rev"><summary>¿Cuándo es mejor tomarlo? <span class="mas"></span></summary><p class="resp">Muchas personas lo prefieren en la noche, como parte de su rutina antes de dormir. Lo importante es tomarlo todos los días.</p></details>
    <details class="rev"><summary>¿Qué es un alimento de gelatina con centro líquido? <span class="mas"></span></summary><p class="resp">Es la presentación de Plen: una pequeña unidad de gelatina con el centro líquido, que tomas con un vaso de agua o tu bebida preferida. Es un alimento, con registro sanitario NSA-4231-2026.</p></details>
    <details class="rev"><summary>¿Por qué bisglicinato? <span class="mas"></span></summary><p class="resp">El bisglicinato es el mineral unido a glicina, un aminoácido. Es una de las formas de magnesio y zinc más usadas hoy, y suele sentarle bien al estómago.</p></details>
    <details class="rev"><summary>¿Cómo funciona la suscripción? <span class="mas"></span></summary><p class="resp">Cada frasco rinde 100 días. Te llega uno nuevo antes de que se acabe el tuyo, con 15% de descuento. Puedes pausar, cambiar la fecha o cancelar cuando quieras, sin costo.</p></details>
    <details class="rev"><summary>¿Cuánto se demora el envío? <span class="mas"></span></summary><p class="resp">De 2 a 5 días hábiles a cualquier ciudad de Colombia. Envío gratis en compras desde $150.000.</p></details>
  </div>
  <p style="text-align:center;margin-top:36px"><a class="aviso-link" href="preguntas-frecuentes.html">Todas las preguntas</a> &nbsp;·&nbsp; <a class="aviso-link" href="guia-magnesio-zinc.html">Guía: magnesio y zinc</a></p>
</div></section>

<section class="sec" style="padding-top:0"><div class="env">
  <div class="sec__cab"><h2 class="display rev">También <em>te va a gustar</em></h2><a class="aviso-link" href="tienda.html#pronto">Ver próximos</a></div>
  <div class="productos">{''.join(tarjeta_pronto(n, d, f'd{i}') for i, (n, d) in enumerate(PRONTO[:4]))}</div>
</div></section>

<div class="barra-fija glass"><span>Magnesio + Zinc · <span data-precio-btn>$75.650</span></span><button class="btn" data-comprar>Agregar</button></div>
'''
PRODUCTO_LD = {
    '@type': 'Product', '@id': BASE + 'magnesio.html#producto', 'name': 'Magnesio + Zinc Plen Wellness',
    'url': BASE + 'magnesio.html', 'image': [BASE + 'assets/img/frasco.jpg', BASE + 'assets/img/frasco-luz.jpg'],
    'description': 'Alimento de gelatina con centro líquido con bisglicinato de zinc y bisglicinato de magnesio. El magnesio contribuye al funcionamiento normal de los músculos y del sistema nervioso y a disminuir el cansancio y la fatiga; el zinc contribuye al funcionamiento normal del sistema inmunitario, como parte de una alimentación variada y equilibrada.',
    'category': 'Alimento de gelatina con centro líquido',
    'brand': {'@type': 'Brand', 'name': 'Plen Wellness'},
    'identifier': {'@type': 'PropertyValue', 'propertyID': 'Notificación sanitaria INVIMA (NSA)', 'value': 'NSA-4231-2026'},
    'manufacturer': {'@type': 'Organization', 'name': 'PRAME S.A.S.'},
    'countryOfOrigin': {'@type': 'Country', 'name': 'Colombia'},
    'additionalProperty': [{'@type': 'PropertyValue', 'name': 'Ingredientes', 'value': 'Gelatina con centro líquido, agua purificada, humectante glicerina, color (E 150a), bisglicinato de zinc, bisglicinato de magnesio.'}],
    'subjectOf': {'@id': BASE + 'guia-magnesio-zinc.html#articulo'},
}
pagina('magnesio.html', 'Magnesio + Zinc bisglicinato · Plen Wellness', 'Magnesio + Zinc bisglicinato Plen Wellness: 100 unidades de gelatina con centro líquido, una al día. Compra en línea con envío a toda Colombia.', producto, 'producto', 'magnesio.html',
       esquema=[PRODUCTO_LD, migas_ld(('Inicio', 'index.html'), ('Tienda', 'tienda.html'), ('Magnesio + Zinc', 'magnesio.html'))])

# ------------------------------------------------------------------ PEDIDO
pedido = '''
<div class="env"><nav class="migas"><a href="index.html">Inicio</a> / Finalizar compra</nav>
<section class="pedido">
  <form data-form-pedido>
    <h1 class="display">Finalizar <em>compra</em></h1>
    <div class="bloque glass"><h2>Contacto <span>01</span></h2><div class="campos">
      <div class="campo campo--ancho"><label for="nombre">Nombre completo</label><input id="nombre" name="nombre" required autocomplete="name"></div>
      <div class="campo"><label for="correo">Correo</label><input id="correo" name="correo" type="email" required autocomplete="email"></div>
      <div class="campo"><label for="celular">Celular</label><input id="celular" name="celular" type="tel" required autocomplete="tel"></div>
    </div></div>
    <div class="bloque glass"><h2>Envío <span>02</span></h2><div class="campos">
      <div class="campo"><label for="ciudad">Ciudad</label><input id="ciudad" name="ciudad" required autocomplete="address-level2"></div>
      <div class="campo"><label for="depto">Departamento</label><input id="depto" name="depto" required autocomplete="address-level1"></div>
      <div class="campo campo--ancho"><label for="direccion">Dirección</label><input id="direccion" name="direccion" required autocomplete="street-address" placeholder="Calle, número, apto o casa"></div>
    </div></div>
    <div class="bloque glass"><h2>Pago <span>03</span></h2><div class="metodos">
      <label class="metodo glass"><input type="radio" name="pago" value="Tarjeta" checked><svg viewBox="0 0 28 28"><rect x="3" y="6" width="22" height="16" rx="3"/><path d="M3 11h22"/></svg>Tarjeta</label>
      <label class="metodo glass"><input type="radio" name="pago" value="PSE"><svg viewBox="0 0 28 28"><path d="M4 11l10-6 10 6M6 11v9M11 11v9M17 11v9M22 11v9M4 23h20"/></svg>PSE</label>
      <label class="metodo glass"><input type="radio" name="pago" value="Nequi"><svg viewBox="0 0 28 28"><rect x="8" y="3" width="12" height="22" rx="3"/><path d="M12 21h4"/></svg>Nequi</label>
    </div></div>
    <button class="btn btn--ancho" style="height:60px">Pagar pedido</button>
    <p class="nota-demo">Vista de diseño: la pasarela de pago se conecta en el siguiente paso.</p>
  </form>
  <aside class="resumen glass"><h2>Tu pedido</h2><div data-resumen></div></aside>
</section></div>
'''
pagina('pedido.html', 'Finalizar compra · Plen Wellness', 'Finaliza tu pedido Plen Wellness.', pedido, 'pedido', indexar=False)


# ================================================================== PÁGINAS DE CONOCIMIENTO (30-nov-2026)
# Reglas: Plen es un ALIMENTO (nunca la palabra de la presentación blanda ni la de los productos dietarios),
# beneficios solo "contribuye a…", sin precio ni cantidad de unidades (la etiqueta nueva está en revisión con el laboratorio).
def L(href, txt):
    ext = ' rel="noopener" target="_blank"' if href.startswith('http') else ''
    return f'<a href="{href}" style="border-bottom:1px solid"{ext}>{txt}</a>'

def P(txt):
    return f'<p style="margin-bottom:16px;color:#3A3A38">{txt}</p>'

def H2(txt, ancla=''):
    a = f' id="{ancla}"' if ancla else ''
    return f'<h2 class="display"{a} style="font-size:clamp(30px,3.6vw,46px);margin:clamp(48px,6vw,72px) 0 18px">{txt}</h2>'

def LISTA(items, check=False):
    if check:
        return '<ul class="lista-check" style="margin:6px 0 18px">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
    return '<ul style="padding-left:20px;margin:0 0 18px;color:#3A3A38">' + ''.join(f'<li style="margin-bottom:8px">{i}</li>' for i in items) + '</ul>'

def TABLA(filas, cab=None):
    t = '<table class="tabla-nut" style="margin:8px 0 10px">'
    if cab:
        t += '<tr>' + ''.join(f'<td><b>{c}</b></td>' for c in cab) + '</tr>'
    t += ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in f) + '</tr>' for f in filas)
    return t + '</table>'

def ENCORTO(txt):
    return f'<div class="paso" style="margin:28px 0 8px"><h3>En corto</h3><p style="font-size:16.5px;color:#3A3A38">{txt}</p></div>'

def cabeza(eyebrow, titulo, migas):
    m = ' / '.join(f'<a href="{a}">{n}</a>' if a else n for n, a in migas)
    return f'''<div class="env"><nav class="migas">{m}</nav></div>
<section class="sec" style="padding-top:clamp(20px,4vw,48px)"><div class="env"><div class="faq">
  <p class="eyebrow">{eyebrow}</p>
  <h1 class="display" style="font-size:clamp(44px,6.4vw,92px);margin:18px 0 8px">{titulo}</h1>
  <p class="suave" style="font-size:13px;letter-spacing:.08em">Actualizado el 30 de noviembre de 2026</p>'''

PIE_ART = '</div></div></section>'

# Fuentes abiertas, revisadas el 30-nov-2026
F = {
    'lpi_mg': ('Linus Pauling Institute (Oregon State University). Magnesio. Centro de Información de Micronutrientes', 'https://lpi.oregonstate.edu/es/mic/minerales/magnesio'),
    'lpi_zn': ('Linus Pauling Institute (Oregon State University). Zinc. Centro de Información de Micronutrientes', 'https://lpi.oregonstate.edu/es/mic/minerales/zinc'),
    'efsa_mg': ('EFSA, Panel NDA (2015). Scientific Opinion on Dietary Reference Values for magnesium. EFSA Journal 13(7):4186', 'https://doi.org/10.2903/j.efsa.2015.4186'),
    'efsa_zn': ('EFSA, Panel NDA (2014). Scientific Opinion on Dietary Reference Values for zinc. EFSA Journal 12(10):3844', 'https://doi.org/10.2903/j.efsa.2014.3844'),
    'ue432': ('Reglamento (UE) n.º 432/2012 de la Comisión: lista de declaraciones de propiedades saludables autorizadas (anexo)', 'https://www.legislation.gov.uk/eur/2012/432/annex/adopted'),
    'schuette': ('Schuette SA, Lashner BA, Janghorbani M (1994). Bioavailability of magnesium diglycinate vs magnesium oxide in patients with ileal resection. JPEN 18(5):430-435', 'https://doi.org/10.1177/0148607194018005430'),
    'gandia': ('Gandia P y col. (2007). A bioavailability study comparing two oral formulations containing zinc (Zn bis-glycinate vs. Zn gluconate). Int J Vitam Nutr Res 77(4):243-248', 'https://doi.org/10.1024/0300-9831.77.4.243'),
    'mah': ('Mah J, Pitre T (2021). Revisión sistemática y metaanálisis: magnesio oral e insomnio en adultos mayores. BMC Complementary Medicine and Therapies 21:125', 'https://doi.org/10.1186/s12906-021-03297-z'),
    'res2674': ('Ministerio de Salud y Protección Social. Resolución 2674 de 2013, arts. 3, 37 y 41 (normograma del INVIMA)', 'https://normograma.invima.gov.co/compilacion/docs/resolucion_minsaludps_2674_2013.htm'),
    'invima304': ('INVIMA. Alerta sanitaria n.º 304-2025: producto fraudulento vendido como "Bisglicinato de magnesio"', 'https://www.invima.gov.co/alertas-sanitarias/bisglicinato-de-magnesio-yo-manesium-bisglycinate'),
}
def C(clave, n):
    return f'<sup><a href="#fuente-{clave}" style="border-bottom:1px solid">[{n}]</a></sup>'

def FUENTES(claves):
    lis = ''.join(f'<li id="fuente-{k}" style="margin-bottom:10px">{F[k][0]}. {L(F[k][1], F[k][1].replace("https://", ""))}</li>' for k in claves)
    return H2('Fuentes', 'fuentes') + P('Todas las fuentes son abiertas y se revisaron el 30 de noviembre de 2026.') + f'<ol style="padding-left:20px;color:#3A3A38;font-size:14px;overflow-wrap:anywhere">{lis}</ol>'

BENEFICIOS = ['El magnesio contribuye al funcionamiento normal de los músculos.',
              'El magnesio contribuye al funcionamiento normal del sistema nervioso.',
              'El magnesio contribuye a disminuir el cansancio y la fatiga.',
              'El zinc contribuye al funcionamiento normal del sistema inmunitario.']
NUESTRO_PRODUCTO = (f'Plen Magnesio + Zinc es un alimento de gelatina con centro líquido con bisglicinato de zinc y bisglicinato de magnesio, '
                    f'registro sanitario NSA-4231-2026, elaborado por PRAME S.A.S. para OSANA NUTRACEUTICA (Sabaneta, Colombia).')

# ------------------------------------------------------------------ ¿QUÉ ES PLEN?
ORDEN_GUIA = ['lpi_mg', 'lpi_zn', 'efsa_mg', 'efsa_zn', 'ue432', 'schuette', 'gandia', 'mah', 'res2674', 'invima304']
N = {k: i + 1 for i, k in enumerate(ORDEN_GUIA)}

que_es = cabeza('Plen Wellness', '¿Qué es <em>Plen?</em>', [('Inicio', 'index.html'), ('¿Qué es Plen?', '')]) + ENCORTO(
    'Plen Wellness es una marca colombiana de bienestar. Su primer producto es <b>Magnesio + Zinc</b>: un alimento de gelatina con centro líquido '
    'con bisglicinato de magnesio y bisglicinato de zinc, con registro sanitario NSA-4231-2026 del INVIMA, elaborado por PRAME S.A.S. para OSANA NUTRACEUTICA '
    'en Sabaneta. Se pide en línea, con envío a toda Colombia.') + H2('La ficha de Plen') + TABLA([
    ('Nombre', 'Plen Wellness (también "Plen")'),
    ('Qué es', 'Marca colombiana de bienestar'),
    ('Primer producto', L('magnesio.html', 'Magnesio + Zinc')),
    ('Presentación', 'Alimento de gelatina con centro líquido, en frasco de vidrio ámbar'),
    ('Ingredientes', 'Gelatina con centro líquido, agua purificada, humectante glicerina, color (E 150a), bisglicinato de zinc, bisglicinato de magnesio'),
    ('Registro sanitario', 'NSA-4231-2026 (notificación sanitaria de alimentos del INVIMA)'),
    ('Quién lo elabora', 'PRAME S.A.S. para OSANA NUTRACEUTICA, Sabaneta (Colombia)'),
    ('Dónde se pide', L('tienda.html', 'Tienda en línea de Plen') + ', con envío a toda Colombia'),
    ('Instagram', L(INSTAGRAM, '@plen.wellness')),
]) + H2('Qué significa "NSA" en la etiqueta') + P(
    f'En Colombia, todo alimento que se vende directamente al consumidor necesita una autorización del INVIMA según su riesgo en salud pública: '
    f'<b>notificación sanitaria (NSA)</b>, <b>permiso sanitario (PSA)</b> o <b>registro sanitario (RSA)</b>{C("res2674", 1)}. '
    f'La NSA es el número que autoriza fabricar y vender un alimento de menor riesgo y tiene una vigencia de diez años{C("res2674", 1)}. '
    f'Por eso Plen se presenta como lo que es: un alimento, y debe comercializarse como tal.') + H2('Lo que Plen promete, y lo que no') + P(
    'Plen nace de una idea sencilla: tu bienestar no necesita más ruido, necesita lo esencial bien hecho. Pocos ingredientes y las mejores formas. '
    'Los beneficios que comunicamos son solo estos, como parte de una alimentación variada y equilibrada y un estilo de vida saludable:') + LISTA(BENEFICIOS, check=True) + P(
    'Plen no es un medicamento, no trata ni cura enfermedades y no hace promesas milagrosas. Si estás en embarazo, lactancia o tomas medicamentos, consulta a tu médico.') + H2(
    'No confundir') + P('Plen Wellness no tiene relación con otras marcas, apps o productos de nombre parecido. Nuestra única tienda es esta web y nuestro Instagram es '
    + L(INSTAGRAM, '@plen.wellness') + '.') + H2('Sigue leyendo') + LISTA([
    L('guia-magnesio-zinc.html', 'Guía: magnesio y zinc en bisglicinato, qué es y qué dice la ciencia'),
    L('preguntas-frecuentes.html', 'Preguntas frecuentes sobre Plen'),
    L('magnesio.html', 'Plen Magnesio + Zinc')]) + FUENTES(['res2674']) + PIE_ART

pagina('que-es-plen.html', '¿Qué es Plen? · Plen Wellness', 'Plen Wellness es una marca colombiana de bienestar. Su primer producto es Magnesio + Zinc, un alimento de gelatina con centro líquido con registro sanitario NSA-4231-2026.',
       que_es, 'que-es', esquema=[
           {'@type': 'AboutPage', '@id': BASE + 'que-es-plen.html#pagina', 'url': BASE + 'que-es-plen.html', 'name': '¿Qué es Plen?', 'inLanguage': 'es-CO',
            'about': {'@id': BASE + '#organizacion'}, 'mainEntity': {'@id': BASE + '#organizacion'}, 'dateModified': HOY,
            'isPartOf': {'@id': BASE + '#sitio'}},
           migas_ld(('Inicio', 'index.html'), ('¿Qué es Plen?', 'que-es-plen.html'))])

# ------------------------------------------------------------------ GUÍA MAGNESIO Y ZINC
guia = cabeza('Guía · Con fuentes abiertas', 'Magnesio y zinc <em>en bisglicinato</em>', [('Inicio', 'index.html'), ('Guía: magnesio y zinc', '')]) + P(
    '<b>Qué es, para qué y qué dice la ciencia.</b> Esta guía habla de los nutrientes, no de un producto: lo que se sabe del magnesio, del zinc y de la forma bisglicinato, '
    'con el enlace a cada fuente para que lo compruebes.') + ENCORTO(
    f'El bisglicinato es un mineral unido a glicina, un aminoácido. El cuerpo usa el magnesio en más de 300 reacciones{C("lpi_mg", N["lpi_mg"])} y el zinc en muchas enzimas{C("gandia", N["gandia"])}. '
    f'Un adulto necesita de 310 a 420 mg de magnesio y de 8 a 11 mg de zinc al día según la referencia de EE. UU.{C("lpi_mg", N["lpi_mg"])}{C("lpi_zn", N["lpi_zn"])} '
    f'Dos estudios pequeños encontraron que la forma bisglicinato se absorbió igual o mejor que otras formas{C("schuette", N["schuette"])}{C("gandia", N["gandia"])}; '
    f'para el sueño, la evidencia todavía es de baja calidad{C("mah", N["mah"])}.') + H2('¿Qué es el bisglicinato?') + P(
    f'Es la forma en que el mineral viene unido a glicina, el aminoácido más pequeño. "Bis" quiere decir dos: dos moléculas de glicina por cada átomo de magnesio o de zinc. '
    f'A esta unión también se le llama quelato (por eso a veces lo verás como "magnesio quelado" o "diglicinato"){C("schuette", N["schuette"])}. '
    f'Es una de las formas en que se ofrecen hoy estos minerales, junto con el óxido, el citrato o el gluconato.') + H2('¿Para qué usa el cuerpo el magnesio y el zinc?') + P(
    f'El magnesio participa en más de 300 reacciones metabólicas esenciales y es cofactor de cientos de enzimas{C("lpi_mg", N["lpi_mg"])}. '
    f'El zinc es un mineral traza esencial que participa en el funcionamiento de muchas enzimas{C("gandia", N["gandia"])}.') + P(
    f'¿Qué se puede afirmar sin exagerar? La Unión Europea revisó la evidencia con la EFSA y publicó una lista cerrada de frases permitidas: '
    f'<b>10 para el magnesio y 18 para el zinc</b>{C("ue432", N["ue432"])}. Solo se pueden usar en alimentos que sean "fuente" del mineral según las reglas europeas. '
    f'Estas son las cuatro que usa Plen, todas de esa lista:') + LISTA(BENEFICIOS, check=True) + H2('¿Cuánto necesita un adulto al día?') + P(
    'Hay dos referencias muy usadas. La de EE. UU. (ingesta diaria recomendada, que recoge el Linus Pauling Institute) y la europea (EFSA). No coinciden del todo, y es normal: '
    'usan métodos distintos.') + TABLA([
    ('Magnesio, hombres', '400 mg (19-30 años) · 420 mg (31+)', '350 mg'),
    ('Magnesio, mujeres', '310 mg (19-30 años) · 320 mg (31+)', '300 mg'),
    ('Zinc, hombres', '11 mg', '9,4 a 16,3 mg*'),
    ('Zinc, mujeres', '8 mg', '7,5 a 12,7 mg*'),
], cab=('Adultos', 'Referencia EE. UU.', 'Referencia EFSA')) + P(
    f'<span style="font-size:13px" class="suave">*La EFSA da un rango porque los fitatos (presentes en granos y leguminosas) reducen la absorción del zinc: a más fitatos en la dieta, más zinc se necesita. '
    f'Fuentes: {C("lpi_mg", N["lpi_mg"])}{C("lpi_zn", N["lpi_zn"])}{C("efsa_mg", N["efsa_mg"])}{C("efsa_zn", N["efsa_zn"])}. En embarazo y lactancia los valores cambian.</span>') + P(
    f'<b>Topes que no conviene pasar.</b> Para el magnesio que se toma aparte de la comida, el nivel máximo tolerable en adultos es de 350 mg al día{C("lpi_mg", N["lpi_mg"])}. '
    f'Para el zinc, el tope es de 40 mg al día sumando comida y todo lo demás{C("lpi_zn", N["lpi_zn"])}. El exceso de zinc por tiempo prolongado es la principal causa de falta de cobre{C("lpi_zn", N["lpi_zn"])}.') + H2(
    '¿Dónde están en la comida?') + P('Los alimentos con más magnesio y zinc por porción, según las tablas del Linus Pauling Institute (1 onza son unos 28 g):') + TABLA([
    ('Nueces de Brasil', '1 onza (6 unidades)', '107 mg'),
    ('Salvado de avena, seco', '½ taza', '96 mg'),
    ('Arroz integral, cocido', '1 taza', '86 mg'),
    ('Marañones', '1 onza (16 unidades)', '83 mg'),
    ('Caballa (verdel), cocida', '3 onzas', '82 mg'),
    ('Espinaca congelada, cocida', '½ taza', '78 mg'),
    ('Almendras', '1 onza (23 unidades)', '77 mg'),
    ('Acelga, cocida', '½ taza', '75 mg'),
], cab=('Magnesio', 'Porción', 'Contenido')) + TABLA([
    ('Ostras, cocidas', '6 medianas', '27 a 50 mg'),
    ('Res, asado de paleta, cocido', '3 onzas', '8,7 mg'),
    ('Res molida 90 % magra, cocida', '3 onzas', '5,4 mg'),
    ('Cangrejo, cocido', '3 onzas', '4,7 mg'),
    ('Cereal de avena fortificado', '1 taza', '3,8 mg'),
    ('Pavo, carne oscura, cocido', '3 onzas', '3,0 mg'),
    ('Cerdo, lomo, cocido', '3 onzas', '2,7 mg'),
    ('Soya tostada', '½ taza', '2,2 mg'),
], cab=('Zinc', 'Porción', 'Contenido')) + P(f'<span style="font-size:13px" class="suave">Fuentes: {C("lpi_mg", N["lpi_mg"])}{C("lpi_zn", N["lpi_zn"])}.</span>') + H2(
    '¿El bisglicinato se absorbe mejor?') + P('Hay pocos estudios en personas y son pequeños. Estos son dos de los más citados, con lo que encontraron de verdad:') + LISTA([
    f'<b>Magnesio (1994).</b> Doce pacientes con una parte del intestino operada recibieron una dosis única de magnesio marcado, en forma de diglicinato o de óxido. '
    f'En el grupo completo la absorción fue casi igual (23,5 % frente a 22,8 %). En los cuatro que peor absorbían, el diglicinato se absorbió el doble (23,5 % frente a 11,8 %) y todos lo toleraron mejor{C("schuette", N["schuette"])}.',
    f'<b>Zinc (2007).</b> Doce mujeres sanas tomaron una dosis única de 15 mg de zinc en forma de bisglicinato o de gluconato. Con el bisglicinato, la cantidad de zinc que llegó a la sangre fue un 43,4 % mayor{C("gandia", N["gandia"])}.',
]) + P('Lo honesto: son estudios cortos, con pocas personas y una sola dosis. Sugieren que la forma importa, pero no prueban que una forma sea mejor para todo el mundo.') + H2(
    '¿Y el magnesio para dormir?') + P(
    f'Es de lo más buscado en Colombia. La mejor revisión disponible reunió 3 ensayos con 151 adultos mayores con insomnio: con magnesio se durmieron en promedio 17 minutos antes que con placebo, '
    f'pero el tiempo total de sueño no cambió de forma significativa, y la calidad de la evidencia fue <b>baja a muy baja</b>{C("mah", N["mah"])}. '
    f'Por eso Plen no promete que vas a dormir mejor. Si tienes insomnio, habla con un médico.') + H2('Cuidados') + LISTA([
    f'No pases los topes: 350 mg al día de magnesio tomado aparte de la comida y 40 mg al día de zinc en total{C("lpi_mg", N["lpi_mg"])}{C("lpi_zn", N["lpi_zn"])}.',
    f'El zinc puede reducir la absorción de algunos antibióticos: con tetraciclinas o quinolonas, sepáralos al menos dos horas{C("lpi_zn", N["lpi_zn"])}.',
    'Si estás en embarazo, lactancia o tomas medicamentos, consulta a tu médico antes de agregar minerales a tu rutina.',
]) + H2('Antes de comprar en Colombia: revisa el registro') + P(
    f'En octubre de 2025 el INVIMA alertó sobre un producto vendido como "Bisglicinato de magnesio" sin ningún registro sanitario: lo calificó como fraudulento, '
    f'porque no se sabe qué contiene ni cómo se fabricó{C("invima304", N["invima304"])}. Esta lista te toma un minuto:') + LISTA([
    'Busca en la etiqueta el número de autorización del INVIMA (en alimentos empieza por NSA, PSA o RSA).',
    f'Escríbelo en la consulta de registros sanitarios del INVIMA y confirma que el nombre del producto y la empresa coinciden{C("invima304", N["invima304"])}.',
    'Desconfía de lo que se vende solo por redes o cadenas de WhatsApp sin etiqueta clara.',
    'Lee qué tipo de producto dice ser la etiqueta (alimento o medicamento): eso define qué puede prometer.',
], check=True) + P(f'{NUESTRO_PRODUCTO} Puedes ver la ficha completa en {L("que-es-plen.html", "¿Qué es Plen?")} o ir al {L("magnesio.html", "producto")}.') + FUENTES(ORDEN_GUIA) + PIE_ART

pagina('guia-magnesio-zinc.html', 'Magnesio y zinc en bisglicinato: qué es y qué dice la ciencia · Plen Wellness',
       'Qué es el bisglicinato de magnesio y de zinc, cuánto necesita un adulto, en qué alimentos están y qué dicen los estudios, con fuentes abiertas (EFSA, Linus Pauling Institute, INVIMA).',
       guia, 'guia', esquema=[
           {'@type': 'Article', '@id': BASE + 'guia-magnesio-zinc.html#articulo', 'headline': 'Magnesio y zinc en bisglicinato: qué es, para qué y qué dice la ciencia',
            'url': BASE + 'guia-magnesio-zinc.html', 'inLanguage': 'es-CO', 'datePublished': HOY, 'dateModified': HOY,
            'image': BASE + 'assets/img/polvo.jpg', 'author': {'@id': BASE + '#organizacion'}, 'publisher': {'@id': BASE + '#organizacion'},
            'about': [{'@type': 'Thing', 'name': 'Magnesio'}, {'@type': 'Thing', 'name': 'Zinc'}, {'@type': 'Thing', 'name': 'Bisglicinato'}],
            'citation': [F[k][1] for k in ORDEN_GUIA], 'isPartOf': {'@id': BASE + '#sitio'}},
           migas_ld(('Inicio', 'index.html'), ('Guía: magnesio y zinc', 'guia-magnesio-zinc.html'))])

# ------------------------------------------------------------------ PREGUNTAS FRECUENTES
FAQ = [
    ('¿Qué es Plen?', f'Plen Wellness es una marca colombiana de bienestar. Su primer producto es Magnesio + Zinc: un alimento de gelatina con centro líquido con bisglicinato de magnesio y bisglicinato de zinc, registro sanitario NSA-4231-2026, elaborado por PRAME S.A.S. para OSANA NUTRACEUTICA en Sabaneta. Se pide en línea con envío a toda Colombia. Más en {L("que-es-plen.html", "¿Qué es Plen?")}.'),
    ('¿Cómo se toma Plen Magnesio + Zinc?', 'Sigue el modo de uso impreso en la etiqueta de tu frasco. Se toma con un vaso de agua o con tu bebida preferida, a la hora que te quede fácil recordarlo: lo importante es la constancia. Guárdalo en un lugar fresco y seco, protegido de la luz solar directa. Si estás en embarazo, lactancia o tomas medicamentos, consulta antes a tu médico.'),
    ('¿Qué es un alimento con registro NSA?', f'En Colombia, todo alimento que se vende al consumidor necesita una autorización del INVIMA según su riesgo: notificación sanitaria (NSA), permiso sanitario (PSA) o registro sanitario (RSA), como dice la Resolución 2674 de 2013. La NSA corresponde a alimentos de menor riesgo y dura diez años. La de Plen es la NSA-4231-2026: Plen es un alimento y se comercializa como tal.'),
    ('¿Por qué gelatina con centro líquido?', 'Porque cabe en un ritual sencillo: es una unidad pequeña de gelatina con el centro líquido que tomas con agua o tu bebida preferida, sin polvo que medir ni mezclar. Sus ingredientes son gelatina con centro líquido, agua purificada, humectante glicerina, color (E 150a), bisglicinato de zinc y bisglicinato de magnesio. Es la presentación de un alimento, no de un medicamento.'),
    ('¿Qué es el bisglicinato?', f'Es el mineral unido a glicina, un aminoácido: dos moléculas de glicina por cada átomo de magnesio o de zinc. También se le llama quelato. Dos estudios pequeños encontraron que esta forma se absorbió igual o mejor que el óxido de magnesio o el gluconato de zinc. Los detalles y las fuentes están en la {L("guia-magnesio-zinc.html", "guía de magnesio y zinc")}.'),
    ('¿Qué beneficios tiene?', 'El magnesio contribuye al funcionamiento normal de los músculos y del sistema nervioso, y a disminuir el cansancio y la fatiga. El zinc contribuye al funcionamiento normal del sistema inmunitario. Siempre como parte de una alimentación variada y equilibrada y un estilo de vida saludable. Plen no trata ni cura enfermedades y no hace promesas milagrosas.'),
    ('¿El magnesio ayuda a dormir?', f'Muchas personas lo toman en la noche como parte de su rutina, pero la ciencia todavía no lo confirma: la mejor revisión (3 ensayos, 151 adultos mayores) encontró que se durmieron unos 17 minutos antes, con evidencia de baja calidad. Por eso Plen no promete un mejor sueño. Si tienes insomnio, consulta a un médico. Más en la {L("guia-magnesio-zinc.html", "guía")}.'),
    ('¿Cómo verifico que un producto tiene registro del INVIMA?', 'Busca en la etiqueta el número de autorización (en alimentos empieza por NSA, PSA o RSA) y escríbelo en la consulta de registros sanitarios del INVIMA. Confirma que el nombre del producto y la empresa coinciden. El INVIMA ha alertado sobre productos vendidos como bisglicinato de magnesio sin ningún registro, sobre todo por redes sociales y cadenas de WhatsApp.'),
    ('¿Quién elabora Plen?', 'Plen Magnesio + Zinc lo elabora PRAME S.A.S. para OSANA NUTRACEUTICA, en Sabaneta (Colombia), con el registro sanitario NSA-4231-2026. Plen Wellness es la marca. El frasco es de vidrio ámbar; no lo uses si el sello de seguridad está roto o no lo tiene. Mantenlo fuera del alcance de los niños.'),
    ('¿Puedo tomarlo si estoy en embarazo o tomo medicamentos?', 'Consulta primero a tu médico. Es la advertencia de la etiqueta y aplica también si estás lactando. Además, el zinc puede reducir la absorción de algunos antibióticos, como las tetraciclinas y las quinolonas, y conviene separarlos al menos dos horas. Tu médico te dirá si te conviene y cómo combinarlo con lo que ya tomas.'),
    ('¿A dónde envían y cuánto se demora?', f'Enviamos a cualquier ciudad de Colombia. El pedido llega en 2 a 5 días hábiles. Puedes elegir compra única o suscripción, que te envía un frasco nuevo antes de que se acabe el tuyo y la puedes pausar o cancelar cuando quieras. Empieza en la {L("tienda.html", "tienda")}.'),
]
faq_html = cabeza('Ayuda', 'Preguntas <em>frecuentes</em>', [('Inicio', 'index.html'), ('Preguntas frecuentes', '')]) + ENCORTO(
    'Plen Magnesio + Zinc es un alimento de gelatina con centro líquido con bisglicinato de magnesio y bisglicinato de zinc, registro sanitario NSA-4231-2026. '
    'Aquí respondemos cómo se toma, qué significa el registro NSA, por qué esta presentación y qué dice la ciencia de estos minerales.') + '<div style="margin-top:28px">' + ''.join(
    f'<details{" open" if i < 3 else ""}><summary>{q} <span class="mas"></span></summary><p class="resp">{a}</p></details>' for i, (q, a) in enumerate(FAQ)) + '</div>' + P(
    f'<span style="font-size:13px" class="suave">Fuentes: {L(F["res2674"][1], "Resolución 2674 de 2013")}, {L(F["invima304"][1], "alerta INVIMA 304-2025")}, {L(F["mah"][1], "Mah y Pitre, 2021")}, {L(F["lpi_zn"][1], "Linus Pauling Institute")}. Revisadas el 30-nov-2026.</span>') + PIE_ART
faq_html = faq_html.replace('<p style="margin-bottom:16px;color:#3A3A38"><span style="font-size:13px"', '<p style="margin:28px 0 16px;color:#3A3A38"><span style="font-size:13px"')

def texto_plano(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()

pagina('preguntas-frecuentes.html', 'Preguntas frecuentes · Plen Wellness',
       'Cómo se toma Plen Magnesio + Zinc, qué es un alimento con registro NSA, por qué gelatina con centro líquido y qué dice la ciencia del magnesio y el zinc.',
       faq_html, 'faq', esquema=[
           {'@type': 'FAQPage', '@id': BASE + 'preguntas-frecuentes.html#faq', 'url': BASE + 'preguntas-frecuentes.html', 'inLanguage': 'es-CO', 'dateModified': HOY,
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': texto_plano(a)}} for q, a in FAQ]},
           migas_ld(('Inicio', 'index.html'), ('Preguntas frecuentes', 'preguntas-frecuentes.html'))])

# ------------------------------------------------------------------ SITEMAP
mapa = ''.join(f'  <url><loc>{url_de(a)}</loc><lastmod>{m}</lastmod></url>\n' for a, m in SITEMAP)
(RAIZ / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{mapa}</urlset>\n', encoding='utf-8')
print('✓ sitemap.xml', len(SITEMAP), 'páginas')
