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
          el.setAttribute('href', '#download-apps');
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
      var t = document.getElementById('download-apps');
      if (t) { t.scrollIntoView({behavior: 'smooth'}); }
      else { window.location.href = '/download'; }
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


# ---- Portfolio fixes (2027-01-01): download section, WhatsApp, GitHub,
# ---- honest skills wording, auto year, labels, mobile overlap, 404 contrast
mm_fix = r'''<style id="mm-fixes-style">
#download-apps{padding:64px 20px;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
#download-apps .mm-wrap{max-width:980px;margin:0 auto}
#download-apps .mm-eyebrow{margin:0;text-align:center;color:#2563eb;font-weight:700;letter-spacing:.14em;font-size:12px;text-transform:uppercase}
#download-apps h2{margin:6px 0 8px;text-align:center;font-size:34px;line-height:1.15;color:#0f2138}
#download-apps .mm-sub{margin:0 auto 30px;text-align:center;color:#52657d;font-size:16px;max-width:560px;line-height:1.6}
#download-apps .mm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:18px}
#download-apps .mm-card{background:#fff;border:1px solid #dbe7f5;border-radius:22px;padding:26px 24px;box-shadow:0 14px 36px rgba(37,99,235,.10);display:flex;flex-direction:column;gap:12px}
#download-apps .mm-head{display:flex;align-items:center;gap:15px}
#download-apps .mm-icon{width:60px;height:60px;border-radius:16px;flex:0 0 auto;display:flex;align-items:center;justify-content:center;object-fit:cover}
#download-apps .mm-icon-blockon{background:#171212;color:#ff8a2b}
#download-apps .mm-icon svg{width:32px;height:32px}
#download-apps h3{margin:0;font-size:22px;color:#0f2138;line-height:1.2}
#download-apps .mm-meta{margin:3px 0 0;color:#2563eb;font-size:13px;font-weight:700}
#download-apps .mm-desc{margin:0;color:#52657d;font-size:15px;line-height:1.65;flex:1}
#download-apps .mm-actions{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
#download-apps .mm-install{display:inline-block;background:#2563eb;color:#fff;text-decoration:none;font-weight:800;font-size:15px;padding:12px 24px;border-radius:999px;box-shadow:0 10px 24px rgba(37,99,235,.35)}
#download-apps .mm-install:hover{background:#1d4fd0}
#download-apps .mm-more{color:#2563eb;text-decoration:none;font-weight:700;font-size:14px}
.mm-label{display:block;text-align:center;font-size:12px;font-weight:600;margin-top:6px;color:inherit}
html.dark #download-apps h2,html.dark #download-apps h3{color:#fff}
html.dark #download-apps .mm-sub,html.dark #download-apps .mm-desc{color:#a9bcd4}
html.dark #download-apps .mm-card{background:#0a1628;border-color:#1d3352}
body.mm-404-page{background:#f7faff !important;color:#0f2138 !important}
body.mm-404-page *{color:#0f2138 !important}
@media (max-width:640px){
  #download-apps{padding:48px 16px}
  #download-apps h2{font-size:28px}
  body{padding-bottom:72px}
}
</style>
<script id="mm-fixes">
(function () {
  var WA = 'https://wa.me/8801788576615';
  var GH = 'https://github.com/miskatulmiskat';
  var GH_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>';
  var SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6l7-3Z"/><path d="m9 12 2 2 4-4"/></svg>';
  function sectionHTML() {
    return '<div class="mm-wrap">'
      + '<p class="mm-eyebrow">My Apps</p><h2>Download My Apps</h2>'
      + '<p class="mm-sub">Free Android apps I built and shipped. Tap Install to download the APK directly.</p>'
      + '<div class="mm-grid">'
      + '<article class="mm-card"><div class="mm-head"><span class="mm-icon mm-icon-blockon">' + SHIELD + '</span>'
      + '<div><h3>BlockOn</h3><p class="mm-meta">v4.36.0 &middot; Android &middot; Free</p></div></div>'
      + '<p class="mm-desc">App blocker and study timer for students. Focus sessions, Shield routines, tasks and stats — offline, no ads, no account.</p>'
      + '<div class="mm-actions"><a class="mm-install" href="https://github.com/miskatulmiskat/blockon/releases/latest/download/blockon.apk">Install APK</a>'
      + '<a class="mm-more" href="https://blockon.pages.dev/" target="_blank" rel="noopener noreferrer">Website</a></div></article>'
      + '<article class="mm-card"><div class="mm-head"><img class="mm-icon" src="/download/logo.png" alt="Study Cracker logo">'
      + '<div><h3>Study Cracker</h3><p class="mm-meta">v1.0.0 &middot; 3.0 MB &middot; Android 8.0+</p></div></div>'
      + '<p class="mm-desc">A simple study time tracker. Plan sessions, track your study time and stay consistent every day.</p>'
      + '<div class="mm-actions"><a class="mm-install" href="/download/study-cracker.apk" download>Install APK</a>'
      + '<a class="mm-more" href="/download">Details</a></div></article>'
      + '</div></div>';
  }
  function addDownloadSection() {
    if (document.getElementById('download-apps')) return;
    var sec = document.createElement('section');
    sec.id = 'download-apps';
    sec.innerHTML = sectionHTML();
    var heads = document.querySelectorAll('h2');
    for (var i = 0; i < heads.length; i++) {
      if (/^Projects$/.test((heads[i].textContent || '').trim())) {
        var host = heads[i].closest('section') || heads[i].parentElement;
        if (host && host.parentElement) { host.parentElement.insertBefore(sec, host); return; }
      }
    }
    var main = document.querySelector('main') || document.body;
    main.appendChild(sec);
  }
  function socialName(a) {
    var s = ((a.getAttribute('aria-label') || '') + ' ' + (a.getAttribute('href') || '')).toLowerCase();
    if (s.indexOf('facebook') > -1) return 'Facebook';
    if (s.indexOf('instagram') > -1) return 'Instagram';
    if (s.indexOf('tiktok') > -1) return 'TikTok';
    if (s.indexOf('whatsapp') > -1) return 'WhatsApp';
    if (s.indexOf('github') > -1) return 'GitHub';
    if (s.indexOf('telegram') > -1) return 'Telegram';
    if (s.indexOf('hikmah') > -1) return 'Hikmah';
    return '';
  }
  function addGithub() {
    if (document.querySelector('a[data-mm-github="connect"]')) { addFooterGithub(); return; }
    var cards = Array.prototype.slice.call(document.querySelectorAll('a[href*="facebook.com"],a[href*="instagram.com"],a[href*="tiktok.com"]'));
    var card = cards.filter(function (a) { return /Visit my/i.test(a.getAttribute('aria-label') || ''); })[0] || cards[0];
    if (card) {
      var node = card, box = card.parentElement;
      for (var i = 0; i < 4 && box; i++) {
        if (box.querySelectorAll('a[href*="facebook.com"],a[href*="instagram.com"],a[href*="tiktok.com"]').length >= 2) break;
        node = box; box = box.parentElement;
      }
      if (box) {
        var clone = node.cloneNode(true);
        clone.removeAttribute('id');
        Array.prototype.forEach.call(clone.querySelectorAll('[id]'), function (el) { el.removeAttribute('id'); });
        var a = clone.tagName === 'A' ? clone : clone.querySelector('a');
        if (a) {
          a.href = GH; a.target = '_blank'; a.rel = 'noopener noreferrer';
          a.setAttribute('aria-label', 'Visit my GitHub');
          a.setAttribute('title', 'GitHub');
          a.setAttribute('data-mm-github', 'connect');
          a.querySelectorAll('.mm-label').forEach(function (el) { el.remove(); });
          var svg = a.querySelector('svg');
          if (svg) svg.outerHTML = GH_ICON.replace('<svg', '<svg class="' + (svg.getAttribute('class') || '') + '"');
          box.appendChild(clone);
        }
      }
    }
    addFooterGithub();
  }
  function addFooterGithub() {
    if (document.querySelector('a[data-mm-github="footer"]')) return;
    var heads = document.querySelectorAll('h2');
    for (var i = 0; i < heads.length; i++) {
      if ((heads[i].textContent || '').trim() !== 'Follow Me') continue;
      var box = heads[i].parentElement;
      var row = box ? box.querySelector('div') : null;
      var sample = row ? row.querySelector('a') : null;
      if (!row || !sample) return;
      var link = sample.cloneNode(true);
      link.removeAttribute('id');
      link.href = GH; link.target = '_blank'; link.rel = 'noopener noreferrer';
      link.setAttribute('aria-label', 'GitHub');
      link.setAttribute('title', 'GitHub');
      link.setAttribute('data-mm-github', 'footer');
      link.querySelectorAll('.mm-label').forEach(function (el) { el.remove(); });
      var svg = link.querySelector('svg');
      if (svg) svg.outerHTML = GH_ICON.replace('<svg', '<svg class="' + (svg.getAttribute('class') || '') + '"');
      else link.textContent = 'GitHub';
      row.appendChild(link);
      return;
    }
  }
  function fix() {
    addDownloadSection();
    document.querySelectorAll('a, button').forEach(function (el) {
      var label = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (/^Download App\b/.test(label)) {
        if (el.tagName === 'A') { el.setAttribute('href', '#download-apps'); el.removeAttribute('target'); }
        el.setAttribute('aria-label', 'Download my apps');
        if (!el.dataset.mmDl) {
          el.dataset.mmDl = '1';
          el.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            e.stopImmediatePropagation();
            var t = document.getElementById('download-apps');
            if (t) t.scrollIntoView({behavior: 'smooth'});
          }, true);
        }
      }
      if (el.tagName === 'A') {
        var href = el.getAttribute('href') || '';
        var hint = ((el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '') + ' ' + label).toLowerCase();
        if ((href === '#contact' || href === '/#contact') && hint.indexOf('whatsapp') > -1) {
          el.setAttribute('href', WA);
          el.setAttribute('target', '_blank');
          el.setAttribute('rel', 'noopener noreferrer');
        }
      }
    });
    addGithub();
    document.querySelectorAll('a[href*="facebook.com"],a[href*="instagram.com"],a[href*="tiktok.com"],a[href*="whatsapp.com"],a[data-mm-github="connect"]').forEach(function (a) {
      if (a.dataset.mmLabelled) return;
      var name = socialName(a);
      if (!name || (a.textContent || '').trim()) return;
      a.dataset.mmLabelled = '1';
      var span = document.createElement('span');
      span.className = 'mm-label';
      span.textContent = name;
      a.appendChild(span);
    });
    var year = String(new Date().getFullYear());
    var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    var node;
    while ((node = walker.nextNode())) {
      if (node.nodeValue.indexOf('Student | Web Developer | Designer') > -1) {
        node.nodeValue = node.nodeValue.replace('Student | Web Developer | Designer', 'Student | Android & Web App Developer with AI | Designer');
      }
      if (/^\s*Web Developer\s*$/.test(node.nodeValue) &&
          node.parentElement && /Student\s*\|\s*Web Developer\s*\|\s*Designer/.test(node.parentElement.textContent || '')) {
        node.nodeValue = ' Android & Web App Developer with AI ';
      }
      if (node.nodeValue.indexOf('\u00a9') > -1) {
        node.nodeValue = node.nodeValue.replace(/(\u00a9\s*)\d{4}/, '$1' + year);
      }
    }
    var bodyText = (document.body.textContent || '').trim();
    if (bodyText.length < 600 && /(^|\D)404(\D|$)|page not found/i.test(bodyText)) {
      document.body.classList.add('mm-404-page');
    }
  }
  function heroDownload(e) {
    var el = e.target.closest && e.target.closest('a, button');
    if (!el || el.closest('#download-apps')) return null;
    var label = (el.textContent || '').replace(/\s+/g, ' ').trim();
    if (el.getAttribute('data-mm-download') === '1' || /^Download App\b/.test(label)) return el;
    return null;
  }
  ['pointerdown', 'mousedown'].forEach(function (type) {
    document.addEventListener(type, function (e) {
      if (heroDownload(e)) e.stopPropagation();
    }, true);
  });
  document.addEventListener('click', function (e) {
    if (!heroDownload(e)) return;
    e.preventDefault();
    e.stopPropagation();
    var t = document.getElementById('download-apps');
    if (t) t.scrollIntoView({behavior: 'smooth'});
  }, true);
  fix();
  var timer = null;
  new MutationObserver(function () {
    if (timer) return;
    timer = setTimeout(function () { timer = null; fix(); }, 250);
  }).observe(document.documentElement, {childList: true, subtree: true});
})();
</script>'''
if idx.exists():
    html = idx.read_text(encoding='utf-8', errors='ignore')
    if 'mm-fixes' not in html:
        html = re.sub(r'</body>', lambda m: mm_fix + m.group(0), html, count=1, flags=re.I) if '</body>' in html.lower() else html + mm_fix
        idx.write_text(html, encoding='utf-8')
print('Portfolio fixes injected')


# ---- Design polish (2027-01-01): connect cards, footer icons, BlockOn
# ---- project card, download section placement/style, hero subtitle wrap
mm_design = r'''<style id="mm-design-style">
/* Connect With Me cards */
#social a{flex-direction:column !important;gap:10px;min-height:0 !important;padding:18px 12px !important}
#social a>div:first-child{width:48px !important;height:48px !important;border-radius:14px !important;flex:0 0 auto}
#social a svg{width:24px !important;height:24px !important;overflow:visible}
#social .mm-label{margin:0 !important;font-size:13px;font-weight:600;line-height:1.2}
/* Footer Follow Me: icon circles only */
footer .mm-label{display:none !important}
footer a[aria-label]{overflow:hidden}
/* Hero subtitle: balanced wrap, no awkward break */
.glow-underline{display:block !important;line-height:1.5}
.glow-underline .mm-line{white-space:nowrap}
@media (max-width:640px){
  .glow-underline{font-size:15px !important}
  .glow-underline .mm-line{display:block}
  .glow-underline .mm-sep{display:none}
}
/* Floating buttons: smaller, less overlap */
a[aria-label="Contact Miskatul Miskat on WhatsApp"]{width:52px !important;height:52px !important;right:16px !important;bottom:16px !important}
button[aria-label="Back to top"]{width:40px !important;height:40px !important;right:22px !important;bottom:80px !important}
/* Download My Apps: site design language */
#download-apps{background:#f4f8ff;padding:56px 20px}
#download-apps .mm-eyebrow{color:#1e3a5f}
#download-apps h2{font-weight:800;letter-spacing:-.02em}
#download-apps .mm-card{padding:22px;border-radius:18px;box-shadow:0 8px 24px rgba(30,58,95,.07)}
#download-apps .mm-icon{width:56px;height:56px;border-radius:15px}
#download-apps .mm-install{display:inline-flex;align-items:center;gap:8px;padding:11px 20px}
#download-apps .mm-install svg{width:16px;height:16px}
#download-apps .mm-more{display:inline-flex;align-items:center;padding:10px 18px;border:1.5px solid #c9dcf2;border-radius:999px;color:#1d4fd0;background:#fff}
#download-apps .mm-more:hover{border-color:#2563eb}
html.dark #download-apps{background:rgba(255,255,255,.02)}
html.dark #download-apps .mm-eyebrow{color:#93b8e8}
html.dark #download-apps .mm-more{background:transparent;border-color:#2a4a73;color:#93b8e8}
/* Project card additions */
.mm-proj-btn{display:inline-flex;align-items:center;gap:7px;padding:10px 20px;border-radius:999px;font-size:14px;font-weight:700;text-decoration:none}
.mm-proj-btn svg{width:15px;height:15px}
.mm-proj-primary{background:#2563eb;color:#fff;box-shadow:0 8px 20px rgba(37,99,235,.3)}
.mm-proj-primary:hover{background:#1d4fd0}
.mm-proj-outline{border:1.5px solid #c9dcf2;color:#1d4fd0;background:#fff}
.mm-proj-outline:hover{border-color:#2563eb}
html.dark .mm-proj-outline{background:transparent;border-color:#2a4a73;color:#93b8e8}
.mm-sc-banner{display:flex;align-items:center;gap:16px;background:#eef5ff;border:1px solid #dbe7f5;border-radius:16px;padding:20px 22px;margin-bottom:24px}
.mm-sc-banner img{width:56px;height:56px;border-radius:15px;object-fit:cover;flex:0 0 auto}
.mm-sc-banner strong{display:block;font-size:19px;color:#0f2138;line-height:1.25}
.mm-sc-banner span{font-size:14px;color:#52657d}
html.dark .mm-sc-banner{background:#0a1628;border-color:#1d3352}
html.dark .mm-sc-banner strong{color:#fff}
html.dark .mm-sc-banner span{color:#a9bcd4}
</style>
<script id="mm-design-fixes">
(function () {
  var BLOCKON_ICON = 'https://raw.githubusercontent.com/miskatulmiskat/blockon/main/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png';
  var DL_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m6 11 6 6 6-6"/><path d="M4 21h16"/></svg>';
  var GH_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>';
  var FB_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.09 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.51c-1.49 0-1.95.93-1.95 1.89v2.26h3.32l-.53 3.49h-2.8V24C19.62 23.1 24 18.1 24 12.07Z"/></svg>';
  var WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>';
  function nameOf(a) {
    var s = ((a.getAttribute('aria-label') || '') + ' ' + (a.getAttribute('href') || '')).toLowerCase();
    if (s.indexOf('facebook') > -1) return 'Facebook';
    if (s.indexOf('instagram') > -1) return 'Instagram';
    if (s.indexOf('tiktok') > -1) return 'TikTok';
    if (s.indexOf('whatsapp') > -1) return 'WhatsApp';
    if (s.indexOf('github') > -1) return 'GitHub';
    if (s.indexOf('hikmah') > -1) return 'Hikmah';
    if (s.indexOf('telegram') > -1) return 'Telegram';
    return '';
  }
  function fixConnect() {
    document.querySelectorAll('#social a').forEach(function (a) {
      var name = nameOf(a);
      if (!name) return;
      if (!a.querySelector('.mm-label')) {
        var span = document.createElement('span');
        span.className = 'mm-label';
        span.textContent = name;
        a.appendChild(span);
      }
      var tile = a.querySelector('div');
      if (tile) {
        if (name === 'WhatsApp') tile.style.background = '#25d366';
        if (name === 'GitHub') tile.style.background = '#24292f';
      }
      if (name === 'GitHub') {
        a.setAttribute('aria-label', 'Visit my GitHub');
        a.setAttribute('title', 'GitHub');
        var lbl = a.querySelector('.mm-label');
        if (lbl) lbl.textContent = 'GitHub';
        if (!a.dataset.mmGh) {
          var gsvg = a.querySelector('svg');
          if (gsvg) { a.dataset.mmGh = '1'; gsvg.outerHTML = GH_SVG; }
        }
      }
      if (name === 'Facebook' && !a.dataset.mmFb) {
        var svg = a.querySelector('svg');
        if (svg) { a.dataset.mmFb = '1'; svg.outerHTML = FB_SVG; }
      }
    });
  }
  function fixFooter() {
    document.querySelectorAll('footer a').forEach(function (a) {
      a.querySelectorAll('.mm-label').forEach(function (s) { s.remove(); });
      var name = nameOf(a);
      if (!name) return;
      a.setAttribute('title', name);
      if (name === 'GitHub') {
        a.setAttribute('aria-label', 'GitHub');
        if (!a.dataset.mmGh) {
          var gsvg2 = a.querySelector('svg');
          if (gsvg2) {
            a.dataset.mmGh = '1';
            gsvg2.outerHTML = GH_SVG.replace('<svg', '<svg width="18" height="18" style="display:block"');
          }
        }
      }
      if (!a.querySelector('svg')) {
        a.textContent = '';
        a.innerHTML = name === 'WhatsApp' ? WA_SVG : '';
        var svg = a.querySelector('svg');
        if (svg) { svg.setAttribute('width', '16'); svg.setAttribute('height', '16'); }
      }
    });
    var heads = document.querySelectorAll('footer h2');
    heads.forEach(function (h) {
      if ((h.textContent || '').trim() !== 'Quick Links') return;
      var ul = h.parentElement && h.parentElement.querySelector('ul');
      if (!ul || ul.querySelector('a[href="#download-apps"]')) return;
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#download-apps';
      a.textContent = 'Download';
      var sample = ul.querySelector('a');
      if (sample) a.className = sample.className;
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var t = document.getElementById('download-apps');
        if (t) t.scrollIntoView({behavior: 'smooth'});
      });
      li.appendChild(a);
      ul.appendChild(li);
    });
  }
  function blockonCard() {
    var card = document.createElement('div');
    card.className = 'group block bg-card rounded-2xl p-6 md:p-8 shadow-card';
    card.setAttribute('data-mm-blockon-card', '1');
    card.innerHTML =
      '<div class="flex items-start justify-between mb-6">'
      + '<img src="' + BLOCKON_ICON + '" alt="BlockOn app icon" style="width:48px;height:48px;border-radius:12px;object-fit:cover">'
      + '<span class="text-xs font-medium px-2.5 py-1 rounded-full bg-muted text-muted-foreground">Android App</span></div>'
      + '<div class="flex flex-wrap gap-2 mb-4">'
      + ['App Blocker', 'Study Timer', 'Offline', 'No Ads'].map(function (t) {
          return '<span class="text-xs px-2.5 py-1 rounded-full bg-primary/10 text-primary font-medium">' + t + '</span>';
        }).join('')
      + '</div>'
      + '<h3 class="text-xl font-semibold mb-2">BlockOn — App Blocker &amp; Study Timer</h3>'
      + '<p class="text-muted-foreground leading-relaxed mb-6">Block distracting apps and stay focused with study sessions, Shield routines, tasks and stats. Fully offline — no ads, no account.</p>'
      + '<div style="display:flex;gap:10px;flex-wrap:wrap">'
      + '<a class="mm-proj-btn mm-proj-primary" href="https://github.com/miskatulmiskat/blockon/releases/latest/download/blockon.apk">' + DL_SVG + 'Download APK</a>'
      + '<a class="mm-proj-btn mm-proj-outline" href="https://blockon.pages.dev/" target="_blank" rel="noopener noreferrer">Website</a>'
      + '</div>';
    return card;
  }
  function fixProjects() {
    var grid = document.querySelector('#projects .grid');
    if (!grid) return;
    if (!grid.querySelector('[data-mm-blockon-card]')) {
      grid.insertBefore(blockonCard(), grid.firstChild);
    }
    grid.querySelectorAll('a').forEach(function (card) {
      var h3 = card.querySelector('h3');
      if (!h3 || !/Study Cracker/.test(h3.textContent || '')) return;
      var iconBox = card.querySelector('div div');
      if (iconBox && !iconBox.querySelector('img')) {
        iconBox.innerHTML = '<img src="/download/logo.png" alt="Study Cracker app icon" style="width:48px;height:48px;border-radius:12px;object-fit:cover">';
        iconBox.style.background = 'transparent';
      }
      var pic = card.querySelector('picture');
      if (pic && !card.querySelector('.mm-sc-banner')) {
        var banner = document.createElement('div');
        banner.className = 'mm-sc-banner';
        banner.innerHTML = '<img src="/download/logo.png" alt="Study Cracker logo">'
          + '<div><strong>Study Cracker</strong><span>Track your time — study timer, daily goal &amp; streak</span></div>';
        pic.parentElement.insertBefore(banner, pic);
        pic.style.display = 'none';
      }
    });
  }
  function fixDownload() {
    var sec = document.getElementById('download-apps');
    if (!sec) return;
    var contact = document.getElementById('contact');
    if (contact && contact.parentElement && sec.nextElementSibling !== contact) {
      contact.parentElement.insertBefore(sec, contact);
    }
    sec.querySelectorAll('.mm-card').forEach(function (card) {
      var title = (card.querySelector('h3') || {}).textContent || '';
      var meta = card.querySelector('.mm-meta');
      if (meta) {
        meta.textContent = /BlockOn/.test(title)
          ? 'v4.36.0 \u00b7 16.4 MB \u00b7 Android'
          : 'v1.0.0 \u00b7 3.0 MB \u00b7 Android';
      }
      var install = card.querySelector('.mm-install');
      if (install && !install.querySelector('svg')) {
        install.innerHTML = DL_SVG + '<span>Install APK</span>';
      }
      var more = card.querySelector('.mm-more');
      if (more) more.textContent = 'Website';
      if (/BlockOn/.test(title)) {
        var icon = card.querySelector('.mm-icon');
        if (icon && icon.tagName !== 'IMG') {
          var img = document.createElement('img');
          img.className = 'mm-icon';
          img.src = BLOCKON_ICON;
          img.alt = 'BlockOn app icon';
          icon.parentElement.replaceChild(img, icon);
        }
      }
    });
  }
  function fixHero() {
    var sub = document.querySelector('.glow-underline');
    if (sub && !sub.querySelector('.mm-line') && /Android/.test(sub.textContent || '')) {
      sub.innerHTML = '<span class="mm-line">Student <span class="text-border">|</span> Designer</span>'
        + '<span class="mm-sep text-border"> | </span>'
        + '<span class="mm-line">Android &amp; Web App Developer with AI</span>';
    }
  }
  function fix() { fixConnect(); fixFooter(); fixProjects(); fixDownload(); fixHero(); }
  fix();
  var timer = null;
  new MutationObserver(function () {
    if (timer) return;
    timer = setTimeout(function () { timer = null; fix(); }, 250);
  }).observe(document.documentElement, {childList: true, subtree: true});
})();
</script>'''
if idx.exists():
    html = idx.read_text(encoding='utf-8', errors='ignore')
    if 'mm-design-fixes' not in html:
        html = re.sub(r'</body>', lambda m: mm_design + m.group(0), html, count=1, flags=re.I) if '</body>' in html.lower() else html + mm_design
        idx.write_text(html, encoding='utf-8')
print('Design polish injected')
