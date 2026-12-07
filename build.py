import hashlib, html, os, re, shutil, sys, unicodedata
from pathlib import Path

SRC, OUT = Path("pages"), Path("_site")
SECRET = os.environ.get("ADMIN_PATH", "").strip().strip("/")

def slugify(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "trang"

if not re.fullmatch(r"[A-Za-z0-9_-]{8,}", SECRET):
    sys.exit("Thiếu secret ADMIN_PATH (ít nhất 8 ký tự: chữ không dấu, số, - hoặc _)")

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
items = []

for src in sorted(SRC.iterdir()):
    if src.name.startswith("."):
        continue
    if src.is_file() and src.suffix.lower() in (".html", ".htm"):
        name, main = src.stem, src
    elif src.is_dir() and (src / "index.html").exists():
        name, main = src.name, src / "index.html"
    else:
        print("Bỏ qua:", src)
        continue
    code = hashlib.sha256(f"{SECRET}/{src.name}".encode()).hexdigest()[:8]
    slug = f"{slugify(name)}-{code}"
    if src.is_dir():
        shutil.copytree(src, OUT / slug)
    else:
        (OUT / slug).mkdir()
        shutil.copyfile(src, OUT / slug / "index.html")
    m = re.search(r"<title[^>]*>(.*?)</title>", main.read_text("utf-8", "ignore"), re.I | re.S)
    title = html.unescape(m.group(1)).strip() if m else ""
    items.append((title or name, src.name, slug))

HEAD = ('<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow">')

rows = "".join(
    f'<li><div><a href="../{s}/" target="_blank">{html.escape(t)}</a>'
    f'<small>{html.escape(f)}</small></div>'
    f'<button data-u="../{s}/">Copy link</button></li>'
    for t, f, s in items)

admin = HEAD + """<title>Danh sách trang</title>
<style>
body{font:16px system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px}
input{width:100%;box-sizing:border-box;padding:10px;font:inherit}
ul{list-style:none;padding:0}
li{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid #ddd}
small{display:block;color:#777}
button{padding:6px 12px;white-space:nowrap}
</style>
<h1>Danh sách trang (""" + str(len(items)) + """)</h1>
<input id="q" placeholder="Tìm...">
<ul>""" + rows + """</ul>
<script>
q.oninput=()=>document.querySelectorAll("li").forEach(li=>
  li.style.display=li.textContent.toLowerCase().includes(q.value.toLowerCase())?"":"none");
document.querySelectorAll("button").forEach(b=>b.onclick=async()=>{
  await navigator.clipboard.writeText(new URL(b.dataset.u,location.href).href);
  b.textContent="Đã copy";setTimeout(()=>b.textContent="Copy link",1500);
});
</script>"""

(OUT / SECRET).mkdir()
(OUT / SECRET / "index.html").write_text(admin, "utf-8")
blank = HEAD + "<title>404</title><p>Không có nội dung.</p>"
(OUT / "index.html").write_text(blank, "utf-8")
(OUT / "404.html").write_text(blank, "utf-8")
print("Đã tạo", len(items), "trang")
