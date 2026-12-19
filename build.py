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
html = re.sub(r'<meta[^>]+(?:property|name)=.?(?:og:image(?::[a-z_]+)?|og:url|twitter:image|twitter:card)[^>]*>', '', html, flags=re.I)
tags = ('<meta property="og:url" content="https://miskatulmiskat.pages.dev/">\n'
        '<meta property="og:image" content="https://miskatulmiskat.pages.dev/og-image.png">\n'
        '<meta property="og:image:type" content="image/png">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:image" content="https://miskatulmiskat.pages.dev/og-image.png">\n')
if '</head>' in html.lower():
    html = re.sub(r'</head>', tags + '</head>', html, count=1, flags=re.I)
else:
    html = tags + html

# ---- Study Cracker download page at /download ----
dl = dist / 'download'
dl.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile('study-cracker-download-cloudflare.zip') as z:
    z.extractall(dl)
shutil.rmtree(dl / '__MACOSX', ignore_errors=True)
if not (dl / 'index.html').exists():
    hits = sorted(dl.rglob('index.html'), key=lambda p: len(p.parts))
    if hits:
        src = hits[0].parent
        for p in list(src.iterdir()):
            dest = dl / p.name
            if dest.exists() and dest != p:
                if dest.is_dir():
                    shutil.rmtree(dest)
                else:
                    dest.unlink()
            shutil.move(str(p), str(dest))
        if src != dl:
            shutil.rmtree(src, ignore_errors=True)
apks = sorted(dl.rglob('*.apk'), key=lambda p: len(p.parts))
apk_rel = apks[0].relative_to(dl).as_posix() if apks else ''
logos = [p for p in dl.rglob('*') if p.is_file() and p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp', '.svg') and ('logo' in p.name.lower() or 'icon' in p.name.lower())]
logo_rel = sorted(logos, key=lambda p: len(p.parts))[0].relative_to(dl).as_posix() if logos else ''
dpage = dl / 'index.html'
if dpage.exists():
    d = dpage.read_text(encoding='utf-8', errors='ignore')
    if re.search(r'<title>.*?</title>', d, flags=re.I | re.S):
        d = re.sub(r'<title>.*?</title>', '<title>Study Cracker | Track your time</title>', d, count=1, flags=re.I | re.S)
    elif '</head>' in d.lower():
        d = re.sub(r'</head>', '<title>Study Cracker | Track your time</title></head>', d, count=1, flags=re.I)
    def fix_home(m):
        tag, href, text = m.group(1), m.group(2).strip(chr(34) + chr(39)), m.group(3)
        plain = re.sub(r'<[^>]+>', ' ', text).strip().lower()
        if any(w in plain for w in ('home', 'back', 'biography', 'main site', 'miskatul miskat')) or href in ('index.html', './index.html', '../index.html', '../', 'https://miskatulmiskat.pages.dev', 'https://miskatulmiskat.pages.dev/'):
            tag = re.sub(r'href\s*=\s*[^ >]+', 'href="/"', tag, count=1, flags=re.I)
        return tag + text + '</a>'
    d = re.sub(r'(<a\b[^>]*href\s*=\s*([^ >]+)[^>]*>)(.*?)</a>', fix_home, d, flags=re.I | re.S)
    if apk_rel:
        d = re.sub(r'href\s*=\s*[^ >]*\.apk[^ >]*', 'href="./' + apk_rel + '" download', d, flags=re.I)
    has_count = bool(re.search(r'(\d[\d,]*\+?\s*(?:downloads|downloaded)|download[-_ ]?count|downloads?[-_ ]?counter|id=[^ >]*download[^ >]*count)', d, flags=re.I))
    if 'sc-topbar' not in d:
        logo_img = ('<img src="./' + logo_rel + '" alt="Study Cracker logo" style="width:34px;height:34px;border-radius:9px;object-fit:cover">') if logo_rel else '<span style="font-size:24px">&#128218;</span>'
        count_badge = '' if has_count else '<span id="sc-dl-count" style="background:rgba(56,189,248,.15);color:#7dd3fc;border:1px solid rgba(56,189,248,.4);padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap">&#11015; 20+ downloads</span>'
        apk_btn = ('<a href="./' + apk_rel + '" download style="background:#0284c7;color:#fff;text-decoration:none;padding:8px 16px;border-radius:999px;font-size:14px;font-weight:700;white-space:nowrap">Download APK</a>') if apk_rel else ''
        bar = ('<div id="sc-topbar" style="position:sticky;top:0;z-index:9999;display:flex;align-items:center;gap:14px;flex-wrap:wrap;justify-content:space-between;padding:10px 18px;background:rgba(8,20,40,.96);color:#fff;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;box-shadow:0 2px 14px rgba(0,0,0,.25)">'
               '<a href="/" style="color:#7dd3fc;text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap">&larr; Back to homepage</a>'
               '<a href="/" style="display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none">' + logo_img +
               '<span style="line-height:1.15"><strong style="font-size:17px;display:block">Study Cracker</strong><span style="font-size:13px;color:#bae6fd">Track your time</span></span></a>'
               '<span style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">' + count_badge + apk_btn + '</span></div>')
        if re.search(r'<body[^>]*>', d, flags=re.I):
            d = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + bar, d, count=1, flags=re.I)
        else:
            d = bar + d
        if not has_count and apk_rel:
            script = ('<script>(function(){var b=document.getElementById("sc-dl-count");var n=parseInt(localStorage.getItem("scDownloads")||"0",10);'
                      'function show(){if(b)b.innerHTML="&#11015; "+(20+n)+"+ downloads";}show();'
                      'document.querySelectorAll("a[download]").forEach(function(a){a.addEventListener("click",function(){n++;localStorage.setItem("scDownloads",String(n));show();});});})();</script>')
            d = re.sub(r'</body>', lambda m: script + m.group(0), d, count=1, flags=re.I) if '</body>' in d.lower() else d + script
    dpage.write_text(d, encoding='utf-8')

# APK download headers for Cloudflare Pages
headers = dist / '_headers'
old = headers.read_text(encoding='utf-8', errors='ignore') if headers.exists() else ''
if '/download/*.apk' not in old:
    pad = chr(32) * 2
    headers.write_text(old.rstrip() + '\n\n/download/*.apk\n' + pad + 'Content-Type: application/vnd.android.package-archive\n' + pad + 'Content-Disposition: attachment\n', encoding='utf-8')

# ---- Professional Study Cracker section on the biography homepage ----
for f in dist.rglob('*'):
    if f.is_file() and f.suffix.lower() in ('.js', '.json', '.txt') and 'download' not in f.parts:
        t = f.read_text(encoding='utf-8', errors='ignore')
        nt = t.replace('https://miskatulmiskat-git.github.io/study-cracker-download/', '/download').replace('https://miskatulmiskat-git.github.io/study-cracker-download', '/download')
        if nt != t:
            f.write_text(nt, encoding='utf-8')
if 'study-cracker-download' not in html:
    logo_home = ('<img src="/download/' + logo_rel + '" alt="Study Cracker logo" style="width:76px;height:76px;border-radius:20px;object-fit:cover;box-shadow:0 10px 30px rgba(2,132,199,.45)">') if logo_rel else '<div style="width:76px;height:76px;border-radius:20px;background:linear-gradient(135deg,#0284c7,#38bdf8);display:flex;align-items:center;justify-content:center;font-size:38px">&#128218;</div>'
    section = ('<section id="study-cracker-download" style="background:linear-gradient(180deg,#071426,#0a1f3d);padding:72px 20px;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif">'
               '<div style="max-width:980px;margin:0 auto;background:rgba(255,255,255,.04);border:1px solid rgba(125,211,252,.25);border-radius:28px;padding:40px 34px;color:#e2e8f0;display:flex;gap:30px;flex-wrap:wrap;align-items:center;box-shadow:0 24px 60px rgba(0,0,0,.35)">'
               '<div style="flex:1 1 420px;min-width:260px"><div style="display:flex;gap:18px;align-items:center;margin-bottom:18px">' + logo_home +
               '<div><p style="margin:0;color:#38bdf8;font-weight:700;letter-spacing:.14em;font-size:12px;text-transform:uppercase">Featured Android App</p>'
               '<h2 style="margin:4px 0 2px;font-size:36px;line-height:1.1;color:#fff">Study Cracker</h2>'
               '<p style="margin:0;color:#7dd3fc;font-size:18px;font-weight:600">Track your time</p></div></div>'
               '<p style="margin:0 0 16px;font-size:17px;line-height:1.65;color:#cbd5e1">A focused study companion that helps you plan sessions, track your study time, and stay consistent every day. Download the Android app directly from the official download page.</p>'
               '<ul style="margin:0;padding:0;list-style:none;display:flex;gap:10px;flex-wrap:wrap">'
               '<li style="background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#bae6fd;padding:7px 13px;border-radius:999px;font-size:14px">&#9201; Study timer</li>'
               '<li style="background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#bae6fd;padding:7px 13px;border-radius:999px;font-size:14px">&#128200; Progress tracking</li>'
               '<li style="background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#bae6fd;padding:7px 13px;border-radius:999px;font-size:14px">&#11015; 20+ downloads</li></ul></div>'
               '<div style="flex:0 1 280px;min-width:240px;text-align:center;background:rgba(2,132,199,.12);border:1px solid rgba(125,211,252,.3);border-radius:22px;padding:28px 22px">'
               '<p style="margin:0 0 6px;color:#fff;font-size:20px;font-weight:700">Get the app</p>'
               '<p style="margin:0 0 20px;color:#94a3b8;font-size:14px;line-height:1.55">Free Android APK, direct from miskatulmiskat.pages.dev</p>'
               '<a href="/download" style="display:inline-block;background:linear-gradient(135deg,#0284c7,#38bdf8);color:#fff;text-decoration:none;font-weight:800;font-size:16px;padding:14px 28px;border-radius:999px;box-shadow:0 12px 28px rgba(2,132,199,.45)">&#11015; Download Study Cracker</a>'
               '<p style="margin:16px 0 0;color:#7dd3fc;font-size:13px;font-weight:600">20+ downloads &middot; Android</p></div>'
               '</div></section>')
    html = re.sub(r'</body>', lambda m: section + m.group(0), html, count=1, flags=re.I) if '</body>' in html.lower() else html + section
idx.write_text(html, encoding='utf-8')
print('Built dist:', sorted(os.listdir(dist)))
print('Download page files:', sorted(str(p.relative_to(dl)) for p in dl.rglob('*') if p.is_file()))
