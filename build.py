import os, re, shutil, zipfile, pathlib
root = pathlib.Path('.')
dist = root / 'dist'
if dist.exists():
    shutil.rmtree(dist)
dist.mkdir()
with zipfile.ZipFile('miskatul-website-netlify.zip') as z:
    z.extractall(dist)
if not (dist / 'index.html').exists():
    hits = list(dist.rglob('index.html'))
    if hits:
        src = hits[0].parent
        for p in list(src.iterdir()):
            shutil.move(str(p), str(dist / p.name))
        shutil.rmtree(src, ignore_errors=True)
shutil.rmtree(dist / '__MACOSX', ignore_errors=True)
shutil.copyfile('OG_20261219_165831_0000_7_5hht.png', dist / 'og-image.png')
idx = dist / 'index.html'
html = idx.read_text(encoding='utf-8', errors='ignore')
html = html.replace('miskatulmiskat.netlify.app', 'miskatulmiskat.pages.dev')
html = re.sub(r'<meta[^>]+(?:property|name)=["\'](?:og:image(?::[a-z_]+)?|og:url|twitter:image|twitter:card)["\'][^>]*>', '', html, flags=re.I)
tags = ('<meta property="og:url" content="https://miskatulmiskat.pages.dev/">\n'
        '<meta property="og:image" content="https://miskatulmiskat.pages.dev/og-image.png">\n'
        '<meta property="og:image:type" content="image/png">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:image" content="https://miskatulmiskat.pages.dev/og-image.png">\n')
if '</head>' in html.lower():
    html = re.sub(r'</head>', tags + '</head>', html, count=1, flags=re.I)
else:
    html = tags + html
idx.write_text(html, encoding='utf-8')
print('Built dist:', sorted(os.listdir(dist)))
