#!/usr/bin/env python3
"""Tek seferlik kurulum betiği.

Mevcut tr/ ve en/ HTML sayfalarını okur:
  * Türkçe içeriği content/pages/*.yaml dosyalarına yazar (tek kaynak).
  * Türkçe ve İngilizce metin eşleşmelerini content/i18n/cache.yaml dosyasına yazar.
  * Menü, alt bilgi ve site ayarlarını content/site.yaml dosyasına yazar.

Bu betik bir kez çalıştırılır. Sonrasında içerik yalnızca content/ klasöründen yönetilir.
"""
import sys, os
import yaml
from html.parser import HTMLParser

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr'}
INLINE = {'strong','em','b','i','a','span','small','code','br'}
TEXT_ATTRS = {'alt', 'title', 'aria-label'}
LINK_ATTRS = {'href', 'id'}

PAGES = [
    ('home', 'index.html', 'index.html'),
    ('features', 'ozellikler.html', 'features.html'),
    ('releases', 'surum-notlari.html', 'release-notes.html'),
    ('privacy', 'gizlilik.html', 'privacy.html'),
    ('terms', 'kosullar.html', 'terms.html'),
    ('about', 'hakkinda.html', 'about.html'),
    ('contact', 'iletisim.html', 'contact.html'),
]
TR_TO_KEY = {tr: key for key, tr, en in PAGES}


class Node:
    def __init__(self, tag, attrs=()):
        self.tag = tag
        self.attrs = list(attrs)
        self.children = []


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = Node('#root')
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, d):
        self.stack[-1].children.append(d)

    def handle_entityref(self, n):
        self.stack[-1].children.append(f'&{n};')

    def handle_charref(self, n):
        self.stack[-1].children.append(f'&#{n};')


def parse(path):
    p = Parser()
    with open(path, encoding='utf-8') as f:
        p.feed(f.read())
    p.close()
    return p.root


def find(node, tag, cls=None):
    for c in node.children:
        if isinstance(c, Node):
            if c.tag == tag and (cls is None or cls in ((dict(c.attrs).get('class')) or '').split()):
                return c
            r = find(c, tag, cls)
            if r is not None:
                return r
    return None


def attr_str(attrs):
    return ''.join(f' {k}' if v is None else f' {k}="{v}"' for k, v in attrs)


def inline(children):
    out = ''
    for c in children:
        if isinstance(c, str):
            out += c
        elif c.tag in VOID:
            out += f'<{c.tag}{attr_str(c.attrs)}>'
        else:
            out += f'<{c.tag}{attr_str(c.attrs)}>{inline(c.children)}</{c.tag}>'
    import re
    return re.sub(r'\s+', ' ', out).strip()


def to_yaml(n):
    d = {'tag': n.tag}
    if n.attrs:
        d['attrs'] = {k: v for k, v in n.attrs}
    if n.tag in VOID:
        return d
    if all(isinstance(c, str) or c.tag in INLINE for c in n.children) and n.children:
        d['text'] = inline(n.children)
        return d
    kids = [c for c in n.children if not (isinstance(c, str) and not c.strip())]
    if not kids:
        return d
    d['children'] = [({'raw': c.strip()} if isinstance(c, str) else to_yaml(c)) for c in kids]
    return d


class Sink:
    def __init__(self):
        self.text = {}
        self.links = {}
        self.warn = []


def walk(a, b, sink, where):
    if a.get('tag') != b.get('tag'):
        sink.warn.append(f'{where}: etiket farklı {a.get("tag")} / {b.get("tag")}')
        return
    for k, v in (a.get('attrs') or {}).items():
        bv = (b.get('attrs') or {}).get(k)
        if not isinstance(v, str) or not isinstance(bv, str):
            continue
        if k in TEXT_ATTRS:
            sink.text[v] = bv
        elif k in LINK_ATTRS:
            sink.links[v] = bv
    if 'text' in a and 'text' in b:
        sink.text[a['text']] = b['text']
    elif 'children' in a and 'children' in b:
        ca = [c for c in a['children'] if 'raw' not in c]
        cb = [c for c in b['children'] if 'raw' not in c]
        if len(ca) != len(cb):
            sink.warn.append(f'{where}: çocuk sayısı farklı ({len(ca)} / {len(cb)}), bu dal eşleştirilmedi')
            return
        for i, (x, y) in enumerate(zip(ca, cb)):
            walk(x, y, sink, f'{where}/{a["tag"]}[{i}]')
    elif 'text' in a or 'text' in b:
        sink.warn.append(f'{where}: metin/yapı uyuşmuyor')


def dump(data, path, header):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(header)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=10000, default_flow_style=False)


def main():
    os.chdir(ROOT)
    sink = Sink()
    site_nav = None
    footer_copy = None
    pages_meta = []
    for key, tr_file, en_file in PAGES:
        tr = parse(f'tr/{tr_file}')
        en = parse(f'en/{en_file}')
        title_tr = inline(find(tr, 'title').children)
        title_en = inline(find(en, 'title').children)
        desc_tr = dict(find(tr, 'meta', None) and [] or [])
        desc_tr = ''
        desc_en = ''
        for n in tr.children:
            pass
        def meta_desc(root):
            def rec(n):
                for c in n.children:
                    if isinstance(c, Node):
                        if c.tag == 'meta' and dict(c.attrs).get('name') == 'description':
                            return dict(c.attrs).get('content', '')
                        r = rec(c)
                        if r is not None:
                            return r
                return None
            return rec(root)
        desc_tr = meta_desc(tr) or ''
        desc_en = meta_desc(en) or ''
        sink.text[title_tr] = title_en
        if desc_tr: sink.text[desc_tr] = desc_en

        main_tr = find(tr, 'main')
        main_en = find(en, 'main')
        body_tr = [to_yaml(c) for c in main_tr.children if isinstance(c, Node)]
        body_en = [to_yaml(c) for c in main_en.children if isinstance(c, Node)]
        if len(body_tr) != len(body_en):
            sink.warn.append(f'{key}: üst düzey blok sayısı farklı')
        for i, (x, y) in enumerate(zip(body_tr, body_en)):
            walk(x, y, sink, f'{key}[{i}]')

        pages_meta.append({'key': key, 'tr': tr_file, 'en': en_file, 'title': title_tr,
                           'description': desc_tr, 'body': body_tr})

        if key == 'home':
            nav_tr = find(tr, 'nav', 'menu')
            nav_en = find(en, 'nav', 'menu')
            items_tr = [c for c in nav_tr.children if isinstance(c, Node) and c.tag == 'a']
            items_en = [c for c in nav_en.children if isinstance(c, Node) and c.tag == 'a']
            site_nav = []
            for a_tr, a_en in zip(items_tr, items_en):
                href_tr = dict(a_tr.attrs)['href']
                href_en = dict(a_en.attrs)['href']
                lbl_tr = inline(a_tr.children)
                lbl_en = inline(a_en.children)
                sink.links[href_tr] = href_en
                sink.text[lbl_tr] = lbl_en
                site_nav.append({'page': TR_TO_KEY.get(href_tr, href_tr), 'label': lbl_tr})
            ft_tr = find(tr, 'footer')
            ft_en = find(en, 'footer')
            div_tr = [c for c in find(ft_tr, 'div').children if isinstance(c, Node) and c.tag == 'div']
            div_en = [c for c in find(ft_en, 'div').children if isinstance(c, Node) and c.tag == 'div']
            footer_copy = inline(div_tr[0].children) if div_tr else inline(find(ft_tr, 'div').children)
            fc_en = inline(div_en[0].children) if div_en else inline(find(ft_en, 'div').children)
            sink.text[footer_copy] = fc_en

    os.makedirs('content/pages', exist_ok=True)
    os.makedirs('content/i18n', exist_ok=True)
    for pm in pages_meta:
        dump({'key': pm['key'], 'title': pm['title'], 'description': pm['description'], 'body': pm['body']},
             f"content/pages/{pm['key']}.yaml",
             '# Bu dosya bir sayfanın TÜRKÇE içeriğidir. Düzenleme notları için content/README.md dosyasına bakın.\n'
             '# text: satırındaki metin değiştirildiğinde İngilizce çevirisi otomatik üretilir.\n'
             '# tag: HTML etiketi, attrs: etiket özellikleri, text: metin, children: alt öğeler.\n')

    site = {
        'site': {'url': 'https://canomorph.github.io/canolang.github.io/', 'brand': 'CanoLang',
                 'default_lang': 'tr'},
        'nav': site_nav,
        'footer': {'copyright': footer_copy},
        'pages': [{'key': k, 'tr': t, 'en': e, 'source': f'pages/{k}.yaml'} for k, t, e in PAGES],
    }
    dump(site, 'content/site.yaml',
         '# Site genel ayarları: adres, menü, alt bilgi ve sayfa eşleşmeleri.\n'
         '# Menüye yeni sayfa eklemek için nav bölümüne ve pages bölümüne satır ekleyin.\n'
         '# Ayrıntılar için content/README.md dosyasına bakın.\n')

    cache = {'text': {}, 'links': {}}
    for k, v in sink.text.items():
        cache['text'][k] = v
    for k, v in sink.links.items():
        cache['links'][k] = v
    dump(cache, 'content/i18n/cache.yaml',
         '# OTOMATİK ÇEVİRİ ÖNBELLEĞİ. Betik tarafından yönetilir, elle düzenlemeyin.\n'
         '# Anahtar: Türkçe metin, değer: İngilizce karşılığı.\n')
    dump({'text': {}, 'links': {}}, 'content/i18n/overrides.yaml',
         '# ELLE ÇEVİRİ (ÖNCELİKLİ). Türkçe metni birebir anahtar olarak yazıp İngilizce karşılığını verin.\n'
         '# Örnek:\n#   text:\n#     "Ücretsiz indir": "Download for free"\n')

    print(f'{len(pages_meta)} sayfa, {len(cache["text"])} metin ve {len(cache["links"])} bağlantı eşleşmesi yazıldı.')
    for pm in pages_meta:
        pass
    for w in sink.warn:
        print('UYARI:', w)


if __name__ == '__main__':
    main()
