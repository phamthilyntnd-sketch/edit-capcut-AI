"""KHO FONT kèm skill (03/12/2026): font gốc OFL + fonts/utm/ (UTM) + fonts/google/<nhóm>/ (Google Fonts OFL có tiếng Việt).

  PY -X utf8 font_kho.py           -> kiểm đủ dấu (bỏ font thiếu sang fonts/_thieu-dau/), viết lại phần font thư mục con trong
                                       fonts.css, bảng mẫu mỗi nhóm fonts/<thư mục>/bang-font*.jpg, danh sách fonts/DANH-SACH-FONT.md
Chọn font khi dựng: "font": "<tên>" trong chữ nhấn, "font_chu": "<tên>" trong cau-hinh.json (kho_text.tim_font).
"""
import re, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

SK = Path(__file__).resolve().parent.parent
F = SK / "fonts"
sys.path.insert(0, str(Path(__file__).parent))
import kho_text as kt

TEST = "ẠẶẬẺỄỜỮỴĐạặậẻễờữỵđƠƯơư"
NHOM = {"utm": "UTM (Việt hoá, KHÔNG phải OFL — không dùng cho bản thương mại)", "google/khong-chan": "Google · không chân",
        "google/co-chan": "Google · có chân", "google/viet-tay": "Google · viết tay / thư pháp", "google/trang-tri": "Google · trang trí / khối",
        "google/go-may": "Google · gõ máy"}
MAU = "Giảm 50% - Đẹp quá!"


def du_dau(p):
    """Đủ dấu tiếng Việt: mọi ký tự thử có hình riêng (không trùng ô thiếu chữ, không trùng chữ gốc không dấu)."""
    try:
        ft = ImageFont.truetype(str(p), 48)
    except Exception:
        return False
    thieu = ft.getmask("\U0010FFFD")
    mk = lambda c: ft.getmask(c)
    for c in TEST:
        m = mk(c)
        if m.size == (0, 0) or (m.size == thieu.size and bytes(m) == bytes(thieu)):
            return False
    for co, khong in (("ạ", "a"), ("ờ", "o"), ("ư", "u"), ("Đ", "D")):
        a, b = mk(co), mk(khong)
        if a.size == b.size and bytes(a) == bytes(b):
            return False
    return True


def bang(nhom, fs):
    C, W, H, PER = 4, 560, 96, 160
    lab = ImageFont.truetype(str(F / "be-vietnam-pro-600.ttf"), 15)
    out = []
    for s in range(0, len(fs), PER):
        part = fs[s:s + PER]; R = -(-len(part) // C)
        im = Image.new("RGB", (C * W, R * H + 40), "white"); d = ImageDraw.Draw(im)
        d.text((8, 8), f"{NHOM.get(nhom, nhom)} — {len(fs)} font (phần {s // PER + 1})", font=lab, fill=(0, 0, 0))
        for i, f in enumerate(part):
            x, y = i % C * W, 40 + i // C * H
            d.rectangle([x, y, x + W - 1, y + H - 1], outline=(225, 225, 225))
            d.text((x + 8, y + 4), kt.ten_goi(f.relative_to(F).as_posix()), font=lab, fill=(150, 40, 40))
            try:
                d.text((x + 8, y + 26), MAU, font=ImageFont.truetype(str(f), 44), fill=(20, 20, 20))
            except Exception:
                pass
        p = F / nhom / (f"bang-font-{s // PER + 1}.jpg" if len(fs) > PER else "bang-font.jpg")
        im.save(p, quality=80); out.append(p)
    return out


def main():
    bo = F / "_thieu-dau"
    for nhom in NHOM:
        for f in sorted((F / nhom).glob("*.[ot]tf")) if (F / nhom).exists() else []:
            if not du_dau(f):
                (bo / nhom).mkdir(parents=True, exist_ok=True); shutil.move(str(f), str(bo / nhom / f.name))
                print("thiếu dấu, bỏ:", f.relative_to(F))
    kt._IDX = None
    css = (F / "fonts.css").read_text(encoding="utf-8")
    css = re.split(r"\n/\* (?:195 font UTM|FONT THƯ MỤC CON)", css)[0].rstrip()
    L, md = ["", "/* FONT THƯ MỤC CON (font_kho.py tự viết lại) */"], ["# Danh sách font kèm skill", "",
                                                                       "Gọi bằng tên trong cột trái: `\"font\": \"<tên>\"` (chữ nhấn) hoặc `\"font_chu\"` (cả video).", ""]
    tong = 0
    for nhom in NHOM:
        fs = sorted((F / nhom).glob("*.[ot]tf")) if (F / nhom).exists() else []
        if not fs:
            continue
        for f in fs:
            rel = f.relative_to(F).as_posix()
            L.append("@font-face{font-family:'%s';src:url(\"%s\") format(\"%s\")}" % (kt.ho_css(rel), rel, "opentype" if rel.endswith(".otf") else "truetype"))
        anh = bang(nhom, fs)
        md += [f"## {NHOM[nhom]} — {len(fs)} font", "", "Bảng mẫu: " + ", ".join(f"`{a.relative_to(F).as_posix()}`" for a in anh), "",
               ", ".join(sorted({kt.ten_goi(f.relative_to(F).as_posix()) for f in fs})), ""]
        tong += len(fs)
    (F / "fonts.css").write_text(css + "\n" + "\n".join(L) + "\n", encoding="utf-8")
    (F / "DANH-SACH-FONT.md").write_text("\n".join(md), encoding="utf-8")
    print("font thư mục con:", tong)


if __name__ == "__main__":
    main()
