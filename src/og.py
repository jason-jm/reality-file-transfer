#!/usr/bin/env python3
"""Share images (1200×630) for both languages, rendered from a small HTML layout with headless Chrome.

    python3 src/og.py .
"""
import os, subprocess, sys, tempfile
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TEXT = {
    "zh": ("<span class=d>PICO Space Pro</span>Mac · Windows<br><span class=s>三端互传，局域网直连。</span>", "文件和整个文件夹，不经过云端，不用账号"),
    "en": ("<span class=d>PICO Space Pro</span>Mac · Windows<br><span class=s>Send files between all three.</span>", "Files and whole folders, no cloud, no account"),
}
for lang, (h, sub) in TEXT.items():
    a = f"file://{ROOT}/assets"
    doc = f"""<!doctype html><html lang="{'zh-CN' if lang == 'zh' else 'en'}"><meta charset="utf-8"><style>
body{{margin:0;width:1200px;height:630px;overflow:hidden;font-family:-apple-system,"SF Pro Display","PingFang SC",sans-serif;color:#0F1320;
 background:url("{a}/icon/material.webp") center/cover #CFDDF0;position:relative}}
body::after{{content:"";position:absolute;inset:0;background:radial-gradient(70% 70% at 0% 0%,rgba(255,255,255,.6),transparent 70%)}}
.t{{position:absolute;left:64px;top:70px;z-index:3;width:500px}}
.brand{{display:flex;align-items:center;gap:14px;font-weight:700;font-size:24px}}
.ic{{position:relative;width:64px;height:64px;border-radius:50%;overflow:hidden;box-shadow:0 14px 26px -12px rgba(20,30,70,.6)}}
.ic img{{position:absolute;inset:0;width:100%;height:100%}}
h1{{margin:44px 0 0;font-size:{54 if lang == 'zh' else 50}px;line-height:1.16;letter-spacing:{'0' if lang == 'zh' else '-.02em'}}}
.s{{display:block;margin-top:14px;font-size:.62em}}
.d{{display:block;letter-spacing:-.01em;background:linear-gradient(135deg,#6A5CFF,#B15CFF);-webkit-background-clip:text;color:transparent}}
p{{margin:22px 0 0;font-size:21px;color:#3A4152;max-width:{400 if lang == 'zh' else 330}px;line-height:1.45}}
.w1{{position:absolute;right:-60px;top:96px;width:640px;z-index:1;filter:drop-shadow(0 24px 30px rgba(28,36,72,.25))}}
.w2{{position:absolute;right:310px;top:356px;width:330px;z-index:2;filter:drop-shadow(0 20px 26px rgba(0,0,0,.35))}}
</style><body><div class="t"><div class="brand"><span class="ic"><img src="{a}/icon/bg.webp"><img src="{a}/icon/fg2.webp"><img src="{a}/icon/fg3.webp"></span>Reality File Transfer</div>
<h1>{h}</h1><p>{sub}</p></div>
<img class="w1" src="{a}/shots/pico-select-{lang}-md.webp"><img class="w2" src="{a}/shots/mac-incoming-{lang}-md.webp"></body></html>"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, dir=ROOT) as f:
        f.write(doc)
    png = os.path.join(ROOT, "assets", f"og-{lang}.png")
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
                    "--allow-file-access-from-files", f"--screenshot={png}", f"file://{f.name}"], check=True, capture_output=True)
    os.remove(f.name)
    subprocess.run(["magick", png, "-strip", "-quality", "88", png[:-4] + ".jpg"], check=True)
    os.remove(png)
    print("og", lang)
