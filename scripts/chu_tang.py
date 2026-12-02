"""CHỮ TẦNG (02/12/2026) — người dùng: "text edit cho video vẫn cơ bản lắm".

Trước: mỗi chữ nhấn 1 màu, 1 cỡ, bóng mờ nhẹ -> trông như phụ đề. Giờ mỗi chữ nhấn (kiểu kho TTxx / kho team) là 1 THIẾT KẾ
nhiều tầng, vẫn là 1 chữ CapCut thật sửa được (nhiều khoảng kiểu trong cùng 1 chữ):
  1. TỪ KHOÁ NỔI: cụm đắt nhất (số, giá, %, "siêu/cực …", tặng / giảm / miễn phí / hời / chính hãng…) đổi màu nhấn và to hơn.
     Tự chọn, hoặc AI đánh dấu trong cau-hinh: "chu": ["Đổi sang", "GỌNG *SIÊU NHẸ*"].
  2. PHÂN TẦNG: chữ 2 dòng -> dòng chứa từ khoá TO (x1,12), dòng kia NHỎ (x0,72) như nhãn dẫn. Không có từ khoá -> dòng 1 to,
     cả dòng mang màu nhấn. Kiểu đã có dòng đầu riêng (dong1) giữ dòng đầu của kiểu.
  3. CHIỀU SÂU: chữ không nền -> bóng khối sắc (lệch, gần như không nhoè) + viền tối mảnh cho chữ sáng -> nổi trên mọi cảnh.
     Chữ có hộp nền giữ bóng nhẹ; chữ neon giữ quầng sáng.
Màu từ khoá: chữ thường -> màu nhấn (thương hiệu, đã chỉnh cho nổi); chữ vốn màu nhấn -> từ khoá trắng (đảo màu);
chữ trên hộp -> màu nhấn nếu đủ tương phản với hộp, không thì vàng / đen.
Tắt: "chu_tang": false trong cau-hinh.json.
"""
import copy, json, re, unicodedata

BAT = True
TO, NHO, KW1 = 1.1, 0.72, 1.22          # dòng to · dòng nhãn dẫn · từ khoá khi chữ chỉ 1 dòng
_D = r"(?<![\wÀ-ỹ])"
_C = r"(?![\wÀ-ỹ])"
TU_MANH = re.compile(
    _D + r"(\d[\d.,]*\s*(?:%|k|đ|tr|triệu|ml|g|kg|h|giờ|ngày|tháng|năm|cm|mm)?" + _C +
    r"|(?:siêu|cực|cực kỳ|rất|quá|hết sức|chống|không lo)\s+[\wÀ-ỹ]+(?:\s+[\wÀ-ỹ]+)?" +
    r"|(?:tặng|giảm|sale|ưu đãi|freeship|miễn phí|free)(?:\s+[\wÀ-ỹ%]+)?" +
    r"|hời|rẻ|chính hãng|duy nhất|độc quyền|bảo hành|mới nhất|hot|best seller|[\wÀ-ỹ]+!)" + _C, re.I)
# "siêu X Y" chỉ lấy thêm Y khi Y là tính từ ngắn đi kèm (vd "siêu nhẹ" đủ, "siêu nhẹ cho" thì bỏ "cho")
_DUNG = {"cho", "và", "với", "của", "là", "thì", "mà", "nha", "nhé", "luôn", "để", "khi", "ở", "bất", "kỳ"}


def _hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _lum(c):
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (f(x) for x in c[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _tp(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _sac(c):
    return max(c[:3]) - min(c[:3]) > 0.12


def phan_tich(chu):
    """chu: các dòng gốc (có thể có *từ khoá*) -> (dòng sạch, [(dòng, a, b)] từ khoá theo chỉ số ký tự, dòng to)."""
    lines, kws = [], []
    for i, c in enumerate(chu):
        c = unicodedata.normalize("NFC", c)
        s = ""
        for j, part in enumerate(c.split("*")):
            if j % 2 and part.strip():
                kws.append((i, len(s), len(s) + len(part)))
            s += part
        lines.append(s)
    if not kws:
        for i, s in enumerate(lines):
            m = TU_MANH.search(s)
            if m:
                a, b = m.start(), m.end()
                ws = s[a:b].split()
                while len(ws) > 1 and ws[-1].lower() in _DUNG:      # bỏ hư từ đuôi
                    ws.pop()
                kws.append((i, a, a + len(" ".join(ws))))
                break
    to = kws[0][0] if (kws and len(lines) > 1) else 0
    if not kws and len(lines) > 1:
        kws.append((0, 0, len(lines[0])))         # không có từ khoá: cả dòng to mang màu nhấn
    return lines, kws[:2], to


def _fill(s):
    return (s.get("fill", {}).get("content", {}).get("solid", {}) or {}).get("color", [1, 1, 1])


def _set_fill(s, rgb):
    s["fill"] = {"content": {"render_type": "solid", "solid": {"color": list(rgb)}}}


def _sau(s, mat):
    """Chiều sâu: bóng khối sắc + viền tối mảnh cho chữ sáng không viền (chữ không nền, không neon)."""
    sh = s.get("shadows") or []
    if sh and sh[0].get("distance", 4) == 0 and sh[0].get("diffuse", 0) > 0.6:
        return                                     # neon: giữ quầng sáng
    if mat.get("background_style") and mat.get("background_alpha", 0) > 0:
        return                                     # có hộp nền: giữ bóng nhẹ của kiểu
    s["shadows"] = [{"thickness_projection_angle": -45, "thickness_projection_enable": False, "diffuse": 0.06, "alpha": 0.88,
                     "distance": 6, "content": {"render_type": "solid", "solid": {"color": [0.03, 0.03, 0.05]}}, "angle": -45,
                     "thickness_projection_distance": 0}]
    if not [x for x in s.get("strokes", []) if x.get("width", 0) > 0] and _lum(_fill(s)) > 0.35:
        s["strokes"] = [{"content": {"render_type": "solid", "solid": {"color": [0.05, 0.05, 0.07]}}, "width": 0.035, "mode": 0}]


def _nen(mat, doi):
    """Màu hộp nền thật (hộp màu nhấn của mẫu được đổi sang màu video khi doi) hoặc None."""
    if mat.get("background_style") and mat.get("background_alpha", 0) > 0 and str(mat.get("background_color", "")).startswith("#"):
        bg = _hex_rgb(mat["background_color"])
        return list(doi) if (doi and _sac(bg)) else bg
    return None


def _mau_kw(base_fill, accent, mat, doi=None):
    bg = _nen(mat, doi)
    if bg:
        for c in (accent, _hex_rgb("#FFE14D"), [0.07, 0.07, 0.09], [1, 1, 1]):
            if _tp(c, bg) >= 3 and abs(_lum(c) - _lum(base_fill)) > 0.08:
                return c
        return accent
    if _sac(base_fill) and _tp(base_fill, accent) < 1.6:
        return [1, 1, 1]                           # chữ vốn màu nhấn -> từ khoá trắng (đảo màu)
    return accent


def _u16(t):
    return len(t.encode("utf-16-le")) // 2


def dung(text, chu, old, row, accent, doi=None):
    """text: chữ hiển thị (đã in hoa nếu kiểu in hoa, các dòng nối \\n); chu: dòng gốc (có *…*); old: kiểu của mẫu
    (theo thứ tự khoảng); row: dòng kho (mat, dong1_rieng); accent: [r,g,b] màu nhấn; doi: màu video thay màu nhấn của mẫu
    (None = không đổi).
    -> (styles có range utf-16 cho CapCut, [(dòng, đoạn chữ, style)] cho bản xem thử). None nếu không áp được."""
    ls = text.split("\n")
    lines, kws, to = phan_tich(chu)
    if [len(x) for x in lines] != [len(x) for x in ls]:
        return None
    mat = row["mat"]
    base = copy.deepcopy(old[-1] if row.get("dong1_rieng") else old[0])
    kicker = copy.deepcopy(old[0]) if (row.get("dong1_rieng") and len(old) > 1) else None
    kwc = _mau_kw(_fill(base), accent, mat, None if row.get("giu_mau") else doi)
    co_nen = _nen(mat, doi) is not None
    segs = []
    for i, l in enumerate(ls):
        if len(ls) > 1 and i != to:                # dòng nhãn dẫn
            if kicker is not None and i == 0:
                st = copy.deepcopy(kicker)
            else:
                st = copy.deepcopy(base); st["size"] = round(base.get("size", 12) * NHO, 2)
            _sau(st, mat)
            segs.append((i, l, st))
            continue
        big = copy.deepcopy(base)
        if len(ls) > 1:
            big["size"] = round(base.get("size", 12) * TO, 2)
        _sau(big, mat)
        k = sorted((a, b) for (li, a, b) in kws if li == i)
        p = 0
        for a, b in k:
            if a > p:
                segs.append((i, l[p:a], big))
            kw = copy.deepcopy(big)
            _set_fill(kw, kwc)
            if not co_nen and kwc != [1, 1, 1] and not (kw.get("shadows") and kw["shadows"][0].get("distance", 4) == 0):
                # từ khoá màu trên cảnh quay: màu tối -> viền trắng (kiểu TikTok), màu sáng -> viền tối
                kw["strokes"] = [{"content": {"render_type": "solid", "solid": {"color": [1, 1, 1] if _lum(kwc) < 0.3 else [0.05, 0.05, 0.07]}},
                                  "width": 0.045 if _lum(kwc) < 0.3 else 0.035, "mode": 0}]
            for st_ in kw.get("strokes", []):     # từ khoá không được trùng màu viền (vd từ khoá trắng + viền trắng)
                c_ = st_.get("content", {}).get("solid", {}).get("color")
                if c_ and st_.get("width", 0) > 0 and _tp(c_, kwc) < 2:
                    st_["content"]["solid"]["color"] = list(accent) if _tp(accent, kwc) >= 2 else [0.05, 0.05, 0.07]
            if len(ls) == 1:
                kw["size"] = round(big.get("size", 12) * KW1, 2)
            segs.append((i, l[a:b], kw))
            p = b
        if p < len(l) or not l:
            segs.append((i, l[p:], big))
    styles, pos = [], 0
    for j, (i, t, st) in enumerate(segs):
        if j and segs[j - 1][0] != i:
            pos += 1                               # ký tự xuống dòng thuộc khoảng trước
            styles[-1]["range"][1] = pos
        s = copy.deepcopy(st)
        s["range"] = [pos, pos + _u16(t)]
        pos += _u16(t)
        styles.append(s)
    return styles, segs
