"""Chữ của video: CHỮ THẬT trong CapCut (sửa được), ảnh PNG chỉ để đo / xuất MP4 / dự phòng máy lỗi.

Chỉ 2 kiểu chữ nhấn trong 1 video (người dùng: nhiều kiểu quá thì rối):
  chinh : chữ MÀU CHÍNH thương hiệu, Be Vietnam Pro ExtraBold, IN HOA, viền trắng + bóng (đúng brief)  -> câu nhấn, câu chốt
  nen   : chữ trắng trên nền xanh bo góc                                                  -> tên sản phẩm, lợi ích, liệt kê
Luôn CĂN GIỮA ngang; dọc chỉ ở 2 dải cố định (trên đầu người / dưới ngực), bố cục tự chọn dải để né mặt và sản phẩm.

Chữ cố định khác (thumbnail, GIỎ HÀNG, nhãn QC, dòng pháp lý) cũng là chữ CapCut thật.
Máy CapCut vẽ chữ lỗi ("Input text"): đặt "chu_capcut": false trong may.json (máy đó) hoặc cau-hinh.json
-> dùng lại ảnh PNG như cũ.
"""
import os as _os
import json, os, shutil
from pathlib import Path

import thuong_hieu as th
GREEN, DARK = th.TH["mau_chinh"], th.TH["mau_dam"]
W, H = 1080, 1920
PX_PER_SIZE = 5.2          # px trên khung 1080x1920 / cỡ chữ CapCut. 4.0 cũ làm chữ CapCut TO hơn bản thiết kế -> tràn khung
                           # an toàn (góp ý 17/11). 5.2 = nhỏ hơn ~23%, kèm xuống dòng trong 78% chiều ngang (LINE_MAX)
LINE_MAX = 0.78            # CapCut tự xuống dòng khi chữ rộng quá 78% khung -> mép phải <= ~960px (né cột nút TikTok)
FONT_DIR = th.FONTS
FONT_SRC = FONT_DIR / "be-vietnam-pro-600.ttf"
FONT_NAME = "BeVietnamPro-SemiBold.ttf"
# độ đậm theo kiểu: chữ nhấn chính đậm hơn cho dễ đọc trên điện thoại
FONT_W = {"chinh": 800, "nen": 700, "co_dinh": 600}
FONT_TEN = {600: "Be Vietnam Pro SemiBold", 700: "Be Vietnam Pro Bold", 800: "Be Vietnam Pro ExtraBold"}
# hiệu ứng chữ CÓ SẴN của CapCut (capcut enums --text-intros / --text-outros): (vào, giây, ra, giây)
# vào nhanh 0,25s để chữ "chạm" đúng lúc nói (0,35s trông như chữ đến trễ — góp ý 16/11)
ANIM_CAPCUT = {"chinh": ("pop-up", 0.25, "fade-out", 0.2), "nen": ("slide-up", 0.25, "fade-out", 0.2)}
# tiếng đi kèm hiệu ứng chữ: (tên tiếng, lệch so với lúc chữ bắt đầu hiện). pop/bubble nổ ngay, whip vút theo chữ trượt lên
SFX_CHU = {"chinh": (("pop", "bubble"), 0.02), "nen": (("whip",), 0.0)}
# V3 (góp ý 18/11 "đa dạng sound effect và phù hợp với hoạt ảnh của text"): mỗi chữ 1 kiểu hiện khác nhau (xoay vòng),
# tiếng đi theo đúng kiểu hiện: (hiệu ứng vào CapCut, tiếng, lệch giây so với lúc chữ bắt đầu hiện)
ANIM_POOL = {
    "chinh": [("pop-up", "pop", 0.02), ("bounce-in", "bubble", 0.03), ("zoom-in", "whoosh", -0.06),
              ("spring", "bubble", 0.03), ("flip-up", "whip", 0.0), ("mini-zoom", "sparkle", -0.04)],
    "nen": [("slide-up", "whip", 0.0), ("wipe-right", "swipe", -0.02), ("grow", "pop", 0.02),
            ("slide-left", "swipe", -0.02), ("showing-up", "click", 0.05)],
}


def anim(n):
    """(hiệu ứng vào, tiếng, lệch) của chữ n: kiểu đã chọn từ kho CapCut (n["vao"]) hoặc xoay vòng ANIM_POOL."""
    if n.get("vao"):
        return n["vao"], n.get("sfx_vao", "pop"), n.get("lech", 0.02)
    pool = ANIM_POOL[kieu(n)]
    return pool[int(n.get("anim_idx", 0)) % len(pool)]

# kiểu cũ -> 2 kiểu mới
KIEU_MAP = {"chinh": "chinh", "nen": "nen",
            "hook": "chinh", "punch": "chinh", "quote": "chinh", "note": "chinh", "xanh": "chinh", "trang": "chinh",
            "lock": "chinh", "benefit": "nen", "list": "nen", "product": "nen", "pill": "nen", "the": "nen"}
STYLE = {
    "chinh": {"px": 86, "color": GREEN, "upper": True},
    "nen": {"px": 58, "color": "#FFFFFF", "upper": False},
}
# dải dọc (tâm chữ, px): trên = vùng trên đầu, dưới = vùng ngực/bụng (trên nút giỏ hàng)
# vùng an toàn TikTok: không lên trên 220px (thanh trạng thái), không xuống dưới ~1500px (chữ mô tả + nút của TikTok)
ROWS = {"tren": [260, 340, 430], "duoi": [1120, 1240]}


def _vien(mau, r):
    """Viền chữ đều bằng vòng text-shadow (thay -webkit-text-stroke: nét lớn vỡ thành mảng vuông ở chữ có dấu)."""
    import math
    r = max(1, int(r))
    pts = []
    for rr in sorted({r, max(1, round(r * 0.66)), max(1, round(r * 0.33))}):
        n = max(12, int(2 * math.pi * rr / 2))
        pts += [f"{rr * math.cos(2 * math.pi * k / n):.1f}px {rr * math.sin(2 * math.pi * k / n):.1f}px 0 {mau}" for k in range(n)]
    return "text-shadow:" + ",".join(pts) + ";"


def sang_vien(css):
    """Đổi mọi -webkit-text-stroke trong CSS sang viền vòng text-shadow (_vien)."""
    import re
    css = re.sub(r"-webkit-text-stroke:\s*(\d+)px\s+([^;}]+);?", lambda m: _vien(m.group(2).strip(), int(m.group(1)) // 2), css)
    return re.sub(r"-webkit-text-stroke-color:\s*([^;}]+);?", lambda m: _vien(m.group(1).strip(), 11), css)



CSS = """
.t{position:absolute;left:40px;right:40px;top:0;text-align:center;white-space:nowrap;font-family:'Be Vietnam Pro';font-weight:600}
.t-chinh{font-size:86px;line-height:1.12;letter-spacing:.5px;font-weight:800}
.t-chinh .l{position:relative;display:block}
.t-chinh .bg{position:absolute;left:0;right:0;top:0;color:#fff;VIEN12
  filter:drop-shadow(4px 6px 6px rgba(0,0,0,.45))}
.t-chinh .fg{position:relative;color:GREEN}
.t-nen{font-size:58px;line-height:1.2;font-weight:700}
.t-nen .l{display:block;margin:0 auto 12px;width:max-content;background:GREEN;color:#fff;border-radius:22px;
  padding:8px 30px 12px;box-shadow:3px 5px 10px rgba(0,0,0,.28)}
.t i{font-style:italic;font-weight:700}
""".replace("GREEN", GREEN).replace("VIEN12", _vien("#fff", 12))


# ---------------------------------------------------------------- BỘ KIỂU CHỮ (19/11/2026)
# Rút từ kho 206 mẫu chữ TikTok thật (kho/mau-chu-tiktok.json, xem scripts/mau_chu.py). Vẫn CHỈ 2 KIỂU / video
# (chinh + nen) — bộ kiểu chỉ đổi DÁNG của 2 kiểu đó. Tất cả dựng bằng chữ CapCut thật + font Be Vietnam Pro kèm skill
# (đủ dấu tiếng Việt, không phụ thuộc font trên máy). Chọn: "bo_chu" trong cau-hinh.json / hồ sơ thương hiệu,
# hoặc "bo_chu": "tu_dong" -> theo ngành (mau_chu.bo_cho_nganh).
#   vien = (màu viền, độ dày CapCut 0–1) · nen = (màu nền chữ, độ đục) · bong = độ đậm bóng (0 = tắt)
BO_CHU = {
    "thuong_hieu": {"ten": "Màu thương hiệu (mặc định)", "nhom": [8, 10],
                    "chinh": dict(px=86, color="BRAND", upper=True, w=800, vien=("#FFFFFF", 0.06), nen=None, bong=0.45),
                    "nen": dict(px=58, color="#FFFFFF", upper=False, w=700, vien=None, nen=("BRAND", 1.0), bong=0.3)},
    "tiktok": {"ten": "Phụ đề trắng kiểu TikTok + hộp trắng", "nhom": [1, 2, 3, 15],
               "chinh": dict(px=76, color="#FFFFFF", upper=False, w=700, vien=None, nen=None, bong=0.65),
               "nen": dict(px=60, color="#111111", upper=False, w=700, vien=None, nen=("#FFFFFF", 1.0), bong=0.2)},
    "hop_trang": {"ten": "Hộp trắng chữ đen + hộp vàng", "nhom": [2, 14, 18],
                  "chinh": dict(px=70, color="#111111", upper=False, w=800, vien=None, nen=("#FFFFFF", 1.0), bong=0.25),
                  "nen": dict(px=60, color="#111111", upper=False, w=700, vien=None, nen=("#FFE14D", 1.0), bong=0.2)},
    "vien_den": {"ten": "In hoa trắng viền đen (kiểu ảnh bìa)", "nhom": [7, 9, 11, 13, 16, 21],
                 "chinh": dict(px=92, color="#FFFFFF", upper=True, w=800, vien=("#111111", 0.08), nen=None, bong=0.4),
                 "nen": dict(px=60, color="#FFFFFF", upper=False, w=700, vien=None, nen=("BRAND", 1.0), bong=0.3)},
    "ban_hang_nong": {"ten": "Vàng viền đen + nhãn đỏ (bán hàng, đồ ăn)", "nhom": [17, 9],
                      "chinh": dict(px=92, color="#FFD60A", upper=True, w=800, vien=("#111111", 0.08), nen=None, bong=0.4),
                      "nen": dict(px=62, color="#FFFFFF", upper=True, w=800, vien=None, nen=("#E53935", 1.0), bong=0.3)},
    "toi_gian": {"ten": "Tối giản sang (trắng, không viền)", "nhom": [12, 4, 5, 6],
                 "chinh": dict(px=72, color="#FFFFFF", upper=True, w=700, vien=None, nen=None, bong=0.55),
                 "nen": dict(px=52, color="#FFFFFF", upper=False, w=600, vien=None, nen=None, bong=0.6)},
}
BO = "thuong_hieu"


def _mau(c):
    return GREEN if c == "BRAND" else c


def _css_bo(b):
    c, e = b["chinh"], b["nen"]
    out = [".t{position:absolute;left:40px;right:40px;top:0;text-align:center;white-space:nowrap;font-family:'Be Vietnam Pro';font-weight:600}",
           f".t-chinh{{font-size:{c['px']}px;line-height:1.14;letter-spacing:.5px;font-weight:{c['w']}}}",
           ".t-chinh .l{position:relative;display:block}",
           f".t-chinh .fg{{position:relative;color:{_mau(c['color'])}}}"]
    if c["vien"]:
        out.append(f".t-chinh .bg{{position:absolute;left:0;right:0;top:0;color:{_mau(c['vien'][0])};"
                   + _vien(_mau(c['vien'][0]), round(c['vien'][1] * 200)) +
                   f"filter:drop-shadow(4px 6px 6px rgba(0,0,0,{c['bong']}))}}")
    else:
        out.append(".t-chinh .bg{display:none}")
        if c["bong"] and not c["nen"]:
            out.append(f".t-chinh .fg{{text-shadow:2px 4px 10px rgba(0,0,0,{c['bong']})}}")
    if c["nen"]:
        out.append(f".t-chinh .l{{width:max-content;margin:0 auto 12px;background:{_mau(c['nen'][0])};border-radius:20px;"
                   f"padding:6px 28px 12px;box-shadow:3px 5px 10px rgba(0,0,0,{c['bong']})}}")
    out.append(f".t-nen{{font-size:{e['px']}px;line-height:1.2;font-weight:{e['w']}}}")
    if e["nen"]:
        out.append(f".t-nen .l{{display:block;margin:0 auto 12px;width:max-content;background:{_mau(e['nen'][0])};"
                   f"color:{_mau(e['color'])};border-radius:22px;padding:8px 30px 12px;box-shadow:3px 5px 10px rgba(0,0,0,{e['bong']})}}")
    else:
        out.append(f".t-nen .l{{display:block;color:{_mau(e['color'])};text-shadow:2px 4px 10px rgba(0,0,0,{e['bong']})}}")
    out.append(".t i{font-style:italic;font-weight:700}")
    return "\n".join(out)


def _capcut_style(s):
    st = {"alignment": 1}
    if s["vien"]:
        st.update(borderColor=_mau(s["vien"][0]), borderWidth=s["vien"][1], borderAlpha=1.0)
    if s["nen"]:
        st.update(bgColor=_mau(s["nen"][0]), bgAlpha=s["nen"][1], bgStyle=1, bgRoundRadius=0.35,
                  bgWidth=0.14, bgHeight=0.14, bgHOffset=0.0, bgVOffset=0.0)
    if s["bong"]:
        st.update(shadow=True, shadowColor="#000000", shadowAlpha=s["bong"], shadowDistance=5 if s["vien"] else 4,
                  shadowAngle=-45, shadowSmoothing=0.45 if s["vien"] else 0.5)
    return st


def dat_bo(ten):
    """Chọn bộ kiểu chữ cho video (đổi STYLE / CSS / độ đậm của 2 kiểu chinh + nen). Trả tên bộ đã dùng."""
    global BO, CSS
    if ten not in BO_CHU:
        print(f"! Không có bộ kiểu chữ '{ten}' -> dùng 'thuong_hieu'. Có: {', '.join(BO_CHU)}")
        ten = "thuong_hieu"
    BO = ten
    b = BO_CHU[ten]
    for k in ("chinh", "nen"):
        STYLE[k] = {"px": b[k]["px"], "color": _mau(b[k]["color"]), "upper": b[k]["upper"]}
        FONT_W[k] = b[k]["w"]
    CSS = _css_bo(b)
    return ten


def kieu(n):
    return KIEU_MAP.get(n.get("kieu", "chinh"), "chinh")


_TT_UPPER = None


def lines(n):
    """Dòng chữ. Kiểu TikTok (kho TTxx) tự quyết in hoa theo kiểu (viết tay / chữ có chân giữ chữ thường)."""
    global _TT_UPPER
    st = STYLE[kieu(n)]
    up = st["upper"]
    if str(n.get("kho", "")).startswith("TT"):
        if _TT_UPPER is None:
            import json as _j
            f = Path(__file__).resolve().parent.parent / "kho" / "kieu-tiktok.json"
            _TT_UPPER = {k: bool(v.get("upper")) for k, v in _j.loads(f.read_text(encoding="utf-8"))["kieu"].items()} if f.exists() else {}
        up = _TT_UPPER.get(n["kho"], up)
    out = []
    for c in n["chu"]:
        c = c.replace("*", "")
        out.append(c.upper() if up else c)
    return out


def html(n):
    """PNG đo + xuất MP4: chữ ở đỉnh khung (top 40), căn giữa; bố cục dời xuống dải đã chọn."""
    k = kieu(n)
    ls = lines(n)
    if k == "chinh":
        body = "".join(f'<span class="l"><span class="bg">{l}</span><span class="fg">{l}</span></span>' for l in ls)
    else:
        body = "".join(f'<span class="l">{l}</span>' for l in ls)
    return f'<div class="t t-{k}" style="top:40px">{body}</div>'


# font kèm skill -> họ font trong fonts.css (bản MP4 xem thử)
FONT_KHO = {"anton.ttf": ("'Anton'", 400), "coiny.ttf": ("'Coiny'", 400), "sigmar-one.ttf": ("'Sigmar One'", 400),
            "amatic-sc-bold.ttf": ("'Amatic SC'", 700), "dancing-script.ttf": ("'Dancing Script'", 400),
            "lobster.ttf": ("'Lobster'", 400), "playfair-display.ttf": ("'Playfair Display'", 400),
            "baloo2-extrabold.ttf": ("'Baloo 2'", 800), "paytone-one.ttf": ("'Paytone One'", 400),
            "chakra-petch.ttf": ("'Chakra Petch'", 400)}

# 16 font OFL thêm 30/11/2026 (đã kiểm đủ dấu tiếng Việt)
FONT_KHO["oswald-bold.ttf"] = ("'Oswald K'", 700)
FONT_KHO["barlow-condensed-extrabold.ttf"] = ("'Barlow Condensed K'", 800)
FONT_KHO["lexend-extrabold.ttf"] = ("'Lexend K'", 800)
FONT_KHO["nunito-black.ttf"] = ("'Nunito K'", 900)
FONT_KHO["quicksand-bold.ttf"] = ("'Quicksand K'", 700)
FONT_KHO["comfortaa-bold.ttf"] = ("'Comfortaa K'", 700)
FONT_KHO["pacifico.ttf"] = ("'Pacifico'", 400)
FONT_KHO["patrick-hand.ttf"] = ("'Patrick Hand'", 400)
FONT_KHO["lora-bold.ttf"] = ("'Lora K'", 700)
FONT_KHO["cormorant-garamond-bold.ttf"] = ("'Cormorant Garamond K'", 700)
FONT_KHO["prata.ttf"] = ("'Prata'", 400)
FONT_KHO["bungee.ttf"] = ("'Bungee'", 400)
FONT_KHO["exo2-extrabold.ttf"] = ("'Exo 2 K'", 800)
FONT_KHO["josefin-sans-bold.ttf"] = ("'Josefin Sans K'", 700)
FONT_KHO["fraunces-extrabold.ttf"] = ("'Fraunces K'", 800)
FONT_KHO["pangolin.ttf"] = ("'Pangolin'", 400)


def html_kho(n, mau=None):
    """Bản MP4 xem thử cho chữ theo KHO CHỮ TEAM (n["kho"] = mã): vẽ lại đúng font / màu / viền / bóng / nền của kiểu kho
    (cùng cách kho_text.ap_kho dựng chữ CapCut: chữ 2 màu, đổi màu nhấn sang màu thương hiệu, thu nhỏ khi dài hơn mẫu)."""
    import json as _j, math as _m
    import kho_text as kt
    row = kt._rows().get(n.get("kho"))
    if not row:
        return html(n)
    mat = row["mat"]
    c = _j.loads(mat["content"])
    old = sorted(c["styles"], key=lambda s: s["range"][0])
    ls = lines(n)
    if kt.la_utm(kt.tim_font(n.get("font"))) or kt.la_utm(kt.font_thay(_os.path.basename(old[0].get("font", {}).get("path", "") or "x"))):
        ls = [x.translate(kt.UTM_DAU) for x in ls]
    if row.get("upper"):
        ls = [x.upper() for x in ls]
    if row.get("giu_mau"):
        mau = None
    text = chr(10).join(ls)
    mau_goc = c.get("text", "") or text
    sc = row["seg"]["clip"]["scale"]["x"] * min(1.0, max(0.72, kt._rong(mau_goc) / max(kt._rong(text), 1)))

    def rgba(col, a=1.0, doi=True):
        if doi and mau and kt._nhan(col):
            col = kt._rgb(mau)
        r, g, b = [round(x * 255) for x in col[:3]]
        return f"rgba({r},{g},{b},{a})"

    def css(s, doi=True):
        rgba_ = lambda col, a=1.0: rgba(col, a, doi)
        f = kt.tim_font(n.get("font")) or kt.font_thay(_os.path.basename(s.get("font", {}).get("path", "") or "x-Bold"))
        fam, w = (("'U " + f[4:].rsplit(".", 1)[0].replace("'", "") + "'", 400) if f.startswith("utm/") else FONT_KHO[f] if f in FONT_KHO else ("'Montserrat K'", 700) if f.startswith("montserrat") else
                  ("'Be Vietnam Pro K'", 900) if "900" in f else ("'Be Vietnam Pro'", int(f.split("-")[-1][:3])))
        px = s.get("size", 15) * sc * PX_PER_SIZE
        sol = s.get("fill", {}).get("content", {}).get("solid")
        out = f"font-family:{fam};font-weight:{w};font-size:{px:.0f}px;color:{rgba_(sol['color'], s['fill'].get('alpha', 1)) if sol else '#fff'};"
        if s.get("italic") or "italic" in (s.get("font", {}).get("path", "").lower()):
            out += "font-style:italic;"
        sh = []
        for st in s.get("strokes", []):
            so = st.get("content", {}).get("solid")
            if so and st.get("width", 0) > 0:
                r = max(1, round(st["width"] * px * 1.1))
                for rr in sorted({r, max(1, round(r * .6))}):
                    k_ = max(12, int(2 * _m.pi * rr / 2))
                    sh += [f"{rr*_m.cos(2*_m.pi*i/k_):.1f}px {rr*_m.sin(2*_m.pi*i/k_):.1f}px 0 {rgba_(so['color'])}" for i in range(k_)]
        for sd in s.get("shadows", []):
            so = sd.get("content", {}).get("solid")
            if so:
                d, a = sd.get("distance", 5) * .8, _m.radians(sd.get("angle", -45))
                sh.append(f"{d*_m.cos(a):.1f}px {-d*_m.sin(a):.1f}px {sd.get('feather', sd.get('diffuse', .3))*14:.0f}px {rgba_(so['color'], sd.get('alpha', .6))}")
        return out + ("text-shadow:" + ",".join(sh) + ";" if sh else "")

    # chữ 2 màu: dòng 1 kiểu đầu, các dòng sau kiểu cuối (như ap_kho)
    if row.get("dong1_rieng") and len(ls) == 1:       # kiểu TikTok có dòng đầu riêng: 1 dòng thì dùng kiểu chính
        old = old[-1:]
    st = [css(old[0])] + [css(old[-1] if len(old) > 1 else old[0])] * (len(ls) - 1)
    if mat.get("letter_spacing"):
        st = [x + f"letter-spacing:{mat['letter_spacing']:.2f}em;" for x in st]
    import chu_tang as ct
    kq = None
    if ct.BAT and n.get("chu"):             # CHỮ TẦNG: cùng cách kho_text.ap_kho dựng chữ CapCut
        if row.get("dong1_rieng") and len(ls) > 1:
            base_st = [old[0], old[-1]]
        elif row.get("dong1_rieng"):
            base_st = old[-1:]
        else:
            base_st = [old[0], old[-1]] if (len(old) > 1 and len(ls) > 1) else old[:1]
        base_st = _j.loads(_j.dumps(base_st))
        acc = kt._rgb(mau) if mau else next((s_["fill"]["content"]["solid"]["color"] for s_ in base_st
                                             if s_.get("fill", {}).get("content", {}).get("solid") and
                                             kt._nhan(s_["fill"]["content"]["solid"]["color"])), kt._hex_rgb("BRAND"))
        if mau:                            # đổi màu nhấn của kiểu sang màu video trước (như ap_kho)
            for s_ in base_st:
                for sol in ([s_.get("fill", {}).get("content", {}).get("solid", {})] +
                            [x.get("content", {}).get("solid", {}) for x in s_.get("strokes", []) + s_.get("shadows", [])]):
                    if sol.get("color") and kt._nhan(sol["color"]):
                        sol["color"] = kt._rgb(mau)
        kq = ct.dung(chr(10).join(ls), n["chu"], base_st, row, acc, kt._rgb(mau) if mau else None)
    if kq:
        ls_ = {}
        for i, t, s_ in kq[1]:
            ls_.setdefault(i, []).append(f'<span class="fg" style="{css(s_, False)}' +
                                         (f"letter-spacing:{mat['letter_spacing']:.2f}em;" if mat.get("letter_spacing") else "") +
                                         f'">{t}</span>')
        body = "".join(f'<span class="l" style="display:block;line-height:1.12">{"".join(ls_.get(i, []))}</span>'
                       for i in range(len(ls)))
    else:
        body = "".join(f'<span class="l" style="display:block;line-height:1.15"><span class="fg" style="{st[i]}">{l}</span></span>'
                       for i, l in enumerate(ls))
    box = ""
    if mat.get("background_style") and mat.get("background_alpha", 0) > 0 and str(mat.get("background_color", "")).startswith("#"):
        bc = kt._rgb(mat["background_color"])
        box = (f"display:inline-block;background:{rgba(bc, mat['background_alpha'])};"
               f"border-radius:{mat.get('background_round_radius', 0) * 60:.0f}px;padding:10px 30px 14px;")
    return (f'<div class="t t-kho" style="top:40px"><div style="{box}">{body}</div></div>')


def capcut_text(n, cx, cy, scale=1.0):
    """1 mục chữ CapCut thật + kiểu dáng (text-style)."""
    k = kieu(n)
    st = STYLE[k]
    item = {"text": "\n".join(lines(n)), "fontSize": round(st["px"] * scale / PX_PER_SIZE, 1), "color": st["color"],
            "x": round((cx - W / 2) / (W / 2), 4), "y": round(1 - 2 * cy / H, 4)}
    # dáng theo bộ kiểu chữ đang chọn (mặc định "thuong_hieu" = chinh viền trắng + bóng, nen nền màu thương hiệu)
    style = _capcut_style(BO_CHU[BO][k])
    return item, style


def fixed_text(text, px, color, cx, cy, bg=None, border=None, shadow=True):
    item = {"text": text, "fontSize": round(px / PX_PER_SIZE, 1), "color": color,
            "x": round((cx - W / 2) / (W / 2), 4), "y": round(1 - 2 * cy / H, 4)}
    style = {"alignment": 1}
    if bg:
        style.update({"bgColor": bg[0], "bgAlpha": bg[1], "bgStyle": 1, "bgRoundRadius": 0.45,
                      "bgWidth": 0.14, "bgHeight": 0.14, "bgHOffset": 0.0, "bgVOffset": 0.0})
    if border:
        style.update({"borderColor": border, "borderWidth": 0.04, "borderAlpha": 1.0})
    if shadow:
        style.update({"shadow": True, "shadowColor": "#000000", "shadowAlpha": 0.4, "shadowDistance": 4,
                      "shadowAngle": -45, "shadowSmoothing": 0.5})
    return item, style


def project_font(P, w=600):
    """Chép font Be Vietnam Pro (độ đậm w) vào dự án (draft trỏ tới đây, không phụ thuộc thư mục người dùng khác)."""
    src = FONT_DIR / f"be-vietnam-pro-{w}.ttf"
    dst = Path(P) / "font" / f"BeVietnamPro-{w}.ttf"
    if not dst.exists():
        if not src.exists():
            return None
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(src, dst)
    return dst


def patch_fonts(draft_dir, font_path, by_text=None):
    """Gắn font Be Vietnam Pro cho mọi chữ (mặc định font_path; by_text: {nội dung chữ: (đường dẫn, tên)})."""
    by_text = by_text or {}
    n = 0
    for f in Path(draft_dir).rglob("*"):
        if f.name not in ("draft_content.json", "template-2.tmp", "draft_info.json") or ".capcut-cli-history" in f.parts:
            continue
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        texts = j.get("materials", {}).get("texts", [])
        if not texts:
            continue
        for t in texts:
            try:
                txt = json.loads(t["content"]).get("text", "")
            except Exception:
                txt = ""
            if txt in by_text and by_text[txt] is None:
                continue                  # chữ theo kho chữ team: giữ font kho đã gắn
            fpath, ften = by_text.get(txt, (font_path, "Be Vietnam Pro SemiBold"))
            fp = Path(fpath).as_posix()
            t.update(font_path=fp, font_resource_id="", font_source_platform=0, font_title=ften,
                     font_name=ften, font_id="", initial_scale=1.0, line_max_width=LINE_MAX)
            c = json.loads(t["content"])
            for s in c.get("styles", []):
                s["font"] = {"path": fp, "id": ""}
                s["bold"] = False
                s["useLetterColor"] = True
            t["content"] = json.dumps(c, ensure_ascii=False)
            n += 1
        f.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    return n
