# Ảnh minh hoạ cắt ghép + chuyển cảnh 1 video từ spec.json (chạy sau dung.py --capcut --chi-spec): PY -I -X utf8 minh_hoa_cat.py <dự án> <ra.jpg> "<tên>" '{"b0/vao":"mix"}' '{"b2":"bo_goc"}'
"""Ảnh minh hoạ CẮT GHÉP + CHUYỂN CẢNH của 1 video (từ spec.json) khi không mở được CapCut."""
import json, subprocess, sys, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SK = Path(__file__).resolve().parents[2]   # thư mục skill edit-capcut-ai
F = SK / "fonts"
fb = lambda n: ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), n)
fs = lambda n: ImageFont.truetype(str(F / "be-vietnam-pro-600.ttf"), n)

P = Path(sys.argv[1]); OUT = Path(sys.argv[2]); TEN = sys.argv[3]
CHUYEN = json.loads(sys.argv[4])      # {"b0/vao": "wipe-left", "a10": "light-beam", ...}
MATNA = json.loads(sys.argv[5])       # {"b3": "chia_doi"}
spec = json.loads((P / "spec.json").read_text(encoding="utf-8"))
nd = json.loads((P / "noi-dung.json").read_text(encoding="utf-8")) if (P / "noi-dung.json").exists() else []
TR = {t["name"]: t["items"] for t in spec["tracks"]}
main, phu = TR["Hinh chinh"], TR.get("Canh tram", [])
LOAI_VN = {"mo_dau": "mở đầu", "cau_hoi": "câu hỏi", "van_de": "vấn đề", "so_sanh": "so sánh", "chi_tiet": "chi tiết SP",
           "thong_so": "thông số", "loi_ich": "lợi ích", "danh_sach": "danh sách", "huong_dan": "hướng dẫn", "gia": "giá",
           "uu_dai": "ưu đãi", "dich_vu": "dịch vụ", "cam_nhan": "cảm nhận", "thuong_hieu": "thương hiệu", "cta": "kêu gọi",
           "ke": "câu nối"}
MOTA = {"wipe-left": "quét ngang sang trái", "slide": "trượt", "mix": "hoà trộn 2 cảnh", "dissolve-ii": "tan dần",
        "light-sweep-ii": "vệt sáng quét qua", "light-beam": "chùm sáng", "blur": "mờ chuyển", "pull-in": "kéo vào",
        "white-flash": "chớp trắng", "then-and-now": "trước / sau", "split": "chia đôi", "page-turning": "lật trang",
        "inhale": "hút vào", "dissolve": "tan dần", "twinkle-zoom": "lấp lánh + phóng", "blurred-highlight": "sáng mờ"}


def khung(path, t, scale=1.0, w=270):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.2f}", "-i", path, "-frames:v", "1", "-vf",
                        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "image2pipe",
                        "-vcodec", "png", "-"], capture_output=True)
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    if scale > 1.001:
        cw, ch = int(1080 / scale), int(1920 / scale)
        im = im.crop(((1080 - cw) // 2, (1920 - ch) // 2, (1080 - cw) // 2 + cw, (1920 - ch) // 2 + ch)).resize((1080, 1920))
    return im.resize((w, int(w * 16 / 9)))


def loai(ts):
    x = next((c for c in nd if c["a"] <= ts <= c["b"]), None) or next((c for c in nd if c["a"] - 0.4 <= ts <= c["b"] + 0.4), None)
    return LOAI_VN.get(x["loai"], "") if x else ""


# các đoạn nhìn thấy theo thứ tự thời gian: phần A-roll không bị cảnh trám che + từng cảnh trám
seg = []
for i, a in enumerate(main):
    a0, a1 = a["start"], a["start"] + a["duration"]
    cut = sorted([(b["start"], b["start"] + b["duration"]) for b in phu if b["start"] < a1 and b["start"] + b["duration"] > a0])
    cur = a0
    vis = []
    for s, e in cut:
        if s > cur + 0.3:
            vis.append((cur, s))
        cur = max(cur, e)
    if a1 > cur + 0.3:
        vis.append((cur, a1))
    for s, e in vis:
        seg.append(dict(k="a", ref=a["ref"], t0=s, t1=e, path=a["path"], src=a["sourceStart"] + ((s + e) / 2 - a0),
                        scale=a.get("scale") or 1.0))
for b in phu:
    seg.append(dict(k="b", ref=b["ref"], t0=b["start"], t1=b["start"] + b["duration"], path=b["path"],
                    src=b["sourceStart"] + b["duration"] / 2, scale=1.0))
seg.sort(key=lambda x: x["t0"])

W, H_ = 230, int(230 * 16 / 9)
cols = 7
rows = (len(seg) + cols - 1) // cols
GAP = 46
sheet = Image.new("RGB", (cols * (W + GAP) + 30, rows * (H_ + 120) + 150), (13, 13, 16))
d = ImageDraw.Draw(sheet)
d.text((20, 16), f"Minh hoạ cắt ghép + chuyển cảnh — {TEN}", font=fb(34), fill=(255, 255, 255))
d.text((20, 62), "Mỗi ô = 1 đoạn nhìn thấy trên video theo thứ tự. Viền xanh = người nói (số = độ phóng khung), viền cam = cảnh trám. "
       "Nhãn vàng giữa 2 ô = chuyển cảnh.", font=fs(19), fill=(190, 190, 190))
d.text((20, 90), "Khung 1.0 = rộng (thấy sản phẩm) · 1.06–1.12 = phóng gần (câu mở đầu / hỏi / giá / ưu đãi) — 2 đoạn liền nhau không cùng khung.",
       font=fs(19), fill=(190, 190, 190))
pos = {}
for i, x in enumerate(seg):
    r, c = divmod(i, cols)
    X, Y = 20 + c * (W + GAP), 130 + r * (H_ + 120)
    im = khung(x["path"], x["src"], x["scale"], W)
    if x["k"] == "b" and x["ref"] in MATNA:          # mặt nạ cảnh trám: vẽ gần đúng
        m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
        if MATNA[x["ref"]] == "tron":
            dm.ellipse([15, H_ // 2 - W // 2 + 15, W - 15, H_ // 2 + W // 2 - 15], fill=255)
        elif MATNA[x["ref"]] == "chia_doi":
            dm.rectangle([0, H_ // 2, W, H_], fill=255)
        else:
            dm.rounded_rectangle([14, 30, W - 14, H_ - 30], 26, fill=255)
        nen = khung(main[0]["path"], main[0]["sourceStart"] + 1, 1.0, W)
        nen.paste(im, (0, 0), m); im = nen
    sheet.paste(im, (X, Y))
    col = (80, 200, 120) if x["k"] == "a" else (255, 150, 60)
    d.rectangle([X - 3, Y - 3, X + W + 2, Y + H_ + 2], outline=col, width=4)
    lab = f"{x['t0']:.1f}–{x['t1']:.1f}s"
    d.text((X, Y + H_ + 8), lab, font=fb(18), fill=(255, 255, 255))
    if x["k"] == "a":
        d.text((X, Y + H_ + 32), f"người nói · khung {x['scale']:g}", font=fs(16), fill=col)
        lo = loai(main[int(x["ref"][1:])]["sourceStart"] + (x["t0"] - main[int(x["ref"][1:])]["start"]) + 0.3)
        if lo:
            d.text((X, Y + H_ + 54), f"câu: {lo}", font=fs(16), fill=(170, 170, 170))
    else:
        d.text((X, Y + H_ + 32), "cảnh trám" + (f" · mặt nạ {MATNA[x['ref']]}" if x["ref"] in MATNA else ""),
               font=fs(16), fill=col)
    pos[i] = (X, Y)
# nhãn chuyển cảnh giữa các ô
for i, x in enumerate(seg):
    key = None
    if x["k"] == "b" and f"{x['ref']}/vao" in CHUYEN:
        key = CHUYEN[f"{x['ref']}/vao"]; j = i
    elif i + 1 < len(seg) and x["k"] == "b" and f"{x['ref']}/ra" in CHUYEN:
        key = CHUYEN[f"{x['ref']}/ra"]; j = i + 1
    elif x["k"] == "a" and i + 1 < len(seg) and seg[i + 1]["k"] == "a" and x["ref"] in CHUYEN and seg[i + 1]["ref"] != x["ref"]:
        key = CHUYEN[x["ref"]]; j = i + 1
    if key and j in pos:
        X, Y = pos[j]
        bx, by = X - GAP + 2, Y + H_ // 2 - 40
        d.rounded_rectangle([bx - 6, by, bx + GAP + 30, by + 80], 10, fill=(255, 214, 0))
        d.text((bx, by + 6), "CHUYỂN", font=fb(11), fill=(0, 0, 0))
        d.text((bx, by + 40), key[:12], font=fb(13), fill=(0, 0, 0))
sheet.save(OUT, quality=88)
print("ok", len(seg), OUT)
