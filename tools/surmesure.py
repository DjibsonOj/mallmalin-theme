"""Moteur du design « Sur-Mesure » : assemble une landing à partir du fichier produit.

Principe : un style visuel ("style") + une liste ordonnée de sections ("sections").
Une section sans données réelles n'est pas affichée (avis, caractéristiques,
compte à rebours…) : on n'invente jamais d'informations.
Appelé par tools/build.py quand "template": "surmesure".
"""
import os
import re

STYLES = {
    #  nom       polices Google Fonts                                                                       hero par défaut  couleur barre
    'tech':    ('Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700',                          'split',   '#0c0e12'),
    'beaute':  ('Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&family=DM+Sans:wght@400;500;600;700', 'split',   '#fbf6f2'),
    'sante':   ('Manrope:wght@400;500;600;700;800',                                                         'split',   '#f5f8fc'),
    'maison':  ('Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Inter:wght@400;500;600;700', 'split', '#f7f2ea'),
    'mode':    ('Bodoni+Moda:ital,opsz,wght@0,6..96,500;1,6..96,500&family=Jost:wght@400;500;600;700',      'overlay', '#ffffff'),
    'sport':   ('Barlow+Condensed:wght@600;700;800&family=Barlow:wght@400;500;600;700',                     'overlay', '#0b0b0b'),
    'enfants': ('Baloo+2:wght@600;700;800&family=Nunito:wght@400;600;700;800',                              'split',   '#fffaf0'),
}
COLOR_KEYS = ('bg', 'surface', 'ink', 'muted', 'line', 'accent', 'accent-ink', 'accent2')
ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'


def announce(cfg):
    """Bandeau du haut. "announcement_scroll": true = texte défilant (bande passante)."""
    t = cfg.get('announcement')
    if not t: return ''
    if not cfg.get('announcement_scroll'):
        return '  <div class="announce">%s</div>' % t
    items = [x.strip() for x in t.split('·') if x.strip()]
    seq = ''.join('<span>%s</span><i aria-hidden="true">✦</i>' % x for x in items * 3)
    return ('  <div class="announce scroll" role="note" aria-label="%s"><div class="ann-track" aria-hidden="true">'
            '<div>%s</div><div>%s</div></div></div>' % (' · '.join(items), seq, seq))


def sticker(cfg, svg):
    """Badge rond flottant (ex. « 1+1 OFFERTE ») qui ouvre le formulaire de commande."""
    st = cfg.get('sticker') or {}
    if not st.get('big'): return ''
    return ('  <a class="sticker" id="sticker" href="#commander" data-order aria-label="%s">'
            '<span class="st-ico" aria-hidden="true">%s</span><b>%s</b><small>%s</small></a>\n'
            % (st.get('label', st['big']), svg(st.get('icon', 'gift')), st['big'], st.get('small', '')))


def render(cfg, tpl, asset, svg, jpg, tick):
    pref = cfg['img']
    style = cfg.get('style', 'sante')
    if style not in STYLES:
        raise SystemExit('Style inconnu « %s ». Choix : %s' % (style, ', '.join(STYLES)))
    fonts, hero_default, theme_color = STYLES[style]
    # police imposée pour toute la page, ex. "font": "Poppins" (Google Fonts)
    font = (cfg.get('font') or '').strip()
    if font:
        fonts = '%s:wght@400;500;600;700;800' % font.replace(' ', '+')
    # police du texte seulement (les titres gardent celle du style), ex. "font_body": "Poppins"
    font_body = (cfg.get('font_body') or '').strip()
    if font_body and not font:
        fonts += '&family=%s:wght@400;500;600;700' % font_body.replace(' ', '+')

    def img(name): return asset(pref + jpg(name))
    def em(t): return re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
    def has(x): return bool(x) and (not isinstance(x, list) or len(x) > 0)

    old = (cfg.get('price_old') or '').strip()
    save = (cfg.get('save_pct') or '').strip()
    cur_new = '{{ mm_new }}<small>{{ mm_cur }}</small>'

    def price_row(extra_badge=True):
        h = '<span class="price-new">%s</span>' % cur_new
        if old:
            h += '<span class="price-old">{{ mm_old }} {{ mm_cur }}</span>'
            if save and extra_badge:
                h += '<span class="badge">−%s %%</span>' % save
        return h

    dl = cfg.get('deal') or {}
    def deal(cls=''):
        """Offre spéciale bien visible (ex. 1 achetée = 1 offerte), affichée sous chaque prix."""
        if not dl.get('title'): return ''
        return ('<div class="deal%s"><span class="deal-ico" aria-hidden="true">%s</span><div><b>%s</b>%s</div></div>'
                % (cls, svg(dl.get('icon', 'gift')), dl['title'], ('<span>%s</span>' % dl['text']) if dl.get('text') else ''))

    c = {k: v for k, v in cfg.items() if isinstance(v, str)}
    c.update({
        'style': style,
        'hero_layout': cfg.get('hero_layout', hero_default),
        'hero_fit': cfg.get('hero_fit', 'cover'),
        'theme_color': cfg.get('colors', {}).get('bg', theme_color),
        'font_url': 'https://fonts.googleapis.com/css2?family=%s&display=swap' % fonts,
        'hero_image': jpg(cfg['hero']['image']),
        'currency_iso': cfg.get('currency_iso', cfg.get('currency', '')),
        'price_old': old,
        'bar_old': '<s>{{ mm_old }} {{ mm_cur }}</s>' if old else '',
        'order_old': '<span class="order-old">{{ mm_old }} {{ mm_cur }}</span>' if old else '',
        'order_note': cfg.get('order_note', 'Paiement à la livraison — nous vous appelons pour confirmer'),
        'html_class': ' '.join(x for x in (('no-scan' if cfg.get('fx_scan') is False else ''),) if x),
        'robots_meta': '  <meta name="robots" content="noindex, nofollow">\n' if cfg.get('noindex') else '',
        'announce_html': announce(cfg),
        'sticker_html': sticker(cfg, svg),
        'order_deal': ('<span class="order-deal">%s</span>' % dl['title']) if dl.get('title') else '',
    })
    # logo facultatif : affiché seulement s'il est présent dans assets/
    logo = cfg.get('logo_file', '')
    logo_ok = bool(logo) and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', logo))
    wide = logo_ok and cfg.get('logo_wide')          # logo horizontal (icône + nom) : remplace le texte
    # logo adapté (par défaut) : fond retiré, nom de marque colorié aux couleurs de la page
    # "logo_adapt": false pour garder le logo d'origine ; "logo_color": "#hex" pour imposer la couleur du nom
    ad = None
    if wide and cfg.get('logo_adapt', True):
        import logo_adapt
        ad = logo_adapt.adapt(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'), logo)
    if ad:
        ico, txt, tw, th = ad
        adir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
        tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'landing-surmesure.template.liquid'), encoding='utf-8').read()
        col = logo_adapt.pick_color(logo_adapt.page_colors(tpl, style, cfg.get('colors')), cfg.get('logo_color'))
        tname = logo_adapt.colorize(adir, txt, col, pref + 'logo-texte.png')
        # "logo_icon_svg" : icône en SVG (remplace l'image), "logo_anim" : animation prédéfinie (ex. "etoile")
        ico_html = ('<span class="logo-ico logo-svg%s" aria-hidden="true">%s</span>'
                    % ((' logo-anim-%s' % cfg['logo_anim']) if cfg.get('logo_anim') else '', cfg['logo_icon_svg'])
                    if cfg.get('logo_icon_svg') else '<img class="logo-ico" src="%s" alt="" height="40">' % asset(ico))
        c['logo_img'] = (ico_html + '<img class="logo-txt" src="%s" alt="%s" width="%d" height="%d">'
                         % (asset(tname), cfg['brand'], tw, th))
    elif wide and cfg.get('logo_spin'):
        # "logo_spin": {"ico": "<icône seule>", "txt": "<nom seul>"} -> l'icône fait un tour complet sur elle-même (360°)
        sp = cfg['logo_spin']
        c['logo_img'] = ('<span class="lg-spin" aria-hidden="true"><img src="%s" alt=""></span><img class="lg-txt" src="%s" alt="%s">'
                         % (asset(sp['ico']), asset(sp['txt']), cfg['brand']))
    elif wide:
        c['logo_img'] = '<img class="logo-wide" src="%s" alt="%s" height="40">' % (asset(logo), cfg['brand'])
    else:
        c['logo_img'] = ('<img src="%s" alt="" width="34" height="34">' % asset(logo)) if logo_ok else ''
    c['brand_text'] = '' if wide else cfg['brand']
    c['brand_cls'] = (' wide logo-adapt' if ad else (' wide' + (' logo-pill' if cfg.get('logo_pill', style in ('tech', 'sport')) else ''))) if wide else ''
    fav = cfg.get('favicon_file', logo)
    fav_ok = bool(fav) and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', fav))
    c['favicon_link'] = ('  <link rel="icon" href="%s">\n' % asset(fav)) if fav_ok else ''
    # écran « réservé aux adultes » (produits 18+)
    ag = cfg.get('age_gate')
    if ag:
        ag = ag if isinstance(ag, dict) else {}
        c['age_gate_head'] = "  <script>try{if(sessionStorage.getItem('ag18')==='1')document.documentElement.classList.add('age-ok')}catch(e){}</script>\n"
        c['age_gate_html'] = ('  <div class="agegate" id="ageGate" role="dialog" aria-modal="true" aria-labelledby="agTitle"><div class="ag-box">'
            '<span class="ag-badge">18+</span><h2 id="agTitle">%s</h2><p>%s</p>'
            '<button type="button" class="btn btn-main" data-age-ok>%s</button><a class="ag-exit" href="%s">%s</a></div></div>\n'
            % (ag.get('title', 'Contenu réservé aux adultes'),
               ag.get('text', 'Cette page présente un produit destiné aux personnes majeures. Confirmez que vous avez 18 ans ou plus pour continuer.'),
               ag.get('confirm', "J'ai 18 ans ou plus"), ag.get('exit_url', '/'), ag.get('exit', 'Quitter')))
    else:
        c['age_gate_head'] = ''
        c['age_gate_html'] = ''
    ov = cfg.get('colors', {})
    c['color_overrides'] = ('html[data-style="%s"]{%s}' % (style, ';'.join('--%s:%s' % (k, v) for k, v in ov.items() if k in COLOR_KEYS))) if ov else ''
    if font_body and not font:
        c['color_overrides'] += 'html[data-style="%s"]{--fb:\'%s\',sans-serif}' % (style, font_body)
    # "round_buttons": true -> tous les boutons (et le bouton flottant) à bords arrondis
    if cfg.get('round_buttons'):
        c['color_overrides'] += 'html[data-style="%s"] .btn{--btn-r:999px}html[data-style="%s"] .btn,html[data-style="%s"] #bar a,html[data-style="%s"] #bar button{border-radius:999px}html[data-style="%s"] .deal{border-radius:18px}' % (style, style, style, style, style)
    # "logo_h": [bureau, mobile] -> hauteur (px) du logo horizontal dans l'en-tête
    if cfg.get('logo_h'):
        lh = cfg['logo_h']; lh = lh if isinstance(lh, list) else [lh, lh]
        c['color_overrides'] += 'html .brand .logo-wide{height:%dpx}@media (max-width:899px){html .brand .logo-wide{height:%dpx}}' % (lh[0], lh[1])
    # icône du logo qui tourne sur elle-même (voir "logo_spin")
    if cfg.get('logo_spin') and cfg.get('logo_wide'):
        sh = cfg['logo_spin'].get('h', [56, 50]); tr = cfg['logo_spin'].get('txt_ratio', .4)
        c['color_overrides'] += ('html .brand.wide{gap:8px}html .brand .lg-spin{display:inline-flex;perspective:500px}'
            'html .brand .lg-spin img{width:auto;height:%dpx;border-radius:0;object-fit:contain;backface-visibility:visible;'
            'animation:lgSpin 7s cubic-bezier(.55,0,.25,1) infinite;filter:drop-shadow(0 2px 8px rgba(0,0,0,.35))}'
            'html .brand .lg-txt{width:auto;height:%dpx;border-radius:0;object-fit:contain}'
            '@media (max-width:899px){html .brand .lg-spin img{height:%dpx}html .brand .lg-txt{height:%dpx}}'
            '@keyframes lgSpin{0%%,62%%{transform:rotateY(0)}100%%{transform:rotateY(360deg)}}'
            '@media (prefers-reduced-motion:reduce){html .brand .lg-spin img{animation:none}}'
            % (sh[0], round(sh[0]*tr), sh[1], round(sh[1]*tr)))
    # "fx": effets d'ambiance optionnels -> {"snow": true, "lights": true, "kenburns": true, "zoom": true}
    fx = cfg.get('fx') or {}
    if fx:
        css = ''
        if fx.get('snow'):   # neige légère qui tombe sur toute la page (aucun clic bloqué)
            css += ('html::after{content:"";position:fixed;inset:-40px 0 0;z-index:40;pointer-events:none;opacity:.75;'
                    'background-image:radial-gradient(2px 2px at 20px 30px,#fff 50%,transparent 51%),radial-gradient(1.5px 1.5px at 90px 120px,#fff 50%,transparent 51%),'
                    'radial-gradient(2.5px 2.5px at 160px 60px,#fff 50%,transparent 51%),radial-gradient(1.5px 1.5px at 230px 170px,#fff 50%,transparent 51%),'
                    'radial-gradient(2px 2px at 60px 200px,#fff 50%,transparent 51%),radial-gradient(1px 1px at 280px 20px,#fff 50%,transparent 51%);'
                    'background-size:300px 240px;animation:fxSnow 14s linear infinite}'
                    '@keyframes fxSnow{from{background-position:0 0,0 0,0 0,0 0,0 0,0 0}to{background-position:40px 240px,-30px 240px,20px 240px,-20px 240px,30px 240px,-10px 240px}}')
        if fx.get('lights'):   # guirlande lumineuse qui scintille sous l'en-tête
            css += ('html .head::after{content:"";position:absolute;left:0;right:0;bottom:-7px;height:9px;pointer-events:none;'
                    'background:radial-gradient(circle at 9px 4px,#ffcf5a 0 3px,transparent 4px) 0 0/72px 9px,radial-gradient(circle at 27px 4px,#e2453c 0 3px,transparent 4px) 0 0/72px 9px,'
                    'radial-gradient(circle at 45px 4px,#5fd18b 0 3px,transparent 4px) 0 0/72px 9px,radial-gradient(circle at 63px 4px,#ffffff 0 3px,transparent 4px) 0 0/72px 9px;'
                    'filter:drop-shadow(0 0 4px rgba(255,200,90,.8));animation:fxTw 1.6s steps(2) infinite}'
                    '@keyframes fxTw{50%{opacity:.45}}')
        if fx.get('kenburns'):   # l'image du haut avance doucement (effet cinéma)
            css += ('html .h-main img{animation:fxKb 16s ease-in-out infinite alternate;transform-origin:55% 60%}'
                    '@keyframes fxKb{from{transform:scale(1)}to{transform:scale(1.09) translate(-1.5%,-1%)}}')
        if fx.get('zoom'):   # les photos des sections s'animent quand elles apparaissent
            css += ('html .sc-media img,html .prob-media img,html .offer-media img{transition:transform 1.6s cubic-bezier(.2,.7,.2,1)}'
                    'html .sc-media:not(.in) img{transform:scale(1.12)}html .sc-media.in img{transform:scale(1)}')
        if fx.get('float'):   # le produit du haut flotte doucement, avec une ombre qui respire (effet 3D)
            css += ('html .h-main img{animation:fxFloat 4.5s ease-in-out infinite;filter:drop-shadow(0 18px 22px rgba(60,25,5,.28))}'
                    '@keyframes fxFloat{0%,100%{transform:translateY(0) rotate(-1.5deg)}50%{transform:translateY(-14px) rotate(1.5deg)}}')
        if fx.get('toran'):   # guirlande de fleurs de souci (toran indien) sous l'en-tête, qui ondule doucement
            css += ('html .head::after{content:"";position:absolute;left:0;right:0;bottom:-16px;height:22px;pointer-events:none;'
                    'background:radial-gradient(circle at 14px 9px,#f6a01a 0 7px,#e07b0c 7.5px 8.5px,transparent 9px) 0 0/28px 22px repeat-x,'
                    'radial-gradient(ellipse 5px 9px at 14px 15px,#2f7a3a 0 100%,transparent 0) 14px 2px/56px 22px repeat-x;'
                    'filter:drop-shadow(0 2px 2px rgba(80,30,0,.35));animation:fxToran 4s ease-in-out infinite;transform-origin:top}'
                    '@keyframes fxToran{50%{transform:scaleY(1.12) translateY(1px)}}')
        if fx.get('mandala'):   # grand mandala doré qui tourne lentement derrière l'image du haut
            m = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'><g fill='none' stroke='%23c99a3b' stroke-width='1.2' opacity='.55'>"
                 + ''.join("<ellipse cx='100' cy='50' rx='13' ry='40' transform='rotate(%d 100 100)'/>" % a for a in range(0, 360, 30))
                 + ''.join("<ellipse cx='100' cy='70' rx='8' ry='26' transform='rotate(%d 100 100)'/>" % a for a in range(15, 360, 30))
                 + "<circle cx='100' cy='100' r='96'/><circle cx='100' cy='100' r='88' stroke-dasharray='2 5'/><circle cx='100' cy='100' r='22'/><circle cx='100' cy='100' r='12'/></g></svg>")
            css += ('html .h-stage{position:relative;overflow:visible}html .h-stage::before{content:"";position:absolute;left:50%%;top:46%%;width:132%%;aspect-ratio:1;'
                    'transform:translate(-50%%,-50%%);background:url("data:image/svg+xml,%s") center/contain no-repeat;z-index:0;pointer-events:none;'
                    'animation:fxMand 60s linear infinite}@keyframes fxMand{to{transform:translate(-50%%,-50%%) rotate(360deg)}}'
                    'html .h-stage>*{position:relative;z-index:1}' % m)
        if fx.get('paisley'):   # motif indien très discret en fond de page
            pz = ("<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'><g fill='none' stroke='%23b8862b' stroke-width='1' opacity='.13'>"
                  "<path d='M30 70c-14-4-18-22-6-30 10-7 26-2 28 12 2 12-8 22-20 20'/><circle cx='34' cy='52' r='4'/>"
                  "<path d='M90 110c-14-4-18-22-6-30 10-7 26-2 28 12 2 12-8 22-20 20' transform='rotate(180 92 96)'/><circle cx='88' cy='96' r='4'/>"
                  "<path d='M60 10l3 6 6 1-5 4 1 6-5-3-5 3 1-6-5-4 6-1z'/></g></svg>")
            css += 'html body{background-image:url("data:image/svg+xml,%s");background-size:120px 120px}' % pz
        css += '@media (prefers-reduced-motion:reduce){html::after,html .head::after,html .h-main img,html .h-stage::before{animation:none!important}}'
        c['color_overrides'] += css
    if cfg.get('css'):   # retouches CSS propres à un produit (ex. taille du titre)
        c['color_overrides'] += cfg['css']
    if (cfg.get('hero') or {}).get('video'):   # vidéo du haut (verticale 9:16) : affichée en entier, sans recadrage
        c['color_overrides'] += ('html .h-main.h-vid{aspect-ratio:9/16!important;width:min(78%,340px);margin:0 auto;'
                                 'border-radius:999px 999px var(--r) var(--r);background:#f3f2f4;box-shadow:0 22px 40px -18px rgba(60,25,5,.35)}'
                                 'html .h-main.h-vid video{object-fit:contain!important}'
                                 'html .hero-media.in-hero{margin-bottom:26px}'
                                 'html .hero-snd{position:absolute;left:50%;bottom:16px;transform:translateX(-50%);z-index:3;display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border:0;border-radius:999px;background:var(--accent);color:var(--accent-ink,#fff);font:700 15px/1 Poppins,system-ui,sans-serif;white-space:nowrap;cursor:pointer;box-shadow:0 8px 24px -6px rgba(0,0,0,.5);animation:sndPulse 1.6s ease-in-out infinite}'
                                 'html .hero-snd.on{animation:none;background:rgba(0,0,0,.6);color:#fff;padding:9px 14px;font-size:13px}'
                                 '@keyframes sndPulse{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--accent) 60%,transparent)}50%{box-shadow:0 0 0 12px transparent}}')
        if (cfg.get('hero') or {}).get('video_blend'):   # fond blanc de la vidéo fondu dans la page : le produit tourne directement dans le cercle
            c['color_overrides'] += ('html .h-main.h-vid{background:#fff!important;border-radius:0!important;box-shadow:none!important;mix-blend-mode:multiply}'
                                     'html .hero-media.in-hero{animation:none!important;transform:none!important;opacity:1!important}'
                                     'html .h-stage::before{-webkit-mask-image:radial-gradient(circle,transparent 30%,#000 47%);mask-image:radial-gradient(circle,transparent 30%,#000 47%)}')
    # bloc final (fond = couleur du texte) : si l'accent s'y lit mal, le mot en couleur passe en accent2 ou en clair
    if style not in ('tech', 'sport'):
        try:
            import logo_adapt
            tpl_txt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'landing-surmesure.template.liquid'), encoding='utf-8').read()
            pc = logo_adapt.page_colors(tpl_txt, style, ov)
            if pc.get('accent') and pc.get('ink') and logo_adapt.contrast(pc['accent'], pc['ink']) < 3:
                alt = pc.get('accent2') if pc.get('accent2') and logo_adapt.contrast(pc['accent2'], pc['ink']) >= 3 else pc.get('bg', '#ffffff')
                c['color_overrides'] += 'html[data-style="%s"] .cta .h em{color:%s}' % (style, alt)
        except Exception:
            pass
    if font:
        c['color_overrides'] += 'html[data-style="%s"]{--fh:\'%s\',sans-serif;--fb:\'%s\',sans-serif}' % (style, font, font)

    # ───────── HERO ─────────
    hr = cfg['hero']
    gallery = hr.get('gallery') or [{'image': hr['image'], 'alt': hr.get('alt', '')}]
    thumbs = ''
    if len(gallery) > 1:
        thumbs = '<div class="h-thumbs" role="group" aria-label="Photos du produit">%s</div>' % ''.join(
            '<button type="button" aria-current="%s" data-src="%s" data-alt="%s" aria-label="Photo %d"><img src="%s" alt="" loading="lazy" width="200" height="200"></button>'
            % ('true' if i == 0 else 'false', img(g['image']), g.get('alt', ''), i + 1, img(g['image'])) for i, g in enumerate(gallery))
    chips = ''.join('<div class="chip c%d"><span class="ico">%s</span><div><b>%s</b><span>%s</span></div></div>'
                    % (i + 1, svg(ch.get('icon', 'star')), ch['title'], ch.get('text', '')) for i, ch in enumerate(hr.get('chips', [])[:2]))
    note = hr.get('note', 'Paiement à la livraison')
    if hr.get('video'):
        snd = ('<button type="button" class="vid-snd hero-snd" aria-label="Activer le son" '
               'onclick="event.stopPropagation();var v=this.parentNode.querySelector(\'video\');v.muted=!v.muted;if(!v.muted){v.volume=1;v.currentTime=0;v.play()}'
               'this.classList.toggle(\'on\',!v.muted);this.innerHTML=v.muted?\'&#128263; Activer le son\':\'&#128266; Couper le son\'">&#128263; Activer le son</button><script>document.addEventListener(\'click\',function(e){if(e.target.closest&&e.target.closest(\'[data-age-ok]\')){var b=document.querySelector(\'.hero-snd\'),v=document.getElementById(\'hMain\');if(b&&v&&v.muted)b.click()}},true)</script>') if hr.get('sound') else ''
        media = ('        <div class="hero-media in-hero"><div class="h-stage"><div class="h-main h-vid"><video id="hMain" src="%s" poster="%s" autoplay muted loop playsinline preload="auto" aria-label="%s" style="position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover"></video>%s</div>%s</div>%s</div>\n'
                 % (asset(pref + hr['video']), img(hr.get('poster', hr['image'])), hr.get('alt', ''), snd, chips, thumbs))
    else:
        media = ('        <div class="hero-media in-hero"><div class="h-stage"><div class="h-main"><img id="hMain" src="%s" alt="%s" width="1000" height="1000" fetchpriority="high"></div>%s</div>%s</div>\n'
                 % (img(hr['image']), hr.get('alt', ''), chips, thumbs))
    hero = (
        '    <section class="hero" id="hero">\n      <div class="wrap hero-grid">\n'
        '        <div class="hero-copy">\n'
        + ('          <span class="pill in-hero">%s</span>\n' % hr['kicker'] if hr.get('kicker') else '')
        + '          <h1 class="h in-hero">%s</h1>\n' % ''.join('<span class="ln">%s</span>' % em(l) for l in hr['title_lines'])
        + ('          <p class="hero-sub in-hero">%s</p>\n' % hr['sub'] if hr.get('sub') else '')
        + '          <div class="price-row in-hero">%s</div>\n' % price_row()
        + (('          %s\n' % deal(' in-hero')) if dl.get('title') else '')
        + '          <div class="hero-actions in-hero"><a class="btn btn-main" href="#commander" data-order id="heroOrder">%s%s</a>'
          '<span class="hero-note">%s%s</span></div>\n' % (hr.get('cta', 'Commander maintenant'), ARROW, tick, note)
        + (('          <div class="countdown hero-cd in-hero" data-ends="%s">%s<div class="cd">%s</div></div>\n'
            % (hr['ends_at'], hr.get('ends_label', 'L’offre se termine dans'),
               ''.join('<span data-u>00<small>%s</small></span>' % u for u in ('jours', 'h', 'min', 's'))))
           if hr.get('ends_at') else '')   # compte à rebours uniquement avec une vraie date de fin
        + '        </div>\n'
        + media
        + '      </div>\n    </section>')

    # ───────── SECTIONS ─────────
    def head(s, center=True):
        h = ''
        if s.get('kicker'): h += '<span class="kicker">%s</span>' % s['kicker']
        if s.get('title'): h += '<h2 class="h h2">%s</h2>' % em(s['title'])
        if s.get('intro'): h += '<p class="lead">%s</p>' % s['intro']
        return ('<div class="sec-head rv">%s</div>' % h) if (h and center) else h

    def wrap(s, sid, inner, cls='sec'):
        if s.get('tint'): cls += ' tint'
        return '    <section class="%s" id="%s">\n      <div class="wrap">\n%s\n      </div>\n    </section>' % (cls, sid, inner)

    def stat_val(v):
        m = re.match(r'^(\d+(?:[.,]\d+)?)(.*)$', v)
        if not m: return v
        return '<span data-count="%s" data-suffix="%s">%s</span>' % (m.group(1), m.group(2).replace('"', '&quot;'), v)

    def s_trust(s, sid):
        it = s.get('items', [])
        if not it: return ''
        # "swatches": ["#000", ...] remplace l'icône par des pastilles de couleur animées
        def ico(x):
            if x.get('swatches'):
                return '<span class="ico ico-sw">%s</span>' % ''.join('<i style="--c:%s;--i:%d"></i>' % (c, i) for i, c in enumerate(x['swatches'][:6]))
            # "wheel": ["#000", ...] -> petite roue de couleurs simple et fixe (une part par couleur)
            if x.get('wheel'):
                w = x['wheel']; n = len(w)
                g = ','.join('%s %.2fturn %.2fturn' % (c, i / n, (i + 1) / n) for i, c in enumerate(w))
                return ('<span class="ico"><i style="display:block;width:26px;height:26px;border-radius:50%%;background:conic-gradient(%s);'
                        'box-shadow:0 0 0 2px var(--surface),0 0 0 3.5px var(--accent)"></i></span>' % g)
            if x.get('svg'):
                return '<span class="ico">%s</span>' % x['svg']
            return '<span class="ico">%s</span>' % svg(x.get('icon', 'shield'))
        lis = ''.join('<li class="rv" data-icon="%s">%s<div><b>%s</b><span>%s</span></div></li>' % ('swatches' if x.get('swatches') else x.get('icon', 'shield'), ico(x), x['title'], x.get('text', '')) for x in it)
        # "round": true -> icônes dans des cercles transparents
        return '    <section class="trust%s" id="%s"><div class="wrap"><ul style="--n:%d">%s</ul></div></section>' % ((' trust-round' if s.get('round') else '') + (' trust-card' if s.get('card') else ''), sid, min(len(it), 4), lis)

    def s_stats(s, sid):
        it = s.get('items', [])
        if not it: return ''
        cards = ''.join('<div class="stat card rv"><b>%s</b><span>%s</span></div>' % (stat_val(x['value']), x['label']) for x in it)
        return wrap(s, sid, head(s) + '<div class="stats" style="--n:%d">%s</div>' % (min(len(it), 4), cards))

    def s_marquee(s, sid):
        it = s.get('items', [])
        if not it: return ''
        li = ''.join('<li>%s</li>' % x for x in it)
        return '    <div class="marquee" id="%s" aria-hidden="true"><div class="track"><ul>%s</ul><ul>%s</ul></div></div>' % (sid, li, li)

    def s_problem(s, sid):
        if not (s.get('pains') and (s.get('solution') or s.get('solution_text'))): return ''
        pr = s.get('image_ratio', '').strip()       # ex. "4/5" pour des photos verticales
        pst = (' style="aspect-ratio:%s"' % pr) if pr else ''
        bad = '<div class="ps-box bad card rv"><h3 class="h">%s</h3><ul>%s</ul>%s</div>' % (
            em(s.get('problem_title', 'Le problème')), ''.join('<li>%s</li>' % p for p in s['pains']),
            ('<div class="ps-img"%s><img src="%s" alt="%s" loading="lazy"></div>' % (pst, img(s['problem_image']), s.get('problem_alt', ''))) if s.get('problem_image') else '')
        good = '<div class="ps-box good card rv"><h3 class="h">%s</h3>%s%s%s</div>' % (
            em(s.get('solution_title', 'La solution')),
            ('<p>%s</p>' % s['solution_text']) if s.get('solution_text') else '',
            ('<ul>%s</ul>' % ''.join('<li>%s</li>' % p for p in s['solution'])) if s.get('solution') else '',
            ('<div class="ps-img"%s><img src="%s" alt="%s" loading="lazy"></div>' % (pst, img(s['image']), s.get('alt', ''))) if s.get('image') else '')
        return wrap(s, sid, head(s) + '<div class="ps">%s%s</div>' % (bad, good))

    def s_benefits(s, sid):
        it = s.get('items', [])
        if not it: return ''
        cols = s.get('columns', 4 if len(it) % 4 == 0 else 3)
        cards = ''.join('<div class="benefit card rv"><span class="ico">%s</span><h3>%s</h3><p>%s</p></div>' % (svg(x.get('icon', 'star')), x['title'], x.get('text', '')) for x in it)
        return wrap(s, sid, head(s) + '<div class="benefits" style="--cols:%d">%s</div>' % (cols, cards))

    def s_showcase(s, sid):
        it = s.get('items', [])
        if not it: return ''
        blocks = ''.join(
            '<article class="sc"><div class="sc-media rv"><img src="%s" alt="%s" loading="lazy"></div>'
            '<div class="sc-copy rv">%s<h3 class="h">%s</h3><p>%s</p><a class="btn btn-line" href="#commander" data-order>%s</a></div></article>'
            % (img(x['image']), x.get('alt', ''), ('<span class="kicker">%s</span>' % x['kicker']) if x.get('kicker') else '',
               em(x['title']), x.get('text', ''), s.get('cta', 'Commander'))
            for x in it)
        return wrap(s, sid, head(s) + '<div class="showcase">%s</div>' % blocks)

    def s_demo(s, sid):
        it = s.get('steps', [])
        if not it: return ''
        cards = ''.join(
            '<div class="step card rv">%s<div class="step-body"><span class="step-n">%d</span><h3 class="h">%s</h3><p>%s</p></div></div>'
            % (('<div class="step-img"><img src="%s" alt="%s" loading="lazy"></div>' % (img(x['image']), x.get('alt', x['title']))) if x.get('image') else '',
               i + 1, x['title'], x.get('text', '')) for i, x in enumerate(it))
        return wrap(s, sid, head(s) + '<div class="demo" style="--n:%d">%s</div>' % (min(len(it), 5), cards))

    def s_gallery(s, sid):
        it = s.get('images', [])
        if len(it) < 2: return ''
        figs = ''.join('<figure class="rv"><img src="%s" alt="%s" loading="lazy"></figure>' % (img(x['image']), x.get('alt', '')) for x in it)
        n = len(it)
        if n in (5, 9):   cls, cols = 'gal feature', 4          # 1 grande + 4 (ou 8) petites
        elif n % 4 == 0:  cls, cols = 'gal', 4
        elif n % 3 == 0:  cls, cols = 'gal', 3
        else:             cls, cols = 'gal', 2 if n == 2 else 3
        mob_odd = ' odd' if (n - (1 if 'feature' in cls else 0)) % 2 else ''
        return wrap(s, sid, head(s) + '<div class="%s%s" style="--cols:%d">%s</div>' % (cls, mob_odd, cols, figs))

    def s_beforeafter(s, sid):
        b, a = s.get('before'), s.get('after')
        if not (b and a and b.get('image') and a.get('image')): return ''
        inner = ('<div class="ba rv" style="--pos:50%%"><img src="%s" alt="%s" loading="lazy"><img class="after" src="%s" alt="%s" loading="lazy">'
                 '<span class="lbl l">%s</span><span class="lbl r">%s</span><span class="bar-h"></span><span class="knob">⇆</span>'
                 '<input type="range" min="0" max="100" value="50" aria-label="Comparer avant et après"></div>'
                 % (img(b['image']), b.get('label', 'Avant'), img(a['image']), a.get('label', 'Après'), b.get('label', 'Avant'), a.get('label', 'Après')))
        return wrap(s, sid, head(s) + inner)

    # "sound": true -> bouton « Activer le son » (la vidéo démarre toujours en muet)
    SOUND_BTN = ('<button type="button" class="vid-snd" aria-label="Activer le son" style="position:absolute;right:12px;top:12px;z-index:3;'
                 'display:inline-flex;align-items:center;gap:6px;padding:9px 14px;border:0;border-radius:999px;background:rgba(0,0,0,.62);'
                 'color:#fff;font:600 13px/1 Poppins,system-ui,sans-serif;cursor:pointer;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)" '
                 'onclick="event.stopPropagation();var v=this.parentNode.querySelector(\'video\');v.muted=!v.muted;if(!v.muted){v.volume=1;v.play()}'
                 'this.innerHTML=v.muted?\'&#128263; Activer le son\':\'&#128266; Couper le son\'">&#128263; Activer le son</button>')
    def s_video(s, sid):
        v = s.get('video', '').strip()
        if not v: return ''
        src = v if v.startswith(('http://', 'https://', '//')) else asset(pref + (v if v.endswith('.mp4') else v + '.mp4'))
        poster = (' poster="%s"' % img(s['poster'])) if s.get('poster') else ''
        ratio = s.get('ratio', '').strip()          # ex. "3/4" pour une vidéo verticale
        try:
            rw, rh = (float(x) for x in ratio.split('/'))
            vertical = rw < rh
        except ValueError:
            vertical = False
        vstyle = ' style="max-width:min(440px,100%)"' if vertical else ''
        inner = ('<figure class="vid rv"%s><video src="%s"%s muted loop playsinline preload="none" aria-label="%s"%s></video>'
                 '<button type="button" class="vid-btn" aria-label="Lecture / pause"><svg viewBox="0 0 12 12"><path d="M2 1l9 5-9 5z"/></svg></button>%s%s</figure>'
                 % (vstyle, src, poster, s.get('alt', 'Vidéo du produit'), (' style="aspect-ratio:%s"' % ratio) if ratio else '', ('<figcaption>%s</figcaption>' % s['caption']) if s.get('caption') else '', SOUND_BTN if s.get('sound') else ''))
        if s.get('cta'): inner += '<div class="vid-cta rv"><a class="btn btn-main" href="#commander" data-order>%s</a></div>' % s['cta']
        return wrap(s, sid, head(s) + inner)

    # section "bonus" : affiche d'un cadeau offert avec la commande (ex. livre PDF), très visible
    def s_bonus(s, sid):
        if not s.get('image'): return ''
        css = ('<style>.bns{position:relative;display:grid;gap:22px;align-items:center;padding:16px;border-radius:26px;'
               'background:linear-gradient(160deg,color-mix(in srgb,var(--accent) 22%,var(--surface)),var(--surface) 55%);'
               'border:2px solid color-mix(in srgb,var(--accent) 70%,transparent);animation:bnsGlow 2.6s ease-in-out infinite}'
               '@keyframes bnsGlow{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--accent) 45%,transparent),0 18px 50px rgba(0,0,0,.35)}'
               '50%{box-shadow:0 0 0 8px color-mix(in srgb,var(--accent) 0%,transparent),0 18px 60px color-mix(in srgb,var(--accent) 35%,transparent)}}'
               '.bns-rib{position:absolute;top:-15px;left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--accent2);color:#fff;'
               'font:800 13px/1 var(--fb,Poppins),sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:9px 16px;border-radius:999px;'
               'box-shadow:0 6px 18px rgba(0,0,0,.35);z-index:2}'
               '.bns-img{position:relative;border-radius:18px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.45)}'
               '.bns-img img{display:block;width:100%;height:auto;animation:bnsFloat 5s ease-in-out infinite}'
               '@keyframes bnsFloat{50%{transform:scale(1.025)}}'
               '.bns-img::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,rgba(255,255,255,.28) 50%,transparent 60%);'
               'background-size:250% 100%;animation:bnsShine 4s ease-in-out infinite}@keyframes bnsShine{0%,60%{background-position:150% 0}100%{background-position:-50% 0}}'
               '.bns-txt .h2{margin:.2em 0 .35em}.bns-val{display:inline-flex;gap:8px;align-items:baseline;margin:2px 0 14px;font-weight:700}'
               '.bns-val s{opacity:.6;font-weight:500}.bns-val b{color:var(--accent);font-size:1.25em}'
               '.bns ul{list-style:none;padding:0;margin:0 0 18px;display:grid;gap:9px}.bns li{display:flex;gap:10px;align-items:flex-start}'
               '.bns li::before{content:"\\2713";flex:none;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;'
               'background:var(--accent);color:var(--accent-ink);font-weight:800;font-size:13px}'
               '.bns-note{font-size:13px;opacity:.75;margin-top:10px}'
               '@media (min-width:900px){.bns{grid-template-columns:1fr 1.05fr;padding:30px;gap:40px}}'
               '@media (prefers-reduced-motion:reduce){.bns,.bns-img img,.bns-img::after{animation:none}}</style>')
        lis = ''.join('<li>%s</li>' % x for x in s.get('items', []))
        val = ('<div class="bns-val"><s>%s</s><b>%s</b></div>' % (s['value_old'], s.get('value_new', 'OFFERT'))) if s.get('value_old') else ''
        txt = ('<div class="bns-txt">%s%s<ul>%s</ul>%s%s</div>' % (
            head(s, center=False), val, lis,
            ('<a class="btn btn-main" href="#commander" data-order>%s</a>' % s['cta']) if s.get('cta') else '',
            ('<p class="bns-note">%s</p>' % s['note']) if s.get('note') else ''))
        inner = css + '<div class="bns rv">%s<figure class="bns-img"><img src="%s" alt="%s" loading="lazy" width="1000" height="1250"></figure>%s</div>' % (
            ('<span class="bns-rib">%s</span>' % s['ribbon']) if s.get('ribbon') else '', img(s['image']), s.get('alt', ''), txt)
        return wrap(s, sid, inner)

    # section "timeline" : à quoi s'attendre, étape par étape (délais réalistes, sans promesse)
    def s_timeline(s, sid):
        its = s.get('items', [])
        if not its: return ''
        css = ('<style>.tl{list-style:none;margin:0;padding:0;display:grid;gap:14px;position:relative}'
               '.tl::before{content:"";position:absolute;left:27px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--accent),var(--accent2))}'
               '.tl li{position:relative;display:grid;grid-template-columns:56px 1fr;gap:14px;align-items:start}'
               '.tl-dot{width:56px;height:56px;border-radius:50%%;display:grid;place-items:center;background:var(--surface);border:2px solid var(--accent);'
               'font-weight:800;font-size:13px;line-height:1.05;text-align:center;color:var(--accent);box-shadow:0 6px 18px rgba(0,0,0,.08);z-index:1}'
               '.tl-card{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:14px 16px}'
               '.tl-card b{display:block;font-size:16px;margin-bottom:3px}.tl-card p{margin:0;color:var(--muted);font-size:14.5px}'
               '.tl-note{margin:18px 0 0;font-size:13px;color:var(--muted);text-align:center}'
               '@media (min-width:900px){.tl{grid-template-columns:repeat(%d,1fr);gap:18px}.tl::before{left:8%%;right:8%%;top:27px;bottom:auto;width:auto;height:2px;'
               'background:linear-gradient(90deg,var(--accent),var(--accent2))}.tl li{grid-template-columns:1fr;justify-items:center;text-align:center}}</style>' % len(its))
        lis = ''.join('<li class="rv"><span class="tl-dot">%s</span><div class="tl-card"><b>%s</b><p>%s</p></div></li>' % (x['when'], x['title'], x['text']) for x in its)
        note = ('<p class="tl-note">%s</p>' % s['note']) if s.get('note') else ''
        return wrap(s, sid, css + head(s) + '<ol class="tl">%s</ol>%s' % (lis, note))

    def s_specs(s, sid):
        rows = [r for r in s.get('rows', []) if r.get('value')]
        if not rows: return ''
        ul = '<ul class="specs card">%s</ul>' % ''.join('<li><span>%s</span><b>%s</b></li>' % (r['label'], r['value']) for r in rows)
        if s.get('image'):
            inner = '<div class="specs-wrap"><div class="specs-media rv"><img src="%s" alt="%s" loading="lazy"></div><div class="rv">%s%s</div></div>' % (
                img(s['image']), s.get('alt', ''), head(s, center=False), ul)
        else:
            inner = head(s) + '<div class="specs-wrap solo rv">%s</div>' % ul
        return wrap(s, sid, inner)

    def s_compare(s, sid):
        cols, rows = s.get('columns', []), s.get('rows', [])
        if len(cols) < 2 or not rows: return ''
        hl = s.get('highlight', 1)
        def cell(v, j):
            cls = ' class="hl"' if j == hl else ''
            if str(v).lower() in ('oui', 'yes', 'true', '1'): v = '<span class="yes">✓</span>'
            elif str(v).lower() in ('non', 'no', 'false', '0', ''): v = '—'
            return '<td%s>%s</td>' % (cls, v)
        th = '<tr><th></th>%s</tr>' % ''.join('<th%s>%s</th>' % (' class="hl"' if j + 1 == hl else '', x) for j, x in enumerate(cols))
        trs = ''.join('<tr><td>%s</td>%s</tr>' % (r['label'], ''.join(cell(v, j + 1) for j, v in enumerate(r['values']))) for r in rows)
        return wrap(s, sid, head(s) + '<div class="cmp-wrap rv"><table class="cmp%s">%s%s</table></div>' % (' cmp-2' if len(cols) <= 2 else '', th, trs))

    def s_included(s, sid):
        it = s.get('items', [])
        if not it: return ''
        figs = ''.join(
            ('<figure class="card rv"><div class="im"><img src="%s" alt="%s" loading="lazy"></div><figcaption>%s</figcaption></figure>' % (img(x['image']), x['label'], x['label']))
            if x.get('image') else
            ('<figure class="card noimg rv"><figcaption><span class="ico">%s</span>%s</figcaption></figure>' % (svg(x.get('icon', 'box')), x['label']))
            for x in it)
        return wrap(s, sid, head(s) + '<div class="incl" style="--n:%d">%s</div>' % (min(len(it), 4), figs))

    def s_reviews(s, sid):
        it = [r for r in s.get('items', []) if r.get('text') and r.get('name')]
        if not it: return ''   # uniquement de vrais avis fournis par le marchand
        cards = ''.join('<figure class="review card rv">%s<p>%s</p><cite>%s</cite></figure>'
                        % (('<span class="stars" aria-label="%d sur 5">%s</span>' % (r.get('stars', 5), '★' * r.get('stars', 5))) if r.get('stars', 5) else '',
                           r['text'], r['name']) for r in it)
        return wrap(s, sid, head(s) + '<div class="reviews">%s</div>' % cards)

    def s_offer(s, sid):
        terms = ''.join('<div><b>%s :</b> %s</div>' % (lbl, s[k]) for k, lbl in (('delivery', 'Livraison'), ('payment', 'Paiement'), ('returns', 'Retours'), ('guarantee', 'Garantie')) if s.get(k))
        cd = ''
        if s.get('ends_at'):
            cd = ('<div class="countdown" data-ends="%s">%s<div class="cd">%s</div></div>'
                  % (s['ends_at'], s.get('ends_label', 'L’offre se termine dans'),
                     ''.join('<span data-u>00<small>%s</small></span>' % u for u in ('jours', 'h', 'min', 's'))))
        body = ('<div class="offer-body">%s%s%s%s<div class="offer-price">%s</div>%s%s%s<a class="btn btn-main" href="#commander" data-order>%s</a></div>'
                % (('<span class="pill">%s</span>' % s['kicker']) if s.get('kicker') else '',
                   '<h2 class="h">%s</h2>' % em(s.get('title', 'Votre commande')),
                   ('<p>%s</p>' % s['text']) if s.get('text') else '',
                   ('<ul class="offer-list">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (tick, x) for x in s['items'])) if s.get('items') else '',
                   price_row(), deal(), cd,
                   ('<div class="offer-terms">%s</div>' % terms) if terms else '',
                   s.get('cta', 'Commander — payer à la livraison')))
        media = ('<div class="offer-media"><img src="%s" alt="%s" loading="lazy"></div>' % (img(s['image']), s.get('alt', ''))) if s.get('image') else ''
        return wrap(s, sid, '<div class="offer card %s rv">%s%s</div>' % ('' if media else 'solo', media, body))

    def s_packs(s, sid):
        """Offres au choix (ex. 1 flacon / 2 flacons). Chaque bouton ouvre le formulaire de commande."""
        it = s.get('items', [])
        if not it: return ''
        cards = ''.join(
            '<article class="pack card%s rv">%s%s<div class="pack-body"><span class="pack-name">%s</span><h3 class="h">%s</h3>'
            '<div class="pack-price"><b>%s<small>%s</small></b>%s</div>%s%s'
            '<a class="btn %s" href="#commander" data-order data-pack="%s">%s%s</a></div></article>'
            % (' best' if x.get('best') else '',
               ('<span class="pack-flag">%s</span>' % x['flag']) if x.get('flag') else '',
               ('<div class="pack-img"><img src="%s" alt="%s" loading="lazy"></div>' % (img(x['image']), x.get('alt', x['title']))) if x.get('image') else '',
               x.get('name', ''), em(x['title']), x['price'], cfg.get('currency', ''),
               ('<s>%s %s</s>' % (x['old'], cfg.get('currency', ''))) if x.get('old') else '',
               ('<span class="pack-note">%s</span>' % x['note']) if x.get('note') else '',
               ('<ul class="offer-list">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (tick, y) for y in x['points'])) if x.get('points') else '',
               'btn-main' if x.get('best') else 'btn-line', x.get('name', x['title']), x.get('cta', 'Je choisis cette offre'), ARROW)
            for x in it)
        foot = ('<p class="pack-foot rv">%s</p>' % s['note']) if s.get('note') else ''
        return wrap(s, sid, head(s) + '<div class="packs" style="--n:%d">%s</div>%s' % (min(len(it), 3), cards, foot))

    def s_faq(s, sid):
        it = s.get('items', [])
        if not it: return ''
        det = ''.join('<details class="card"><summary>%s<i aria-hidden="true"></i></summary><p class="a">%s</p></details>' % (q['q'], q['a']) for q in it)
        s2 = dict(s); s2.setdefault('kicker', 'Questions fréquentes')
        return wrap(s2, sid, head(s2) + '<div class="faq rv">%s</div>' % det)

    def s_cta(s, sid):
        inner = ('<div class="cta rv"><div><h2 class="h">%s%s</h2>%s</div><div class="cta-card"><div class="price-row" style="justify-content:center">%s</div>%s'
                 '<span class="note">%s</span><a class="btn btn-main" href="#commander" data-order id="finalOrder">%s%s</a></div></div>'
                 % (em(s.get('title', 'Prêt à commander ?')), (' <em>%s</em>' % s['em']) if s.get('em') else '',
                    ('<p>%s</p>' % s['text']) if s.get('text') else '', price_row(False), deal(' center'),
                    s.get('note', 'Paiement à la livraison'), s.get('button', 'Commander maintenant'), ARROW))
        return '    <section style="padding:0 0 clamp(40px,6vw,72px)" id="%s"><div class="wrap">%s</div></section>' % (sid, inner)

    R = {'trust': s_trust, 'stats': s_stats, 'marquee': s_marquee, 'problem': s_problem, 'benefits': s_benefits,
         'showcase': s_showcase, 'video': s_video, 'bonus': s_bonus, 'timeline': s_timeline, 'demo': s_demo, 'gallery': s_gallery, 'beforeafter': s_beforeafter, 'specs': s_specs,
         'compare': s_compare, 'included': s_included, 'reviews': s_reviews, 'offer': s_offer, 'packs': s_packs, 'faq': s_faq, 'cta': s_cta}

    out_sections, nav, seen = [hero], [], {}
    for s in cfg.get('sections', []):
        t = s.get('type')
        if t not in R:
            raise SystemExit('Section inconnue « %s ». Choix : %s' % (t, ', '.join(R)))
        seen[t] = seen.get(t, 0) + 1
        sid = t if seen[t] == 1 else '%s-%d' % (t, seen[t])
        html = R[t](s, sid)
        if html:
            out_sections.append(html)
            if s.get('nav'): nav.append('<a href="#%s">%s</a>' % (sid, s['nav']))
    if not any(s.get('type') == 'cta' for s in cfg.get('sections', [])):
        out_sections.append(s_cta({}, 'final'))
    c['sections_html'] = '\n\n'.join(out_sections)
    c['nav_html'] = ''.join(nav[:5])

    out = tpl
    for k, v in c.items():
        if isinstance(v, str):
            out = out.replace('[[%s]]' % k, v)
    return out
