#!/usr/bin/env python3
"""CanoLang site derleyicisi.

content/ klasöründeki Türkçe YAML kaynaklarından tr/ ve en/ HTML sayfalarını üretir.

İngilizce metin sırası:
  1. content/i18n/overrides.yaml  (elle yazılmış çeviri, her zaman öncelikli)
  2. content/i18n/cache.yaml      (otomatik çeviri önbelleği)
  3. Eksikse DeepL ile otomatik çeviri (DEEPL_API_KEY ortam değişkeni gerekir)
  4. Anahtar yoksa ve çeviri yapılamıyorsa Türkçe metin kullanılır (uyarı verilir)

Kullanım (yerelde):  python scripts/build.py
"""
import os, sys, re, html, hashlib
import yaml
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr'}
TEXT_ATTRS = {'alt', 'title', 'aria-label'}
MISSING = []


def load(path):
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def save(data, path, header=''):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(header)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=10000, default_flow_style=False)


SITE = load('content/site.yaml')
CACHE = load('content/i18n/cache.yaml') or {}
OVER = load('content/i18n/overrides.yaml') or {}
CACHE.setdefault('text', {}); CACHE.setdefault('links', {})
OVER.setdefault('text', {}); OVER.setdefault('links', {})
PAGES = SITE['pages']
BY_KEY = {p['key']: p for p in PAGES}
TR_TO_EN = {p['tr']: p['en'] for p in PAGES}
TR_TO_KEY = {p['tr']: p['key'] for p in PAGES}
CSS_VER = hashlib.md5(open('assets/css/style.css', 'rb').read()).hexdigest()[:8]
URL = SITE['site']['url']


# ---------- Çeviri ----------
def deepl_translate(texts):
    key = os.environ.get('DEEPL_API_KEY', '').strip()
    if not key or not texts:
        return None
    base = 'https://api-free.deepl.com' if key.endswith(':fx') else 'https://api.deepl.com'
    out = []
    for i in range(0, len(texts), 50):
        chunk = texts[i:i + 50]
        r = requests.post(f'{base}/v2/translate',
                          headers={'Authorization': f'DeepL-Auth-Key {key}'},
                          json={'text': chunk, 'source_lang': 'TR', 'target_lang': 'EN-US',
                                'tag_handling': 'html'}, timeout=60)
        r.raise_for_status()
        out += [t['text'] for t in r.json()['translations']]
    return out


def prepare(texts):
    """Önbellekte olmayan metinleri DeepL ile çevirip önbelleğe yazar."""
    need = [t for t in dict.fromkeys(texts)
            if t not in OVER['text'] and t not in CACHE['text'] and t.strip()]
    if not need:
        return
    result = deepl_translate(need)
    if result is None:
        MISSING.extend(need)
        return
    for src, dst in zip(need, result):
        CACHE['text'][src] = dst
    save(CACHE, 'content/i18n/cache.yaml',
         '# OTOMATİK ÇEVİRİ ÖNBELLEĞİ. Betik tarafından yönetilir, elle düzenlemeyin.\n')


def collect_texts(node, acc):
    if isinstance(node, list):
        for n in node: collect_texts(n, acc)
        return
    if 'text' in node: acc.append(node['text'])
    for k in TEXT_ATTRS:
        if k in (node.get('attrs') or {}) and isinstance(node['attrs'][k], str):
            acc.append(node['attrs'][k])
    for c in node.get('children', []) or []:
        if 'raw' in c: continue
        collect_texts(c, acc)


def T(s):
    """Türkçe metni İngilizceye çevirir (önce elle, sonra otomatik)."""
    if s in OVER['text']: return OVER['text'][s]
    if s in CACHE['text']: return CACHE['text'][s]
    MISSING.append(s)
    return s


def L(href_or_id, is_id=False):
    """İngilizce sayfada bağlantı hedefini eşler."""
    v = href_or_id
    if v in OVER['links']: return OVER['links'][v]
    if v in CACHE['links']: return CACHE['links'][v]
    if v in TR_TO_EN: return TR_TO_EN[v]
    if v.startswith('#') and v[1:] in CACHE['links']:
        return '#' + CACHE['links'][v[1:]]
    return v


def link_in_text(s):
    return re.sub(r'href="([^"]+)"', lambda m: f'href="{L(m.group(1))}"', s)


# ---------- HTML üretimi ----------
def attrs_str(attrs, lang):
    out = ''
    for k, v in (attrs or {}).items():
        if v is None:
            out += f' {k}'
            continue
        if lang == 'en':
            if k in TEXT_ATTRS: v = T(v)
            elif k == 'href' and not v.startswith('http') and not v.startswith('mailto:'): v = L(v)
            elif k == 'id': v = CACHE['links'].get(v, OVER['links'].get(v, v))
        out += f' {k}="{html.escape(str(v), quote=True)}"'
    return out


def render(node, lang, depth=0):
    pad = '  ' * depth
    tag = node['tag']
    a = attrs_str(node.get('attrs'), lang)
    if tag in VOID:
        return f'{pad}<{tag}{a}>'
    if 'text' in node:
        t = node['text']
        if lang == 'en':
            t = link_in_text(T(t))
        return f'{pad}<{tag}{a}>{t}</{tag}>'
    kids = node.get('children') or []
    if not kids:
        return f'{pad}<{tag}{a}></{tag}>'
    lines = []
    for c in kids:
        if 'raw' in c:
            lines.append(pad + '  ' + c['raw'])
        else:
            lines.append(render(c, lang, depth + 1))
    return f'{pad}<{tag}{a}>\n' + '\n'.join(lines) + f'\n{pad}</{tag}>'


def header_html(page_key, lang):
    items = []
    for n in SITE['nav']:
        target = BY_KEY[n['page']]
        href = target['tr'] if lang == 'tr' else target['en']
        label = n['label'] if lang == 'tr' else T(n['label'])
        cur = ' aria-current="page"' if n['page'] == page_key else ''
        items.append(f'<a href="{href}"{cur}>{label}</a>')
    cur = BY_KEY[page_key]
    tr_href = f'../tr/{cur["tr"]}'
    en_href = f'../en/{cur["en"]}'
    sel_tr = ' selected' if lang == 'tr' else ''
    sel_en = ' selected' if lang == 'en' else ''
    lbl = 'Dil' if lang == 'tr' else 'Language'
    home = 'index.html'
    return (f'<header class="top"><div class="wrap">\n'
            f'<a class="brand" href="{home}"><img class="logo" src="../assets/img/icon-2.png" alt="">{SITE["site"]["brand"]}</a>\n'
            f'<nav class="menu" aria-label="Menu">{"".join(items)}\n'
            f'<select class="lang" aria-label="{lbl}" data-tr="{tr_href}" data-en="{en_href}">\n'
            f'<option value="tr"{sel_tr}>Türkçe</option>\n'
            f'<option value="en"{sel_en}>English</option>\n'
            f'</select></nav>\n</div></header>')


def footer_html(lang):
    copy = SITE['footer']['copyright'] if lang == 'tr' else T(SITE['footer']['copyright'])
    if lang == 'en':
        copy = link_in_text(copy)
    links = []
    for n in SITE['nav']:
        target = BY_KEY[n['page']]
        href = target['tr'] if lang == 'tr' else target['en']
        label = n['label'] if lang == 'tr' else T(n['label'])
        links.append(f'<a href="{href}">{label}</a>')
    return (f'<footer class="foot"><div class="wrap">\n<div>{copy}</div>\n'
            f'<nav class="foot-links">{"".join(links)}</nav>\n</div></footer>')


def page_html(page, lang):
    tr_file = page['tr']
    en_file = page['en']
    title = page['title'] if lang == 'tr' else T(page['title'])
    desc = page['description'] if lang == 'tr' else T(page['description'])
    if lang == 'en':
        desc = desc or ''
    t_esc = html.escape(title, quote=False)
    d_esc = html.escape(desc, quote=True)
    canon = f"{URL}{lang}/{tr_file if lang == 'tr' else en_file}"
    alt_tr = f"{URL}tr/{tr_file}"
    alt_en = f"{URL}en/{en_file}"
    body = '\n'.join(render(n, lang, 0) for n in page['body'])
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t_esc}</title>
<meta name="description" content="{d_esc}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="tr" href="{alt_tr}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<meta property="og:title" content="{t_esc}">
<meta property="og:description" content="{d_esc}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{URL}assets/img/icon-2.png">
<link rel="icon" href="../assets/img/icon-2.png">
<link rel="stylesheet" href="../assets/css/style.css?v={CSS_VER}">
</head>
<body>
{header_html(page['key'], lang)}
<main>
{body}
</main>
{footer_html(lang)}
<script src="../assets/js/main.js"></script>
</body>
</html>
'''


def main():
    # 1) Çevrilecek tüm Türkçe metinleri topla ve eksikleri çevir
    texts = []
    for p in PAGES:
        src = load(f"content/{p['source']}")
        p['title'] = src['title']; p['description'] = src.get('description', '')
        p['body'] = src['body']
        texts.append(p['title']); texts.append(p['description'])
        collect_texts(p['body'], texts)
    texts += [n['label'] for n in SITE['nav']] + [SITE['footer']['copyright']]
    prepare([t for t in texts if t])

    # 2) Sayfaları yaz
    for p in PAGES:
        with open(f"tr/{p['tr']}", 'w', encoding='utf-8', newline='\n') as f:
            f.write(page_html(p, 'tr'))
        with open(f"en/{p['en']}", 'w', encoding='utf-8', newline='\n') as f:
            f.write(page_html(p, 'en'))

    # 3) Uyarılar
    missing = sorted(set(MISSING))
    print(f'{len(PAGES)} sayfa üretildi (tr ve en). CSS sürümü: {CSS_VER}')
    if missing:
        print(f'UYARI: {len(missing)} metin için İngilizce çeviri bulunamadı; Türkçe kullanıldı.')
        print('       Çeviri anahtarını content/i18n/overrides.yaml içine ekleyebilir')
        print('       ya da DEEPL_API_KEY tanımlayıp betiği yeniden çalıştırabilirsiniz.')
        for m in missing[:20]:
            print('   -', m[:90])


if __name__ == '__main__':
    main()
