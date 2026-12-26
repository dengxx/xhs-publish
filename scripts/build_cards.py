# -*- coding: utf-8 -*-
"""通用小红书 3:4 九卡改排器：spec.json + 贴图目录 -> cardN.png。
用法: python build_cards.py --spec spec.json --img <贴图目录> --out <卡目录> [--width 1080]
spec: {title, sub, footer, cards:[{kind:cover|img|text|end, img?, title?, lines?, caption?, sub?}]}
"""
import argparse, json, pathlib, subprocess, time
from PIL import Image

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1080, 1440
PAPER, INK, RED, MUT = "#f6f1e7", "#2b2b2b", "#c0392b", "#8a8578"

CSS = """
html,body{margin:0;padding:0;background:%s;}
.wrap{width:%dpx;height:%dpx;box-sizing:border-box;padding:60px 70px 40px;
 display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
 font-family:'KaiTi','楷体','STKaiti',serif;color:%s;}
.title{font-size:58px;font-weight:700;line-height:1.35;margin:0 0 26px;}
.title.red{color:%s;}
.rule{width:120px;height:6px;background:%s;margin:0 0 30px;}
.lines{font-size:54px;line-height:1.6;margin:0 0 26px;}
.lines.red{color:%s;font-size:76px;font-weight:700;}
img{width:940px;display:block;margin:0 0 26px;}
.caption{font-size:42px;line-height:1.5;margin:0 0 14px;}
.sub{font-size:32px;color:%s;line-height:1.5;margin:0;}
.foot{position:absolute;bottom:34px;left:0;right:0;font-size:30px;color:%s;
 display:flex;justify-content:space-between;padding:0 70px;box-sizing:border-box;}
""" % (PAPER, W, H, INK, RED, RED, RED, MUT, MUT)


def card_html(c, idx, total, footer, img_dir):
    body = []
    kind = c.get("kind", "img")
    img_w = fit_img_width(c, kind, img_dir)
    if kind == "cover":
        body.append('<div class="lines red">%s</div>' % "<br>".join(c.get("lines", [])))
        body.append('<div class="rule"></div>')
        if c.get("img"):
            body.append('<img src="%s" style="width:%dpx">' % ((pathlib.Path(img_dir) / c["img"]).as_uri(), img_w))
        if c.get("sub"):
            body.append('<div class="sub">%s</div>' % c["sub"])
    elif kind == "text":
        body.append('<div class="title">%s</div>' % c.get("title", ""))
        body.append('<div class="lines">%s</div>' % "<br>".join(c.get("lines", [])))
    elif kind == "end":
        body.append('<div class="title red">%s</div>' % c.get("title", ""))
        body.append('<div class="lines">%s</div>' % "<br>".join(c.get("lines", [])))
        if c.get("sub"):
            body.append('<div class="sub">%s</div>' % c["sub"])
    else:
        body.append('<div class="title">%s</div>' % c.get("title", ""))
        if c.get("img"):
            body.append('<img src="%s" style="width:%dpx">' % ((pathlib.Path(img_dir) / c["img"]).as_uri(), img_w))
        if c.get("caption"):
            body.append('<div class="caption">%s</div>' % c["caption"])
        if c.get("sub"):
            body.append('<div class="sub">%s</div>' % c["sub"])
    foot = '<div class="foot"><span>%s</span><span>%d/%d</span></div>' % (footer, idx, total - 1)
    return ("<!doctype html><html><head><meta charset='utf-8'><style>%s</style></head>"
            "<body><div class='wrap'>%s%s</div></body></html>") % (CSS, "".join(body), foot)


def _wrap_lines(text, px):
    import math
    per = max(1, int(940 / px))
    return max(1, math.ceil(len(text) / per))


def fit_img_width(c, kind, img_dir):
    """防裁切 auto-fit：内容总高(含 margin) ≤ H-100；超出等比缩图宽(下限 500)。
    flex center 溢出会同时裁顶裁底（2026-12-25 封面事故根因）。"""
    if not c.get("img"):
        return 940
    iw, ih = Image.open(pathlib.Path(img_dir) / c["img"]).size
    h = 0.0
    if kind == "cover":
        h += sum(76 * 1.6 * _wrap_lines(t, 76) for t in c.get("lines", [])) + 26 + 36
        if c.get("sub"):
            h += 32 * 1.5 * _wrap_lines(c["sub"], 32)
    elif kind in ("text", "end"):
        h += 58 * 1.35 + 26
        h += sum(54 * 1.6 * _wrap_lines(t, 54) for t in c.get("lines", [])) + 26
        if c.get("sub"):
            h += 32 * 1.5 * _wrap_lines(c["sub"], 32)
    else:
        if c.get("title"):
            h += 58 * 1.35 * _wrap_lines(c["title"], 58) + 26
        if c.get("caption"):
            h += 42 * 1.5 * _wrap_lines(c["caption"], 42) + 14
        if c.get("sub"):
            h += 32 * 1.5 * _wrap_lines(c["sub"], 32)
    img_h = 940.0 * ih / iw
    avail = H - 100
    if h + img_h + 26 > avail:
        f = max(500.0 / 940.0, (avail - h - 26) / img_h)
        return int(940 * f)
    return 940


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--img", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    cards = spec["cards"]; total = len(cards)
    img_dir = str(pathlib.Path(a.img).resolve())
    for i, c in enumerate(cards):
        hp = out / ("card%d.html" % i)
        hp.write_text(card_html(c, i, total, spec.get("footer", ""), img_dir), encoding="utf-8")
        png = out / ("card%d.png" % i)
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
                        "--screenshot=%s" % png, "--window-size=%d,%d" % (W, H),
                        "--virtual-time-budget=7000", "--default-background-color=FFFFFF",
                        "--force-device-scale-factor=1", hp.as_uri()], capture_output=True, timeout=180)
        for _ in range(60):
            if png.exists() and png.stat().st_size > 20000:
                break
            time.sleep(0.25)
        print("card%d" % i, png.stat().st_size // 1024, "KB")
    print("done", total, "cards ->", out)


if __name__ == "__main__":
    main()
