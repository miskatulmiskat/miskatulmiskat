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


# ---- Final design polish ----
# 1) Homepage: no Featured App section. 2) Hero button is "Download App"
#    linking to /download. 3) Download page: no top back bar, only a home
#    icon in the corner and a Back to Homepage button at the very bottom.
# 4) Study Cracker project card links to /download, not the old GitHub page.
for f in dist.rglob('*'):
    if f.is_file() and f.suffix.lower() in ('.js', '.json', '.txt') and 'download' not in f.parts:
        t = f.read_text(encoding='utf-8', errors='ignore')
        nt = (t.replace('View Projects', 'Download App')
                .replace('https://github.com/miskatulmiskat/study-cracker/', '/download')
                .replace('https://github.com/miskatulmiskat/study-cracker', '/download')
                .replace('https://miskatulmiskat-git.github.io/study-cracker-download/', '/download')
                .replace('https://miskatulmiskat-git.github.io/study-cracker-download', '/download'))
        if nt != t:
            f.write_text(nt, encoding='utf-8')

home_fix = r'''<script id="mm-home-fixes">
(function () {
  function fix() {
    var featured = document.getElementById('study-cracker-download');
    if (featured) featured.remove();
    document.querySelectorAll('a, button').forEach(function (el) {
      var label = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (label.indexOf('View Projects') === 0 || label.indexOf('Download App') === 0) {
        var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        var node;
        while ((node = walker.nextNode())) {
          if (node.nodeValue.indexOf('View Projects') > -1) {
            node.nodeValue = node.nodeValue.replace('View Projects', 'Download App');
          }
        }
        if (el.tagName === 'A') {
          el.setAttribute('href', '/download');
          el.removeAttribute('target');
        }
        el.setAttribute('aria-label', 'Download App');
        el.setAttribute('data-mm-download', '1');
      }
      if (el.tagName === 'A') {
        var href = el.getAttribute('href') || '';
        var isStudyCrackerCard = el.querySelector('h3') && /Study Cracker/.test(el.textContent || '');
        if (/github\.com\/miskatulmiskat\/study-cracker/i.test(href) || /study-cracker-download/.test(href) || isStudyCrackerCard) {
          el.setAttribute('href', '/download');
          el.removeAttribute('target');
          el.removeAttribute('rel');
        }
      }
    });
  }
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-mm-download="1"]');
    if (el) {
      e.preventDefault();
      e.stopPropagation();
      window.location.href = '/download';
    }
  }, true);
  fix();
  new MutationObserver(fix).observe(document.documentElement, {
    childList: true, subtree: true, characterData: true
  });
})();
</script>'''
html = idx.read_text(encoding='utf-8', errors='ignore')
html = re.sub(r'<section id="study-cracker-download".*?</section>', '', html, flags=re.I | re.S)
html = html.replace('View Projects', 'Download App')
if 'mm-home-fixes' not in html:
    html = re.sub(r'</body>', lambda m: home_fix + m.group(0), html, count=1, flags=re.I) if '</body>' in html.lower() else html + home_fix
idx.write_text(html, encoding='utf-8')

if dpage.exists():
    d = dpage.read_text(encoding='utf-8', errors='ignore')
    d = re.sub(r'<div id="sc-topbar".*?</span></div>', '', d, count=1, flags=re.I | re.S)
    home_icon = '''<style id="sc-chrome-style">
body{padding-top:64px !important}
.sc-home{position:fixed;top:max(14px,env(safe-area-inset-top));left:16px;z-index:9999;width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:50%;background:rgba(255,255,255,.85);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(30,58,95,.14);box-shadow:0 6px 20px rgba(30,58,95,.14);color:#1e3a5f;text-decoration:none;transition:transform .2s ease,background .2s ease}
.sc-home:hover{background:#fff;transform:translateY(-1px)}
.sc-home:focus-visible,.sc-back-home:focus-visible{outline:3px solid rgba(37,99,235,.45);outline-offset:3px}
.sc-home svg{width:21px;height:21px}
.sc-back-wrap{display:flex;justify-content:center;padding:10px 20px calc(38px + env(safe-area-inset-bottom))}
.sc-back-home{display:inline-flex;align-items:center;gap:9px;min-height:48px;padding:13px 26px;border-radius:999px;background:#1e3a5f;color:#fff;font:600 15px/1 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;text-decoration:none;box-shadow:0 10px 24px rgba(30,58,95,.22);transition:transform .2s ease,background .2s ease}
.sc-back-home:hover{background:#16304f;transform:translateY(-1px)}
@media (prefers-reduced-motion:reduce){.sc-home,.sc-back-home{transition:none}}
</style>
<a class="sc-home" href="/" aria-label="Back to homepage" title="Home"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg></a>'''
    back_button = ('<div class="sc-back-wrap"><a class="sc-back-home" href="/">'
                   '<span aria-hidden="true">&#8592;</span> Back to Homepage</a></div>')
    if 'sc-home' not in d:
        d = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + home_icon, d, count=1, flags=re.I) if re.search(r'<body[^>]*>', d, flags=re.I) else home_icon + d
        d = re.sub(r'</body>', lambda m: back_button + m.group(0), d, count=1, flags=re.I) if '</body>' in d.lower() else d + back_button
    dpage.write_text(d, encoding='utf-8')
print('Final polish applied')


# WhatsApp Channel link alongside existing social links (blue theme)
wa_channel = '''<script id="mm-whatsapp-channel">
(function () {
var URL = 'https://whatsapp.com/channel/0029Vb9hs0ZAInPjTiDNqH3X';
var ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>';
function socials(scope) { return Array.prototype.slice.call((scope || document).querySelectorAll('a[href*="facebook.com"],a[href*="instagram.com"],a[href*="tiktok.com"],a[href*="github.com"]')); }
function containerFor(ref) { var node = ref, box = ref.parentElement; for (var i = 0; i < 4 && box; i++) { if (socials(box).length >= 2) break; node = box; box = box.parentElement; } return {node: node, box: box}; }
function make(ref, label, iconOnly) {
  var c = containerFor(ref); if (!c.box) return;
  var clone = c.node.cloneNode(true);
  clone.removeAttribute('id');
  Array.prototype.forEach.call(clone.querySelectorAll('[id]'), function (el) { el.removeAttribute('id'); });
  var a = clone.tagName === 'A' ? clone : clone.querySelector('a'); if (!a) return;
  a.href = URL; a.target = '_blank'; a.rel = 'noopener noreferrer';
  a.setAttribute('aria-label', label); a.title = label;
  a.setAttribute('data-mm-whatsapp-channel', '1');
  if (iconOnly) {
    var svg = a.querySelector('svg');
    if (svg) { svg.outerHTML = ICON.replace('<svg', '<svg class="' + (svg.getAttribute('class') || '') + '"'); }
    else { a.innerHTML = ICON; }
    var icon = a.querySelector('svg');
    if (icon && icon.parentElement && icon.parentElement !== a) { icon.parentElement.style.background = '#2563eb'; icon.style.color = '#fff'; }
    else if (icon) { icon.style.color = '#2563eb'; }
  } else { a.textContent = label; }
  c.box.appendChild(clone);
}
function present(ref) { if (!ref) return true; var c = containerFor(ref); return !!(c.box && c.box.querySelector('a[data-mm-whatsapp-channel="1"]')); }
function add() {
  var all = socials(document);
  var card = all.filter(function (a) { return /Visit my/i.test(a.getAttribute('aria-label') || ''); })[0];
  var footer = all.filter(function (a) { return a.textContent.trim() === 'Facebook'; })[0];
  if (card && !present(card)) make(card, 'Join my WhatsApp Channel', true);
  if (footer && !present(footer)) make(footer, 'WhatsApp Channel', false);
}
add();
new MutationObserver(add).observe(document.documentElement, {childList: true, subtree: true});
})();
</script>'''
if idx.exists():
    html = idx.read_text(encoding='utf-8', errors='ignore')
    if 'mm-whatsapp-channel' not in html:
        html = re.sub(r'</body>', lambda m: wa_channel + m.group(0), html, count=1, flags=re.I) if '</body>' in html.lower() else html + wa_channel
        idx.write_text(html, encoding='utf-8')
print('WhatsApp Channel link added')
