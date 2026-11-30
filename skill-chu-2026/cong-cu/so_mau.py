# Ảnh so sánh màu chữ trước / sau chỉnh cho nổi. Chạy: PY -X utf8 so_mau.py <ra.jpg> <dự án> [dự án…]
"""Ảnh so sánh màu chữ TRƯỚC / SAU khi chỉnh cho nổi trên nền (đúng luật của dung.py)."""
import sys, json, subprocess, io
from pathlib import Path
SK = Path(__file__).resolve().parents[2]   # thư mục skill edit-capcut-ai
sys.path.insert(0, str(SK / "scripts"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import thuong_hieu as th, cong_thuc as ct, mau_tu_dong as mtd, dung, chu

OUT = Path(sys.argv[1]); tmp = OUT.parent / "_so_mau"; tmp.mkdir(exist_ok=True)
TT = json.loads((SK / "kho" / "kieu-tiktok.json").read_text(encoding="utf-8"))["kieu"]
F = SK / "fonts"
fb = ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), 22); fs = ImageFont.truetype(str(F / "be-vietnam-pro-600.ttf"), 17)
cards = []
for Pp in sys.argv[2:]:
    P = Path(Pp)
    cfg = json.loads((P / "cau-hinh.json").read_text(encoding="utf-8")); TH = th.tai_thuong_hieu(P)
    for n in cfg.get("nhan", []):
        n.pop("kho", None)
    cfg.pop("phong_cach_chu", None)
    cfg, _ = ct.ap(cfg, TH, P, in_ra=False, ghi=False)
    G = TH["mau_chinh"]
    for j, n in enumerate([n for n in cfg["nhan"] if n.get("kho") and n.get("chu")]):
        k = TT.get(n["kho"], {})
        if k.get("giu_mau") or "BRAND" not in json.dumps({x: k.get(x) for x in ("fill", "dong1", "bg", "stroke")}):
            continue
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{float(n['sau']) + 0.5:.2f}", "-i", str(P / "raw" / cfg["aroll"]),
                            "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        fr = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        y0, y1, top = (200, 540, 300) if n.get("vi_tri") == "tren" else (1060, 1500, 1180)
        a = np.asarray(fr)[y0:y1, 160:920]
        nen = tuple(float(x) / 255 for x in np.median(a.reshape(-1, 3), axis=0))
        bg = k.get("bg") or [None]; st = k.get("stroke") or [None, 0]
        sat = (1, 1, 1) if bg[0] == "BRAND" else mtd._rgb(st[0]) if (st[0] and st[0] != "BRAND" and st[1] >= 0.03 and k.get("fill") == "BRAND") else nen
        moi, t0, t1 = mtd.noi_bat(G, sat)
        if moi == G:
            continue
        name = f"{P.name}-{j}"
        dung.render_pngs([(name + "-a", chu.html_kho(n, G).replace("top:40px", f"top:{top}px")),
                          (name + "-b", chu.html_kho(n, moi).replace("top:40px", f"top:{top}px"))], tmp)
        pair = []
        for suf in ("-a", "-b"):
            im = fr.copy(); t = Image.open(tmp / f"{name}{suf}.png").convert("RGBA"); im.paste(t, (0, 0), t)
            cy = top + 120 if top < 1000 else top + 100
            pair.append(im.crop((0, max(0, cy - 420), 1080, max(0, cy - 420) + 840)).resize((400, 311)))
        c = Image.new("RGB", (830, 400), (22, 22, 26)); d = ImageDraw.Draw(c)
        c.paste(pair[0], (10, 10)); c.paste(pair[1], (420, 10))
        d.text((12, 328), f"TRƯỚC {G}  ·  tương phản {t0:.1f}", font=fb, fill=(255, 140, 140))
        d.text((422, 328), f"SAU {moi}  ·  tương phản {t1:.1f}", font=fb, fill=(140, 230, 140))
        d.text((12, 362), f"{P.name} · {n['kho']} · {' / '.join(n['chu'])[:50]}", font=fs, fill=(200, 200, 200))
        cards.append(c)
cols = 2
rows = (len(cards) + 1) // 2
sh = Image.new("RGB", (cols * 840 + 10, rows * 410 + 110), (12, 12, 14)); d = ImageDraw.Draw(sh)
d.text((14, 14), "Màu chữ tự chỉnh cho NỔI trên video — giữ tông màu thương hiệu / sản phẩm", font=ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), 30), fill=(255, 255, 255))
d.text((14, 58), "Đo nền ngay dải chữ nằm lúc chữ hiện; tương phản < 3 thì làm đậm (nền sáng) hoặc sáng hơn (nền tối). Kiểu có hộp / viền thì so với hộp / viền.",
       font=fs, fill=(190, 190, 190))
for i, c in enumerate(cards):
    sh.paste(c, (10 + (i % 2) * 840, 100 + (i // 2) * 410))
sh.save(OUT, quality=88)
print("ok", len(cards))
