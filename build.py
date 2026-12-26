import html, os, re, sys
src, out = sys.argv[1], sys.argv[2]

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'([\w.]+@[\w.]+\.\w+)', r'<a href="mailto:\1">\1</a>', t)

def convert(md):
    res = []
    for block in re.split(r'\n\s*\n', md.strip()):
        lines = block.split('\n')
        if lines[0].startswith('## '):
            res.append(f'<h2>{inline(lines[0][3:])}</h2>')
        elif lines[0].startswith('# '):
            res.append(f'<h1>{inline(lines[0][2:])}</h1>')
        elif lines[0].startswith('- '):
            res.append('<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>')
        else:
            res.append('<p>' + '<br>'.join(inline(l.rstrip()) for l in lines) + '</p>')
    return '\n'.join(res)

CSS = '''
:root{color-scheme:light;--sky:#CBEAF7;--ink:#17324D;--soft:#4D6478;--link:#0F6B43;--hill:#1F5F3B}
*{box-sizing:border-box}
html{background:var(--hill)}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--sky);color:var(--ink);font:17px/1.6 ui-rounded,"SF Pro Rounded",system-ui,-apple-system,sans-serif}
.wrap{flex:1;width:100%;max-width:680px;margin:0 auto;padding:0 20px 24px}
header{display:flex;justify-content:space-between;align-items:center;padding-top:20px}
h1{font-size:2.1rem;margin:0}
h2{font-size:1.7rem;line-height:1.25;margin:28px 0 4px}
h3{font-size:1.2rem;line-height:1.35;margin:0 0 6px}
a{color:var(--link);font-weight:700}
.pill{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;background:#fff;color:var(--ink);text-decoration:none;border-radius:999px}
nav{position:sticky;top:0;z-index:1;display:flex;gap:8px;padding:12px 0;background:var(--sky)}
nav .pill{flex:1;padding:0 8px}
.soft{color:var(--soft);margin-top:0}
.card{background:#fff;border-radius:24px;padding:18px 20px;margin-top:14px}
.card p,.card ul{margin:8px 0}
ul{padding-left:1.2rem}
li{margin:6px 0}
h2{scroll-margin-top:72px}
.hill{display:block;width:100%;height:70px;background:var(--sky)}
#es{display:none}
body:has(#es:target,#es :target) #es{display:block}
body:has(#es:target,#es :target) #en{display:none}
'''

HILL = '<svg class="hill" viewBox="0 0 390 70" preserveAspectRatio="none" aria-hidden="true"><path fill="#1F5F3B" d="M0 38C70 18 150 22 230 40S340 40 390 14V70H0Z"/></svg>'

def section(md, anchor):
    title, _, body = convert(md).partition('</h1>')
    title = title.replace('<h1>', '')
    parts = body.split('<h2>')
    out_ = f'<h2 id="{anchor}">{title}</h2>\n'
    if len(parts) == 1:
        return out_ + f'<div class="card">{body}</div>\n'
    out_ += parts[0].replace('<p>', '<p class="soft">', 1)
    for p in parts[1:]:
        out_ += '<div class="card"><h3>' + p.replace('</h2>', '</h3>') + '</div>\n'
    return out_

text = lambda n: open(os.path.join(src, n), encoding='utf-8').read()
mail = 'nopi.screentime@gmail.com'

def language(code, lang, other, other_code, prefix, labels, docs):
    links = ''.join(f'<a class="pill" href="#{prefix}{k}">{v}</a>' for k, v in zip(('privacy', 'terms', 'support'), labels))
    body = ''.join(section(d, prefix + k) for k, d in zip(('privacy', 'terms', 'support'), docs))
    return f'''<div id="{code}" lang="{lang}">
<header><h1>Nopi</h1><a class="pill" href="#{other_code}" lang="{other_code}">{other}</a></header>
<nav>{links}</nav>
{body}</div>
'''

en = language('en', 'en', 'Español', 'es', '', ('Privacy', 'Terms', 'Support'), (
    text('privacy-policy.en.md'), text('terms.en.md'),
    f'# Support\n\nQuestions, problems or ideas? Write to us at {mail}.\n\nIt helps to include your iPhone model, your iOS version and what happened.'))
es = language('es', 'es', 'English', 'en', 'es-', ('Privacidad', 'Términos', 'Soporte'), (
    text('politica-de-privacidad.es.md'), text('terminos.es.md'),
    f'# Soporte\n\n¿Tienes preguntas, problemas o ideas? Escríbenos a {mail}.\n\nAyuda que nos cuentes tu modelo de iPhone, tu versión de iOS y qué pasó.'))

def write(path, doc):
    os.makedirs(os.path.join(out, path), exist_ok=True)
    open(os.path.join(out, path, 'index.html'), 'w', encoding='utf-8').write(doc)

write('', f'''<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nopi: privacy, terms and support</title><style>{CSS}</style></head>
<body>
<div class="wrap">
{es}{en}</div>
{HILL}
</body>
</html>
''')

# The first published addresses keep working.
for k in ('privacy', 'terms', 'support'):
    write(k, f'''<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Nopi</title>
<script>location.replace('../#' + (location.hash === '#es' ? 'es-' : '') + '{k}')</script>
<meta http-equiv="refresh" content="1;url=../#{k}"></head>
<body><a href="../#{k}">Nopi</a></body>
</html>
''')
