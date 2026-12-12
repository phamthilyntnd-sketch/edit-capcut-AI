"""HIỆU ỨNG ĐỘNG (10/12/2026) — gói hiệu ứng kiểu video người nói hiện đại, TỰ VIẾT cho edit-capcut-ai, ghi thẳng vào
project CapCut (mọi chữ là chữ CapCut thật, sửa được). Lấy cảm hứng từ các kiểu dựng phổ biến (chữ sau đầu, phụ đề động,
thẻ đồ hoạ, chia khung) — KHÔNG chứa mã, thiết kế hay tài nguyên của skill Mike (giấy phép Mike cấm chép / phát tán).

Bật trong cau-hinh.json:  "hieu_ung_dong": true            (cả 4 phần)
                          "hieu_ung_dong": {"sau_dau": true, "phu_de": true, "the": true, "chia_khung": true}
Tuỳ chỉnh (AI đọc noi-dung.md rồi viết, thiếu thì máy tự chọn):
  "sau_dau": [{"khi": "<cụm lời>", "chu": "CHỮ TO"}]            chữ to nằm SAU đầu người nói (2–3 lần / video)
  "the":     [{"khi": "<cụm lời>", "kieu": "so", "nhan": "KÍCH THƯỚC", "so": "20×15×7 cm"},
              {"khi": "<cụm lời>", "kieu": "ds", "tieu_de": "3 MÀU", "muc": [["đen","đen"], ["trắng","trắng"], ["hồng","hồng"]]}]
              (ds: mỗi mục = [chữ hiện, từ trong lời để hiện đúng lúc nói])
  "phu_de_y": -0.32                                              vị trí phụ đề (âm = nửa dưới)
  broll[i]["chia_khung"]: true | false                          ép / cấm chia khung cho 1 cảnh trám

1. CHỮ SAU ĐẦU: chữ rất to, 1 dòng, đặt sao cho đầu người che 10–20% phần dưới chữ. Người nói được tách nền bằng u2net
   (trên máy) thành clip nền màu khoá (xanh lá / hồng / xanh dương — màu ít gặp nhất trong khung) đặt ở lớp
   "Nguoi tach nen" TRÊN lớp chữ, khoá màu bằng Chroma key của CapCut. Không đặt khi đang có cảnh trám.
2. PHỤ ĐỀ ĐỘNG Ở NGỰC: nhóm 1–2 dòng theo nhịp nói (ngắt ở dấu câu / chỗ ngừng), mỗi nhóm 1 TỪ NHẤN màu thương hiệu
   to hơn, hiện kiểu khác nhau xoay vòng, giữ tới nhóm sau (không trống giữa câu). Ẩn khi chữ nhấn đang ở nửa dưới.
3. THẺ ĐỒ HOẠ: "so" = nhãn nhỏ + con số lớn trên nền trắng bo góc, bật lên; "ds" = danh sách, mỗi mục là 1 viên màu
   trượt vào ĐÚNG LÚC nói tới. Tự tìm: câu có số + đơn vị, câu liệt kê >= 3 mục. Số chỉ lấy từ lời nói.
4. CHIA KHUNG + CHUYỂN CẢNH: cảnh trám NGANG -> thẻ cảnh trám nửa trên, người nói dời xuống nửa dưới (bản sao người nói ở
   lớp riêng, nền màu đậm thương hiệu). Cảnh trám dọc phủ kín: xen kẽ "phóng vào" (1.15 -> 1) và "thu nhỏ rời đi"
   (1 -> 0.6 + mờ) bằng keyframe CapCut, kèm tiếng whoosh.
5. ĐỒ HOẠ MINH HOẠ (11/12): dấu mộc ("quá hời", "giảm X%"…), 2 thẻ hai bên ("từ X đến Y", "cả X lẫn Y"), biển tên thương
   hiệu nhấp nháy ("ten_thuong_hieu" hoặc chữ IN HOA trong "fix").
6. KHUNG CẢNH TRÁM (11/12): cảnh trám dọc thành thẻ bo góc trên nền trơn + người nói thu nhỏ ở góc. broll[i]["khung"].
7. CHỮ NGHIÊNG CÓ CHÂN (11/12): xen kẽ từ nhấn phụ đề bằng Playfair Display (OFL) nghiêng.
"""
import json
import os
import re
import subprocess
import unicodedata
import wave
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 1080, 1920
FPS = 30
PX = 5.2                      # px / cỡ chữ CapCut (giống chu.PX_PER_SIZE)
PHO = set("""và với cho của là thì mà nhé nha nhá này đấy đây đó ạ ơi luôn rồi cũng các những một cái chiếc rất lắm quá
cực kỳ khi nên vì nếu như thế nào em anh chị mình bạn mọi người các bà chúng ta có được không đã đang sẽ vẫn còn ra vào
lên xuống đi về tới để trong ngoài trên dưới hơn nhất hay hoặc thật là luôn đấy nhỉ hả ấy""".split())
ANIM_PHU_DE = ["slide-up", "blur", "pop-up", "wipe-right", "mini-zoom", "showing-up", "typewriter", "bounce-in"]
PD_PX = 54                                                     # cỡ phụ đề ngực (Mike: nhỏ, nhẹ)
ANIM_NHAN_PD = ["pop-up", "mini-zoom", "bounce-in", "zoom-in"]   # nhóm có từ nhấn: vào có lực


def _bat(cfg):
    v = cfg.get("hieu_ung_dong")
    if not v:
        return {}
    phan = {"sau_dau": True, "phu_de": True, "the": True, "chia_khung": True,
            "do_hoa": True, "khung_tram": True, "chu_nghieng": True}
    if isinstance(v, dict):
        phan.update({k: bool(x) for k, x in v.items() if k in phan})
    return phan


def _y(px_center):
    """px tâm (từ trên xuống) -> toạ độ CapCut (-1..1, dương = lên trên)."""
    return round((H / 2 - px_center) / (H / 2), 4)


def _bd(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")


def _wav_dur(p):
    try:
        with wave.open(str(p)) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        return 0.5


# ------------------------------------------------------------------ dữ liệu chung
def _tu_timeline(P, pieces):
    """Từ (giữ lại sau cắt) kèm mốc trên timeline: [{w, s, e, ts, te, i(piece)}]."""
    src = P / "cat" / "transcript-sach.json"
    segs = json.loads((src if src.exists() else P / "transcript.json").read_text(encoding="utf-8"))
    out = []
    for gi, sg in enumerate(segs):
        for w in sg.get("words", []):
            mid = (w["s"] + w["e"]) / 2
            for i, p in enumerate(pieces):
                if p["s"] <= mid <= p["e"]:
                    out.append({"w": w["w"].strip(), "s": w["s"], "e": w["e"], "g": gi, "i": i,
                                "ts": p["o"] + max(0.0, w["s"] - p["s"]), "te": p["o"] + min(p["e"], w["e"]) - p["s"]})
                    break
    out.sort(key=lambda x: x["ts"])
    return out


def _mat_nguoi(P):
    f = P / "_nguoi.npz"
    if not f.exists():
        return None
    return np.load(f)["m"]          # (N, 320, 180) bool, 5 khung/giây trên timeline


def _dinh_dau(person, a, b):
    """Đỉnh đầu cao nhất (px từ trên) trong khoảng timeline a..b; None nếu không thấy người."""
    if person is None or not len(person):
        return None
    i0, i1 = int(a * 5), max(int(a * 5) + 1, int(b * 5))
    ds = []
    for m in person[i0:min(i1, len(person))]:
        cot = m[:, 45:135]                          # vùng giữa khung
        rows = np.where(cot.sum(1) >= 6)[0]
        if rows.size:
            ds.append(rows[0] * 6)
    return int(min(ds)) if ds else None


def _che(person, a, b, x0, y0, x1, y1):
    """Tỉ lệ hộp chữ bị người che (lớn nhất qua các khung)."""
    if person is None:
        return 0.0
    i0, i1 = int(a * 5), max(int(a * 5) + 1, int(b * 5))
    gx0, gy0, gx1, gy1 = max(0, x0 // 6), max(0, y0 // 6), min(180, x1 // 6 + 1), min(320, y1 // 6 + 1)
    if gx1 <= gx0 or gy1 <= gy0:
        return 0.0
    return float(max((m[gy0:gy1, gx0:gx1].mean() for m in person[i0:min(i1, len(person))]), default=0.0))


def _trong_canh_tram(broll, a, b):
    return any(x["start"] - 0.05 < b and a < x["start"] + x["duration"] + 0.05 for x in broll)


# ------------------------------------------------------------------ 2. phụ đề động
def _ban_do_roi(P, person):
    """Bản đồ 'không nên đặt chữ' theo thời gian (5 khung/giây, 320x180): mặt = 1, vùng nhiều chi tiết (sản phẩm, tay,
    hoa văn) = độ rối 0..1. Tường / nền trơn ~ 0."""
    f = P / "_nhap_bo_cuc.npz"
    if not f.exists():
        return None
    fr = np.load(f)["f"].astype(np.float32).mean(-1)
    gx = np.abs(np.diff(fr, axis=2, prepend=fr[:, :, :1]))
    gy = np.abs(np.diff(fr, axis=1, prepend=fr[:, :1, :]))
    roi = np.clip((gx + gy) / 40.0, 0, 1)
    if person is not None and len(person) == len(roi):
        import bo_cuc
        mat = np.array([bo_cuc.face_zone(m) for m in person])
        roi = np.maximum(roi, mat.astype(np.float32) * 3)
    return roi


def _diem_vung(ban_do, a, b, y0, y1):
    if ban_do is None:
        return 0.0
    i0, i1 = int(a * 5), max(int(a * 5) + 1, int(b * 5))
    v = ban_do[i0:min(i1, len(ban_do)), max(0, int(y0) // 6):int(y1) // 6 + 1, 20:160]
    return float(v.mean() + 5 * (v >= 3).mean()) if v.size else 0.0   # đè mặt: phạt rất nặng



DEM_CUOI = {"nè", "nha", "nhé", "nhá", "đó", "à", "ạ", "ha", "hen", "luôn nha", "đâu nha"}   # đệm cuối câu: bỏ khỏi phụ đề
DEM_DAU = {"thì", "rồi", "à", "ừ", "ờ"}


TU_GHEP = set(_bd(x) for x in """tỷ lệ|sử dụng|hỗ trợ|thiết kế|thanh thoát|bất kỳ|vô tình|đàn hồi|biến dạng|khuôn mặt|nhân viên|tư vấn
cửa hàng|địa chỉ|chất liệu|sản phẩm|khách hàng|giá cả|chất lượng|ưu đãi|miễn phí|giao hàng|thanh toán|bảo hành|chính hãng
tự nhiên|mềm mại|sang trọng|đơn giản|tiện lợi|an toàn|hiệu quả|trải nghiệm|tinh tế|tinh xảo|thoải mái|lịch sự|đối tác
văn phòng|thực tế|nhu cầu|đặc biệt|kích thước|màu sắc|thời trang|phong cách|làn da|mỹ phẩm|dưỡng ẩm|làm sạch|đường nét
sống mũi|cả ngày|vết đỏ|siêu nhẹ|siêu dẻo|nhẹ tay|cầm lên|chi tiết|đường may|tỉ mỉ|bền đẹp|dễ chịu|thông minh|rộng rãi
đựng đồ|đi làm|đi chơi|hằng ngày|mỗi ngày|công dụng|thành phần|nguồn gốc|xuất xứ|uy tín|cam kết|hoàn tiền|đổi trả
số lượng|có hạn|giá rẻ|giá tốt|hôm nay|ngay bây giờ|liền tay|chốt đơn|giỏ hàng|đặt hàng|mua hàng|nhắn tin|liên hệ
gia đình|con cái|vợ chồng|bạn bè|người dùng|mọi người|chị em|anh em|các bạn|nhân dịp|khuyến mãi|giảm giá|tặng kèm
quà tặng|mắt kính|gọng kính|tròng kính|kính mắt|túi xách|da thật|chống nước|chống trầy|cao cấp|bình dân|nhỏ gọn
bên ngoài|bên trong|kết hợp|điện thoại|độc đáo|chìa khóa|cẩu thả|trên mạng|xem kỹ|cận cảnh|êm tay|độ bóng|rất là|quá là
cực kỳ|đúng không|phải không|chắc chắn|trên ảnh|dây đeo|đeo chéo|đeo vai|phụ kiện|đi kèm|có thể|bởi vì|cho nên|vì vậy|nói chung|thật sự|thực sự|hiện nay|bây giờ|lúc nào""".replace("\n", "|").split("|"))
NGAT_TRUOC = set("""và với cho của là thì mà để khi còn trong tại từ đến hay hoặc nhưng nên vì nếu như theo cùng
mà còn được rồi đều vẫn lại""".split())


def _phat(toks, i, gaps=None):
    """Điểm phạt khi ngắt NGAY TRƯỚC toks[i] (âm = chỗ ngắt đẹp). gaps[i] = khoảng nghỉ (s) trước toks[i] khi nói:
    tiếng trong 1 từ ghép nói liền (~0s), giữa 2 cụm hay có nghỉ nhỏ -> nghỉ càng dài càng nên ngắt."""
    a, b = toks[i - 1], toks[i]
    g = -min(14.0, gaps[i] * 90) if gaps else 0.0
    if a[:1].isupper() and b[:1].isupper() or (a[:1].isupper() and re.match(r"\d", b)) or re.match(r"\d", a) and b[:1].isupper():
        return 60                                    # tên riêng / địa chỉ: không tách
    if a.endswith((",", ";", ":")):
        return -12 + g
    if b.lower() in NGAT_TRUOC and not (b.lower() == "là" and a.lower() in ("rất", "quá", "cực", "kỳ", "thì", "đó", "này", "gọi", "như", "nên")):
        return -8 + g
    if a.lower() in NGAT_TRUOC:
        return 10 + g                                # đừng để từ nối treo cuối dòng
    if _bd(a + " " + b) in TU_GHEP:
        return 40                                    # từ ghép quen thuộc: không cắt đôi
    if a.lower() not in PHO and b.lower() not in PHO:
        return 9 + g                                 # 2 tiếng nội dung liền nhau: hay là 1 từ ghép
    return g


def _cat_tot(toks, k, gaps=None):
    """Chia toks thành k phần dài gần bằng nhau, ngắt ở chỗ tự nhiên (quy hoạch động)."""
    n = len(toks)
    if k <= 1 or n <= 1:
        return [toks]
    k = min(k, n)
    muc = len(" ".join(toks)) / k
    INF = float("inf")
    f = [[INF] * (n + 1) for _ in range(k + 1)]
    tr = [[0] * (n + 1) for _ in range(k + 1)]
    f[0][0] = 0
    for j in range(1, k + 1):
        for e in range(1, n + 1):
            for b in range(j - 1, e):
                if f[j - 1][b] == INF:
                    continue
                L = len(" ".join(toks[b:e]))
                c = f[j - 1][b] + (L - muc) ** 2 / max(muc, 1) + (_phat(toks, b, gaps) if b else 0) + (25 if e - b == 1 and n > 2 else 0)
                if c < f[j][e]:
                    f[j][e], tr[j][e] = c, b
    out, e = [], n
    for j in range(k, 0, -1):
        b = tr[j][e]
        out.append(toks[b:e]); e = b
    return out[::-1]


def _chia_deu(toks, toi_da=32, gaps=None):
    """Chia 1 câu thành các nhóm (<= toi_da ký tự / nhóm), ngắt ở chỗ tự nhiên, không để từ lẻ."""
    L = len(" ".join(toks))
    return _cat_tot(toks, max(1, -(-L // toi_da)), gaps)


def _hai_dong(txt, gaps=None):
    toks = txt.split()
    if len(txt) > 16 and len(toks) >= 3:
        a, b = _cat_tot(toks, 2, gaps)
        return " ".join(a) + "\n" + " ".join(b)
    return txt


def _cum_nhan(txt):
    """Từ nhấn: CỤM 1–3 từ nội dung (số trước, rồi cụm dài nhất) -> (vị trí đầu, cuối) trên chuỗi (\n = 1 ký tự)."""
    flat = txt.replace("\n", " ").split()
    noi = [not (_bd(re.sub(r"\W", "", t)) == "" or t.lower() in PHO) for t in flat]
    best = None
    for i in range(len(flat)):
        if not noi[i]:
            continue
        j = i
        while j + 1 < len(flat) and noi[j + 1] and j - i < 2 and "\n" not in " ".join(flat[i:j + 2]):
            j += 1
        cum = " ".join(flat[i:j + 1])
        diem = (1 if re.search(r"\d", cum) else 0, len(cum))
        if best is None or diem > best[0]:
            best = (diem, i, j)
    if not best:
        return None
    _, i, j = best
    pos = len(" ".join(flat[:i])) + (1 if i else 0)
    return (pos, pos + len(" ".join(flat[i:j + 1])))


def _ghep_tg(cau, toks_moi):
    """Gán mốc thời gian cho các từ sau khi sửa (số từ có thể đổi): theo vị trí tỉ lệ trong câu."""
    n0, n1 = len(cau), len(toks_moi)
    return [(cau[min(n0 - 1, int(i * n0 / n1))]["ts"], cau[min(n0 - 1, int(i * n0 / n1))]["te"]) for i in range(n1)]


def phu_de(P, cfg, words, fix, mau, y_mac_dinh, an):
    """-> [{text, a, b, nhan:(i0,i1) | None}] nhóm phụ đề, kiểu BIÊN TẬP (12/12):
    · chia theo CÂU (đoạn Whisper mới viết hoa / dấu chấm / nghỉ > 0.8s) — không nhóm nào vắt qua 2 câu;
    · sửa chữ (fix) trên CẢ CÂU trước khi chia (cụm sửa không bị cắt đôi);
    · bỏ từ đệm cuối câu (nè, nha, đó…) và đầu câu (thì, rồi…) — "phu_de_giu_dem": true để giữ;
    · chia đều theo độ dài (<= 24 ký tự / nhóm), không để từ lẻ; 2 dòng cân nhau; nhấn CỤM 1–3 từ;
    · noi-dung.json có "phu_de": ["dòng/dòng", ...] cho câu đó -> dùng đúng chữ biên tập ("*cụm*" = nhấn)."""
    nd, bien_tap = [], []
    for ten, ds in (("noi-dung.json", nd), ("phu-de.json", bien_tap)):
        try:
            ds += json.loads((P / ten).read_text(encoding="utf-8"))
        except Exception:
            pass
    cau_ds, cur = [], []
    for w in words:
        if cur and (w["ts"] - cur[-1]["te"] > 0.8 or re.search(r"[.?!…]$", cur[-1]["w"])
                    or (w.get("g") != cur[-1].get("g") and w["w"][:1].isupper())):
            cau_ds.append(cur); cur = []
        cur.append(w)
    if cur:
        cau_ds.append(cur)
    out = []
    giu_dem = cfg.get("phu_de_giu_dem")
    for ci, cau in enumerate(cau_ds):
        het = (cau_ds[ci + 1][0]["ts"] - 0.04) if ci + 1 < len(cau_ds) and cau_ds[ci + 1][0]["ts"] - cau[-1]["te"] < 0.9 \
            else cau[-1]["te"] + 0.25
        mid = (cau[0]["s"] + cau[-1]["e"]) / 2
        bt = next((c.get("phu_de") for c in nd if c.get("phu_de") and c["a"] - 0.3 <= mid <= c["b"] + 0.3), None)
        if not bt:                                     # phu-de.json: [{"khi": "<vài chữ đầu câu>", "phu_de": [...]}]
            chuoi = " ".join(_bd(re.sub(r"[^\w%]", "", t)) for t in fix(" ".join(x["w"] for x in cau)).split())
            bt = next((c["phu_de"] for c in bien_tap if c.get("khi")
                       and " ".join(_bd(re.sub(r"[^\w%]", "", t)) for t in c["khi"].split()) in chuoi), None)
        if bt:                                         # chữ biên tập sẵn: mỗi nhóm bắt đầu lúc nói chữ đầu của nhóm
            tong = sum(len(x) for x in bt)
            t0, t1, da = cau[0]["ts"] - 0.04, het, 0
            bd_cau = [_bd(re.sub(r"[^\w%]", "", fix(w["w"]))) for w in cau]
            moc, con_tro = [], 0
            for gi, x in enumerate(bt):
                dau = [_bd(re.sub(r"[^\w%]", "", t)) for t in x.replace("*", "").replace("/", " ").split()][:2]
                k = next((i for i in range(con_tro, len(cau)) if dau and bd_cau[i] == dau[0]
                          and (len(dau) < 2 or i + 1 >= len(cau) or bd_cau[i + 1] == dau[1])), None)
                if gi == 0:
                    k = 0
                moc.append(cau[k]["ts"] - 0.04 if k is not None else None)
                con_tro = k + 1 if k is not None else con_tro
            A = []
            for gi, x in enumerate(bt):                # mốc đầu nhóm: theo chữ khớp, không khớp thì theo tỉ lệ độ dài
                a = moc[gi] if moc[gi] is not None else t0 + (t1 - t0) * da / tong
                A.append(max(a, A[-1] + 0.4) if A else a)
                da += len(x)
            A.append(t1)
            for gi, x in enumerate(bt):
                x = re.sub(r"\s*/\s*", "/", x.strip())
                a, b_ = A[gi], max(A[gi + 1], A[gi] + 0.4)
                txt = x.replace("*", "").replace("/", "\n").strip()
                m = re.search(r"\*([^*]+)\*", x.replace("/", "\n"))
                nhan = None
                if m:
                    pos = len(x.replace("/", "\n")[:m.start()].replace("*", ""))
                    nhan = (pos, pos + len(m.group(1)))
                out.append({"text": txt, "a": round(max(0.0, a), 3), "b": round(b_, 3), "nhan": nhan})
            continue
        goc = [re.sub(r"[.?!…,;:]+$", "", x["w"]) for x in cau]
        toks = fix(" ".join(t for t in goc if t)).split()
        if not giu_dem:
            while len(toks) > 2 and (toks[-1].lower() in DEM_CUOI or " ".join(toks[-2:]).lower() in DEM_CUOI):
                toks = toks[:-2] if " ".join(toks[-2:]).lower() in DEM_CUOI else toks[:-1]
            while len(toks) > 2 and toks[0].lower() in DEM_DAU:
                toks = toks[1:]
        if not toks or (len(toks) == 1 and (toks[0].lower() in PHO or toks[0].lower() in ("cái", "này", "à", "ừ", "ờ"))):
            continue                                   # câu chỉ 1 tiếng đệm: không làm phụ đề
        tg = _ghep_tg(cau, toks)
        gaps = [0.0] + [max(0.0, tg[i][0] - tg[i - 1][1]) for i in range(1, len(tg))]
        k = 0
        nh = _chia_deu(toks, int(cfg.get("phu_de_toi_da", 32)), gaps)
        for gi, g in enumerate(nh):
            a = tg[k][0] - 0.04
            gp = [0.0] + gaps[k + 1:k + len(g)]
            k += len(g)
            b = (tg[k][0] - 0.04) if gi + 1 < len(nh) else het
            txt = _hai_dong(" ".join(g), gp)
            out.append({"text": txt, "a": round(max(0.0, a), 3), "b": round(b, 3), "nhan": _cum_nhan(txt)})
    return [x for x in out if x["b"] - x["a"] > 0.2 and not any(a0 < x["b"] and x["a"] < b0 for a0, b0 in an)]


# ------------------------------------------------------------------ 1. chữ sau đầu
def chon_sau_dau(P, cfg, words, nd, broll, fix, toi_da=3, nhan_ngan=(), ban=(), tu_giay=0.0):
    ep = cfg.get("sau_dau")
    out = []
    if ep:
        for x in ep:
            t0 = _tim(words, x.get("khi", ""))
            if t0 is not None:
                out.append({"chu": x["chu"].upper(), "a": t0, "b": _het_cau(words, t0)})
    elif nhan_ngan:
        out = [dict(x) for x in nhan_ngan]
    elif cfg.get("sau_dau_tu_chon"):
        ung = [c for c in nd or [] if ("sau đầu" in (c.get("mike") or "") or c.get("vai") == "hook")]
        ung.sort(key=lambda c: (not c.get("chon_mike"), c["a"]))
        for c in ung:
            t0 = _tim(words, c["text"][:30])
            if t0 is None:
                continue
            tu = [t for t in re.findall(r"\w+", c["text"]) if t.lower() not in PHO and len(t) >= 3]
            if not tu:
                continue
            # 1–2 từ nội dung dài nhất, giữ thứ tự trong câu
            chon = sorted(sorted(tu, key=lambda t: -len(_bd(t)))[:2], key=lambda t: c["text"].find(t))
            out.append({"chu": fix(" ".join(chon)).upper(), "a": t0, "b": _het_cau(words, t0)})
    kq = []
    for x in sorted(out, key=lambda x: x["a"]):
        x["b"] = min(x["b"], x["a"] + 3.0)
        if x["b"] - x["a"] < 1.0 or x["a"] < tu_giay or _trong_canh_tram(broll, x["a"], x["b"]):
            continue
        if not x.get("_thay") and any(a0 < x["b"] and x["a"] < b0 for a0, b0 in ban if (a0, b0) != x.get("_khoang")):
            continue
        if kq and x["a"] - kq[-1]["b"] < (1.0 if x.get("_thay") else 6.0):
            continue
        kq.append(x)
        if len(kq) >= toi_da:
            break
    return kq


def _tim(words, cum):
    t = [_bd(x) for x in re.findall(r"\w+", cum)][:6]
    if not t:
        return None
    ws = [_bd(re.sub(r"\W", "", w["w"])) for w in words]
    for k in range(len(words)):
        if ws[k:k + len(t)] == t or (len(t) >= 3 and ws[k:k + 3] == t[:3]):
            return round(words[k]["ts"] - 0.05, 3)
    return None


def _het_cau(words, t0):
    ks = [k for k, w in enumerate(words) if w["ts"] >= t0 - 0.06]
    if not ks:
        return t0 + 1.5
    k = ks[0]
    while k + 1 < len(words) and words[k + 1]["ts"] - words[k]["te"] < 0.6 and not re.search(r"[.?!…]$", words[k]["w"]):
        k += 1
    return round(words[k]["te"] + 0.2, 3)


def dat_sau_dau(x, person):
    """Cỡ + vị trí chữ: đầu người che 10–20% phần dưới chữ, không lên quá vùng an toàn trên (y >= 230)."""
    dong = x["chu"].split("\n")
    n = max(len(d) for d in dong)
    px = int(min(230 if len(dong) == 1 else 170, 960 / max(1, n * 0.74)))
    h = int(px * 1.15 * len(dong))
    w = int(min(1040, n * px * 0.74))
    x0, x1 = (W - w) // 2, (W + w) // 2
    dd = _dinh_dau(person, x["a"], x["b"])
    if dd is None:
        cy = 470
    else:
        cy = dd + int(h * 0.15) - h // 2
        for _ in range(40):
            if _che(person, x["a"], x["b"], x0, cy - h // 2, x1, cy + h // 2) <= 0.2:
                break
            cy -= 12
        cy = max(230 + h // 2, cy)
    x.update(px=px, cy=cy, box=(x0, cy - h // 2, x1, cy + h // 2))
    return x


def _mau_khoa(frames):
    """Chọn màu khoá ít gặp nhất trong khung người nói."""
    f = np.concatenate([fr.reshape(-1, 3)[::37] for fr in frames]).astype(np.int16)
    best, bc = None, 1e18
    for hexc, rgb in (("#00FF00", (0, 255, 0)), ("#FF00FF", (255, 0, 255)), ("#0000FF", (0, 0, 255))):
        d = np.abs(f - np.array(rgb)).sum(1)
        c = (d < 260).mean()
        if c < bc:
            best, bc = (hexc, rgb), c
    return best


def tach_nen(aroll_v, pieces, a, b, out_dir, ref):
    """Clip người nói đã tách nền (nền màu khoá) cho khoảng timeline a..b -> [{path, start, duration, i, key}]."""
    import bo_cuc
    sess = bo_cuc._sess()
    if sess is None:
        return []
    name = sess.get_inputs()[0].name
    mean, std = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])
    out = []
    for i, p in enumerate(pieces):
        o1 = p["o"] + (p["e"] - p["s"])
        lo, hi = max(a, p["o"]), min(b, o1)
        if hi - lo < 0.1:
            continue
        s0, dur = p["s"] + (lo - p["o"]), hi - lo
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s0:.3f}", "-i", str(aroll_v), "-t", f"{dur:.3f}",
                            "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
        if not len(fr):
            continue
        hexc, rgb = _mau_khoa(fr[::10])
        f = out_dir / f"{ref}_{i}.mp4"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast",
                                "-pix_fmt", "yuv420p", str(f)], stdin=subprocess.PIPE)
        bg = np.array(rgb, np.float32)
        for im in fr:
            x = np.asarray(Image.fromarray(im).resize((320, 320), Image.BILINEAR), np.float32)
            x = x / max(x.max(), 1e-6)
            pr = sess.run(None, {name: ((x - mean) / std).transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
            pr = (pr - pr.min()) / max(pr.max() - pr.min(), 1e-6)
            al = np.asarray(Image.fromarray((pr * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
            al = np.clip((al - 0.4) / 0.25, 0, 1)[..., None]
            enc.stdin.write((im * al + bg * (1 - al)).astype(np.uint8).tobytes())
        enc.stdin.close()
        enc.wait()
        out.append({"path": str(f), "start": round(lo, 4), "duration": round(hi - lo, 4), "i": i, "key": hexc})
    return out


# ------------------------------------------------------------------ 3. thẻ đồ hoạ
SO_RE = re.compile(r"(\d+(?:[.,]\d+)?(?:\s*[x×]\s*\d+(?:[.,]\d+)?)*)\s*(cm|mm|m|kg|g|ml|l|k|nghìn|ngàn|triệu|tr|%|đ|đồng|màu|ngày|tháng|năm|giờ|phút)?", re.I)
NHAN_SO = [("kích thước", "KÍCH THƯỚC"), ("giá", "GIÁ"), ("màu", "SỐ MÀU"), ("giảm", "GIẢM"), ("dung tích", "DUNG TÍCH"),
           ("nặng", "TRỌNG LƯỢNG"), ("bảo hành", "BẢO HÀNH"), ("ngày", "THỜI GIAN")]


def chon_the(P, cfg, words, nd, broll, fix, ban=()):
    ep = cfg.get("the")
    out = []
    if ep:
        for x in ep:
            t0 = _tim(words, x.get("khi", ""))
            if t0 is None:
                continue
            x = dict(x, a=t0, b=_het_cau(words, t0) + 0.4)
            if x.get("kieu") == "ds":
                x["muc"] = [[m[0], _tim(words, m[1] if len(m) > 1 else m[0]) or t0 + 0.4 * j] for j, m in enumerate(x.get("muc", []))]
            out.append(x)
    else:
        for c in nd or []:
            txt = fix(c["text"])
            t0 = _tim(words, c["text"][:30])
            if t0 is None:
                continue
            b0 = _het_cau(words, t0) + 0.4
            m = SO_RE.search(txt)
            if m and m.group(2) and m.group(1):
                nhan = next((v for k, v in NHAN_SO if k in txt.lower()), "")
                so = (m.group(1).replace("x", "×").replace(" ", "") + " " + (m.group(2) or "")).strip()
                if nhan:
                    out.append({"kieu": "so", "nhan": nhan, "so": so, "a": t0, "b": b0})
                    continue
            # liệt kê: >= 3 mục ngắn tách bởi dấu phẩy / "và"
            phan = [s.strip() for s in re.split(r",|\bvà\b|\bhay là\b|\bhoặc\b", txt) if s.strip()]
            phan = [re.sub(r"^(là|như là|như)\s+", "", s) for s in phan]
            if len(phan) >= 3 and all(1 <= len(s.split()) <= 4 for s in phan[-3:]):
                muc = phan[-4:] if len(phan) >= 4 and len(phan[-4].split()) <= 4 else phan[-3:]
                ds = [[s[0].upper() + s[1:], _tim(words, s) or t0 + 0.5 * j] for j, s in enumerate(muc)]
                out.append({"kieu": "ds", "tieu_de": "", "muc": ds, "a": min(d[1] for d in ds) - 0.1, "b": b0 + 0.3})
    kq = []
    for x in sorted(out, key=lambda x: x["a"]):
        x["b"] = min(x["b"], x["a"] + 4.0)
        if _trong_canh_tram(broll, x["a"], x["b"]) or any(a0 < x["b"] and x["a"] < b0 for a0, b0 in ban):
            continue
        if kq and x["a"] - kq[-1]["b"] < 4.0:
            continue
        kq.append(x)
    return kq[:int(cfg.get("the_toi_da", 4))]


# ------------------------------------------------------------------ 4. chia khung
def _ngang(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                        "-of", "json", str(path)], capture_output=True, text=True)
    try:
        s = json.loads(r.stdout)["streams"][0]
        w, h = s["width"], s["height"]
        rot = abs(int(next((d.get("rotation", 0) for d in s.get("side_data_list", [])), 0)))
        if rot in (90, 270):
            w, h = h, w
        return w > h * 1.15
    except Exception:
        return False


def _nen_mau(P, mau):
    f = P / "chu" / "_nen_chia_khung.png"
    f.parent.mkdir(exist_ok=True)
    c = tuple(int(mau.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    top = np.array([int(v * 0.22) for v in c], np.float32)
    bot = np.array([int(v * 0.08) for v in c], np.float32)
    t = np.linspace(0, 1, H)[:, None, None]
    im = (top * (1 - t) + bot * t).repeat(W, 1).astype(np.uint8)
    Image.fromarray(im).save(f)
    return f


# ------------------------------------------------------------------ 5. đồ hoạ minh hoạ (11/12/2026)
# Thiết kế riêng của edit-capcut-ai: dấu mộc, 2 thẻ hai bên người nói, biển tên thương hiệu nhấp nháy như đèn.
MOC = [(r"\bqua (la )?(hoi|hoi)\b", "QUÁ HỜI"), (r"\bsieu hoi\b", "SIÊU HỜI"), (r"\bgiam (\d+) ?(%|phan tram)", "GIẢM {0}%"),
       (r"\bmien phi\b", "MIỄN PHÍ"), (r"\b(sieu|qua) re\b", "SIÊU RẺ"), (r"\bchinh hang\b", "CHÍNH HÃNG"),
       (r"\bbao hanh (\d+) (thang|nam)\b", "BẢO HÀNH {0} {1}")]
HAI_BEN = [r"\btu ((?:\w+ ){1,3}?)(?:den|toi|cho den) ((?:\w+ ){1,3}?)(?:deu|cung|luon|nha|nhe|thi)\b",
           r"\bca ((?:\w+ ){1,2}?)lan ((?:\w+ ){1,2}?)(?:luon|nha|nhe|deu|$)",
           r"\bvua ((?:\w+ ){1,2}?)vua ((?:\w+ ){1,2}?)(?:luon|nha|nhe|ma|$)"]


def _chuoi(words):
    """Chuỗi không dấu của các từ + vị trí bắt đầu từng từ (để đổi khớp regex -> chỉ số từ)."""
    s, st = "", []
    for w in words:
        st.append(len(s))
        s += _bd(re.sub(r"[^\w%]", "", w["w"])) + " "
    return s, st


def _k(st, pos):
    return max(i for i, v in enumerate(st) if v <= pos)


def _thuong_hieu(cfg):
    if cfg.get("ten_thuong_hieu"):
        return str(cfg["ten_thuong_hieu"]).upper()
    for v in (cfg.get("fix") or {}).values():
        if isinstance(v, str) and v.isupper() and v.isalpha() and 4 <= len(v) <= 12:
            return v
    return None


def chon_do_hoa(cfg, words, broll, fix, tu_giay, person):
    """-> [{kieu: moc|hai_ben|bien, ...}] — mỗi kiểu tối đa 1 lần (do_hoa_toi_da), không trong cảnh trám."""
    s, st = _chuoi(words)
    out = []
    # dấu mộc
    for pat, mau_chu in MOC:
        m = re.search(pat, s)
        if m:
            k = _k(st, m.start())
            a = words[k]["ts"] - 0.05
            chu = mau_chu
            if "{" in mau_chu:
                chu = mau_chu.format(*[{"thang": "THÁNG", "nam": "NĂM"}.get(g, g) for g in m.groups() if g])
            out.append({"kieu": "moc", "chu": chu, "a": a, "b": min(a + 2.6, max(a + 1.6, _het_cau(words, a)))})
            break
    # 2 thẻ hai bên
    for pat in HAI_BEN:
        m = re.search(pat, s)
        if not m:
            continue
        muc = []
        for gi in (1, 2):
            k0, k1 = _k(st, m.start(gi)), _k(st, m.end(gi) - 1)
            chu = fix(" ".join(re.sub(r"[.,?!…]+$", "", w["w"]) for w in words[k0:k1 + 1])).strip()
            muc.append([chu[:1].upper() + chu[1:], words[k0]["ts"] - 0.05])
        if all(1 <= len(c) <= 16 for c, _ in muc):
            a = muc[0][1]
            out.append({"kieu": "hai_ben", "muc": muc, "a": a, "b": max(muc[1][1] + 1.3, _het_cau(words, a) + 0.4)})
            break
    # biển tên thương hiệu (lần nhắc đầu sau thumbnail)
    th = _thuong_hieu(cfg)
    if th:
        for k, w in enumerate(words):
            if w["ts"] >= tu_giay and _bd(th).upper() in _bd(fix(w["w"])).upper().replace(" ", ""):
                a = w["ts"] - 0.08
                out.append({"kieu": "bien", "chu": th, "a": a, "b": min(a + 2.0, max(a + 1.1, _het_cau(words, a)))})
                break
    kq = []
    for x in sorted(out, key=lambda x: x["a"]):
        # cảnh trám che đầu câu -> lùi tới hết cảnh trám; cảnh trám chen giữa -> cắt ngắn lại
        for br in sorted(broll, key=lambda b: b["start"]):
            b0, b1 = br["start"], br["start"] + br["duration"]
            if b0 - 0.05 <= x["a"] < b1:
                x["a"] = b1 + 0.05
            elif x["a"] < b0 < x["b"] + 0.05:
                x["b"] = b0 - 0.1
        if x["kieu"] == "hai_ben":
            x["muc"] = [[c, max(t, x["a"])] for c, t in x["muc"]]
            x["b"] = min(max(x["b"], x["a"] + 1.2, x["muc"][-1][1] + 0.8), x["a"] + 2.2)
        x["a"], x["b"] = round(max(0.0, x["a"]), 3), round(x["b"], 3)
        if x["a"] < tu_giay or x["b"] - x["a"] < (0.9 if x["kieu"] == "bien" else 1.1) or _trong_canh_tram(broll, x["a"], x["b"]):
            print(f"  · bỏ đồ hoạ {x['kieu']} {x['a']:.1f}s: dính cảnh trám / quá ngắn")
            continue
        kq.append(x)
    return kq


def _dat_hai_ben(x, person):
    """Chọn hàng dọc cho 2 thẻ (trái / phải người nói) ít bị người che nhất."""
    best = None
    for cy in (1000, 880, 1120, 760):
        che = max(_che(person, x["a"], x["b"], int(W / 2 + sx * W / 2) - 160, cy - 45, int(W / 2 + sx * W / 2) + 160, cy + 45)
                  for sx in (-0.52, 0.52))
        if best is None or che < best[0]:
            best = (che, cy)
    return best


def _dat_moc(x, person):
    best = None
    for sx in (-0.3, 0.3):
        for cy in (1250, 1150, 1350):
            cx = int(W / 2 + sx * W / 2)
            che = _che(person, x["a"], x["b"], cx - 230, cy - 70, cx + 230, cy + 70)
            if best is None or che < best[0] - 0.02:
                best = (che, sx, cy)
    return best


def _nen_khung(P, mau, toi):
    f = P / "chu" / f"_nen_khung_{'toi' if toi else 'sang'}.png"
    f.parent.mkdir(exist_ok=True)
    c = np.array([int(mau.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    if toi:
        top, bot = c * 0.10 + 12, c * 0.04 + 6
    else:
        top, bot = 244 * 0.92 + c * 0.08, 232 * 0.9 + c * 0.1
    t = np.linspace(0, 1, H)[:, None, None]
    Image.fromarray(np.clip(top * (1 - t) + bot * t, 0, 255).repeat(W, 1).astype(np.uint8)).save(f)
    return f


def _nen_sau_dau(P, cy):
    f = P / "chu" / f"_nen_sau_dau_{int(cy)}.png"
    if f.exists():
        return f
    f.parent.mkdir(exist_ok=True)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.55) / (H * 0.65)) ** 2)
    toi = np.clip(0.35 + 0.35 * r, 0, 0.7)                       # tối dần ra mép
    glow = np.exp(-(((xx - W / 2) / 420) ** 2 + ((yy - cy) / 170) ** 2))
    rgb = np.zeros((H, W, 3), np.float32)
    rgb += np.array([255, 205, 130], np.float32) * glow[..., None]
    a = np.clip(toi * (1 - glow) + 0.45 * glow, 0, 1)
    im = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(f)
    return f


def _gop(ds):
    out = []
    for a, b in sorted(ds):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


# ------------------------------------------------------------------ ghép vào spec
def them(P, cfg, ctx):
    """Thêm các lớp vào spec trước khi compile. Trả 'hau' để sau_compile() gắn khoá màu, hiệu ứng chữ, font."""
    phan = _bat(cfg)
    if not phan:
        return None
    P = Path(P)
    pieces, total, broll, tracks, ops = ctx["pieces"], ctx["total"], ctx["broll"], ctx["tracks"], ctx["ops"]
    mau, fix, zs = ctx["mau"], ctx["fix"], ctx["zs"]
    words = _tu_timeline(P, pieces)
    person = _mat_nguoi(P)
    ndf = P / "noi-dung.json"
    nd = json.loads(ndf.read_text(encoding="utf-8")) if ndf.exists() else []
    # nd ở giờ nguồn -> giữ nguyên (chỉ dùng chữ để tìm mốc trên timeline)
    co_ra = set()                                         # cảnh trám đã có hiệu ứng rời đi riêng
    hau = {"chroma": [], "anim": [], "font": {}, "bao": [], "chia": [], "khung_tram": [], "khung_nho": [], "vung_khung": [],
           "serif": [], "gian_chu": {}}
    sfx = []
    dir_ = P / "chu" / "dong"
    dir_.mkdir(parents=True, exist_ok=True)

    # chữ nhấn sẵn có ở nửa dưới -> phụ đề nhường
    an_duoi, an_tren = [], []
    for t in tracks:
        if t["type"] == "text" and t["name"].startswith("Nhan nha"):
            for it in t["items"]:
                (an_duoi if it.get("y", 0) < 0 else an_tren).append((it["start"], it["start"] + it["duration"]))

    # 4. CHIA KHUNG + chuyển cảnh trám
    if (phan["chia_khung"] or phan["khung_tram"]) and broll:
        goc = {f"b{i}": x for i, x in enumerate(cfg.get("broll", []))}
        tram = next((t for t in tracks if t["name"] == "Canh tram"), None)
        nen, ban_sao, khung, goc_nho = [], [], [], []
        luot = 0
        cuoi = max(broll, key=lambda b: b["start"])
        for b in sorted(broll, key=lambda b: b["start"]):
            it = next((x for x in (tram or {}).get("items", []) if x["ref"] == b["ref"]), None)
            if not it:
                continue
            g = goc.get(b["ref"].split("_")[0], {})
            ep = g.get("chia_khung")
            if phan["chia_khung"] and (ep is True or (ep is None and _ngang(b["path"]))):
                it["scale"], it["y"] = 0.94, _y(330)
                if not nen:
                    nen_png = _nen_mau(P, mau)
                nen.append({"path": str(nen_png), "start": b["start"], "duration": b["duration"], "volume": 0,
                            "ref": f"hd_nen{len(nen)}"})
                for i, p in enumerate(pieces):          # bản sao người nói dời xuống nửa dưới
                    o1 = p["o"] + (p["e"] - p["s"])
                    lo, hi = max(b["start"], p["o"]), min(b["start"] + b["duration"], o1)
                    if hi - lo >= 0.05:
                        ban_sao.append({"path": str(ctx["aroll_v"]), "start": round(lo, 4), "duration": round(hi - lo, 4),
                                        "sourceStart": p["s"] + (lo - p["o"]), "volume": 0, "y": _y(1290),
                                        "scale": max(1.0, zs[i]), "ref": f"hd_bs{len(ban_sao)}"})
                b["vao"], b["ra"] = "slide-down", None
                hau["chia"].append(b["ref"])
                hau["bao"].append(f"chia khung {b['start']:.1f}s")
                sfx.append((b["start"], "whoosh", 0.22))
            elif phan["khung_tram"] and g.get("khung") is not False and (
                    g.get("khung") or (luot % 3 == 1 and b["duration"] >= 2.0 and b["start"] > 3.0
                                       and not (b is cuoi and b["start"] > total * 0.75))):   # cảnh kết: toàn khung (Mike)
                # KHUNG CẢNH TRÁM: cảnh trám thành thẻ bo góc trên nền trơn, người nói thu nhỏ ở góc dưới phải
                ref, d = it["ref"], b["duration"]
                toi = len(khung) % 2 == 1
                it["scale"], it["x"], it["y"] = 0.5, -0.08, _y(900)
                ops += [{"op": "keyframe", "target": ref, "property": "position_y", "time": 0, "value": _y(900) - 0.06},
                        {"op": "keyframe", "target": ref, "property": "position_y", "time": 0.28, "value": _y(900),
                         "easing": "ease-out"},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0, "value": 0.0},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0.16, "value": 1.0}]
                khung.append({"path": str(_nen_khung(P, mau, toi)), "start": b["start"], "duration": d, "volume": 0,
                              "ref": f"hd_kn{len(khung)}"})
                for i, p in enumerate(pieces):
                    o1 = p["o"] + (p["e"] - p["s"])
                    lo, hi = max(b["start"], p["o"]), min(b["start"] + d, o1)
                    if hi - lo >= 0.05:
                        r2 = f"hd_kp{len(goc_nho)}"
                        goc_nho.append({"path": str(ctx["aroll_v"]), "start": round(lo, 4), "duration": round(hi - lo, 4),
                                        "sourceStart": p["s"] + (lo - p["o"]), "volume": 0, "x": 0.574, "y": _y(1120),
                                        "scale": 0.27, "ref": r2})
                        if abs(lo - b["start"]) < 0.01:
                            ops += [{"op": "keyframe", "target": r2, "property": "uniform_scale", "time": 0, "value": 0.15},
                                    {"op": "keyframe", "target": r2, "property": "uniform_scale", "time": 0.25, "value": 0.27,
                                     "easing": "ease-out"}]
                        hau["khung_nho"].append(lo)
                b["vao"] = b["ra"] = None
                hau["chia"].append(b["ref"])
                hau["khung_tram"].append(b["start"])
                hau["vung_khung"].append((b["start"], b["start"] + d))
                hau["bao"].append(f"khung cảnh trám {b['start']:.1f}s")
                sfx.append((b["start"], "swipe", 0.2))
                luot += 1
            else:
                ref = it["ref"]
                d = b["duration"]
                if luot % 2 == 0:            # phóng vào
                    ops += [{"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0, "value": 1.15},
                            {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": min(0.3, d / 3), "value": 1.0,
                             "easing": "ease-out"}]
                    sfx.append((b["start"], "whoosh", 0.18))
                elif d > 1.6:                # thu nhỏ rời đi
                    t1 = d - 0.32
                    ops += [{"op": "keyframe", "target": ref, "property": "uniform_scale", "time": t1, "value": 1.0},
                            {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": d - 0.02, "value": 0.6,
                             "easing": "ease-in"},
                            {"op": "keyframe", "target": ref, "property": "alpha", "time": t1, "value": 1.0},
                            {"op": "keyframe", "target": ref, "property": "alpha", "time": d - 0.02, "value": 0.0}]
                    sfx.append((b["start"] + t1, "whip", 0.2))
                    co_ra.add(b["ref"])
                b["vao"] = b["ra"] = None
                luot += 1
        if nen:
            i_tram = tracks.index(tram)
            tracks.insert(i_tram, {"type": "video", "name": "Nguoi chia khung", "items": ban_sao})
            tracks.insert(i_tram, {"type": "video", "name": "Nen chia khung", "items": nen})
        if khung:
            i_tram = tracks.index(tram)
            tracks.insert(i_tram + 1, {"type": "video", "name": "Nguoi khung tram", "items": goc_nho})
            tracks.insert(i_tram, {"type": "video", "name": "Nen khung tram", "items": khung})

    # 1. CHỮ SAU ĐẦU (+ lớp người tách nền phía trên)
    sau = []
    if phan["sau_dau"]:
        thumb_het = max([i["start"] + i["duration"] for t in tracks if t["type"] == "text" and t["name"].startswith("Thumbnail")
                         for i in t["items"]] or [0.0])
        nhan_ngan = []
        for t in tracks:
            if t["type"] == "text" and t["name"].startswith("Nhan nha"):
                for it in t["items"]:
                    dong = [d.strip() for d in it["text"].split("\n") if d.strip()]
                    if len(dong) <= 2 and all(len(d) <= 13 for d in dong) and "?" not in it["text"] and "·" not in it["text"]:
                        nhan_ngan.append({"chu": "\n".join(dong).upper(), "a": it["start"], "b": it["start"] + it["duration"],
                                          "_khoang": (it["start"], it["start"] + it["duration"]), "_it": it})
        ban_t = an_tren + an_duoi
        th = _thuong_hieu(cfg)                 # câu thương hiệu / slogan -> tên thương hiệu thành chữ sau đầu
        if th and cfg.get("sau_dau_thuong_hieu", True) and not cfg.get("sau_dau"):
            for c in nd or []:
                if c.get("loai") == "thuong_hieu" or c.get("vai") == "thuong_hieu":
                    t0 = _tim(words, c["text"][:30])
                    if t0 is not None:
                        nhan_ngan.append({"chu": th, "a": t0, "b": _het_cau(words, t0), "_khoang": (t0, t0), "_thay": True})
                        break
        sau = [dat_sau_dau(x, person) for x in chon_sau_dau(P, cfg, words, nd, broll, fix, int(cfg.get("sau_dau_toi_da", 3)),
                                                            nhan_ngan, ban_t, thumb_het + 0.2)]
        for x in sau:                         # tên thương hiệu sau đầu thay chữ nhấn trùng giờ
            if x.get("_thay"):
                for t in tracks:
                    if t["type"] == "text" and t["name"].startswith("Nhan nha"):
                        for it in list(t["items"]):
                            if it["start"] < x["b"] and x["a"] < it["start"] + it["duration"]:
                                t["items"].remove(it)
                                ops[:] = [o for o in ops if o.get("target") != it.get("ref")]
                                hau.setdefault("bo_nhan", []).append(it["text"])
        for x in sau:                         # chữ nhấn đã thành chữ sau đầu -> bỏ khỏi track chữ nhấn
            if x.get("_it"):
                for t in tracks:
                    if x["_it"] in t.get("items", []):
                        t["items"].remove(x["_it"])
                hau.setdefault("bo_nhan", []).append(x["_it"]["text"])
                ops[:] = [o for o in ops if o.get("target") != x["_it"]["ref"]]
        items_t, items_v = [], []
        for j, x in enumerate(sau):
            ref = f"hd_sd{j}"
            items_t.append({"text": x["chu"], "fontSize": round(x["px"] / PX, 1), "color": "#FFF1D6" if cfg.get("sau_dau_nen", True) else "#FFFFFF", "x": 0.0, "y": _y(x["cy"]),
                            "start": x["a"], "duration": round(x["b"] - x["a"], 3), "ref": ref})
            ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "shadow": True, "shadowColor": "#000000",
                        "shadowAlpha": 0.35, "shadowDistance": 6, "shadowAngle": -90, "shadowSmoothing": 0.6}})
            hau["anim"].append({"text": x["chu"], "a": x["a"], "vao": "zoom-in", "vd": 0.3, "ra": "fade-out", "rd": 0.2})
            hau["font"][x["chu"]] = 800
            for c in tach_nen(ctx["aroll_v"], pieces, x["a"], x["b"], dir_, ref):
                items_v.append({"path": c["path"], "start": c["start"], "duration": c["duration"], "sourceStart": 0,
                                "volume": 0, "ref": f"{ref}_n{c['i']}", **({"scale": zs[c["i"]]} if zs[c["i"]] > 1.001 else {}),
                                **({"y": ctx["zy"][c["i"]]} if ctx.get("zy") and ctx["zy"][c["i"]] else {})})
                hau["chroma"].append({"start": c["start"], "key": c["key"]})
            sfx.append((x["a"], "boom" if j == 0 else "whoosh", 0.2))
            hau["bao"].append(f"sau đầu «{x['chu']}» {x['a']:.1f}s")
        if items_t and cfg.get("sau_dau_nen", True):
            # NỀN SAU ĐẦU: tối nền quanh + quầng sáng ấm sau chữ (lớp ảnh dưới chữ; người tách nền ở trên nên người vẫn sáng)
            # + hiệu ứng cảnh "star" lấp lánh của CapCut.
            nen_sd = []
            for j, x in enumerate(sau):
                f = _nen_sau_dau(P, x["cy"])
                d = round(x["b"] - x["a"], 3)
                r3 = f"hd_sdn{j}"
                nen_sd.append({"path": str(f), "start": x["a"], "duration": d, "volume": 0, "ref": r3})
                ops += [{"op": "keyframe", "target": r3, "property": "alpha", "time": 0, "value": 0.0},
                        {"op": "keyframe", "target": r3, "property": "alpha", "time": 0.25, "value": 1.0},
                        {"op": "keyframe", "target": r3, "property": "alpha", "time": max(0.3, d - 0.2), "value": 1.0},
                        {"op": "keyframe", "target": r3, "property": "alpha", "time": d - 0.02, "value": 0.0}]
                ops.append({"op": "effect", "slug": cfg.get("sau_dau_hieu_ung", "star"), "start": x["a"], "duration": d})
            tracks.append({"type": "video", "name": "Nen sau dau", "items": nen_sd})
        if items_t:
            tracks.append({"type": "text", "name": "Chu sau dau", "items": items_t})
            tracks.append({"type": "video", "name": "Nguoi tach nen", "items": items_v})

    # 3. THẺ ĐỒ HOẠ (dải trên, né chữ sau đầu + chữ nhấn trên)
    if phan["the"]:
        ban = [(x["a"], x["b"]) for x in sau] + an_tren
        the = chon_the(P, cfg, words, nd, broll, fix, ban)
        tt = []
        for j, x in enumerate(the):
            ref = f"hd_th{j}"
            d = round(x["b"] - x["a"], 3)
            if x["kieu"] == "so":
                txt = f"{x['nhan']}\n{x['so']}"
                tt.append(("The do hoa", {"text": txt, "fontSize": round(110 / PX, 1), "color": "#1B1B1B", "x": 0.0,
                                          "y": _y(470), "start": x["a"], "duration": d, "ref": ref}))
                ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "bgColor": "#FFFFFF", "bgAlpha": 0.96,
                            "bgStyle": 1, "bgRoundRadius": 0.35, "bgWidth": 0.16, "bgHeight": 0.14,
                            "shadow": True, "shadowColor": "#000000", "shadowAlpha": 0.25, "shadowDistance": 8, "shadowAngle": -90,
                            "shadowSmoothing": 0.7}})
                n = len(x["nhan"])
                ops.append({"op": "text-ranges", "target": ref, "ranges": [
                    {"start": 0, "end": n, "font_size": round(46 / PX, 1), "font_color": "#6B6B6B"},
                    {"start": n + 1, "end": len(txt), "font_size": round(110 / PX, 1), "font_color": mau}]})
                ops += [{"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0, "value": 0.6},
                        {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0.18, "value": 1.06, "easing": "ease-out"},
                        {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0.3, "value": 1.0, "easing": "ease-in-out"},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0, "value": 0.0},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0.12, "value": 1.0},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": max(0.3, d - 0.22), "value": 1.0},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": d - 0.02, "value": 0.0}]
                hau["font"][txt] = 800
                sfx.append((x["a"], "pop", 0.22))
                hau["bao"].append(f"thẻ số «{x['so']}» {x['a']:.1f}s")
            else:
                muc = x["muc"][:4]
                y0 = 300 + (0 if not x.get("tieu_de") else 90)
                if x.get("tieu_de"):
                    tt.append(("The do hoa", {"text": x["tieu_de"].upper(), "fontSize": round(60 / PX, 1), "color": "#FFFFFF",
                                              "x": 0.0, "y": _y(300), "start": x["a"], "duration": d, "ref": ref + "t"}))
                    hau["font"][x["tieu_de"].upper()] = 800
                for k, (chu, tk) in enumerate(muc):
                    r2 = f"{ref}m{k}"
                    a = round(max(x["a"], tk - 0.08), 3)
                    tt.append((f"The do hoa {k + 2}", {"text": chu, "fontSize": round(58 / PX, 1), "color": "#FFFFFF",
                                                       "x": 0.0, "y": _y(y0 + k * 118), "start": a,
                                                       "duration": round(x["b"] - a, 3), "ref": r2}))
                    ops.append({"op": "text-style", "target": r2, "style": {"alignment": 1, "bgColor": mau, "bgAlpha": 1.0,
                                "bgStyle": 1, "bgRoundRadius": 0.5, "bgWidth": 0.22, "bgHeight": 0.16}})
                    ops += [{"op": "keyframe", "target": r2, "property": "position_x", "time": 0, "value": -0.35},
                            {"op": "keyframe", "target": r2, "property": "position_x", "time": 0.22, "value": 0.0, "easing": "ease-out"},
                            {"op": "keyframe", "target": r2, "property": "alpha", "time": 0, "value": 0.0},
                            {"op": "keyframe", "target": r2, "property": "alpha", "time": 0.14, "value": 1.0}]
                    hau["font"][chu] = 700
                    sfx.append((a, "click" if k else "pop", 0.2))
                hau["bao"].append(f"thẻ danh sách {len(muc)} mục {x['a']:.1f}s")
        for name in dict.fromkeys(n for n, _ in tt):
            tracks.append({"type": "text", "name": name, "items": [i for n, i in tt if n == name]})

    # 5. ĐỒ HOẠ MINH HOẠ: dấu mộc · 2 thẻ hai bên · biển tên thương hiệu
    if phan["do_hoa"]:
        thumb_het = max([i["start"] + i["duration"] for t in tracks if t["type"] == "text" and t["name"].startswith("Thumbnail")
                         for i in t["items"]] or [0.0])
        da_tren = [(x["a"], x["b"]) for x in sau]          # vùng trên đầu: chữ sau đầu, thẻ đồ hoạ
        for t in tracks:
            if t["type"] == "text" and t["name"].startswith("The do hoa"):
                da_tren += [(i["start"], i["start"] + i["duration"]) for i in t["items"]]
        da_giua = []
        nhan_its = [(t, it) for t in tracks if t["type"] == "text" and t["name"].startswith("Nhan nha") for it in t["items"]]

        def _bo_nhan(t_, it_):                            # đồ hoạ thay chữ nhấn cùng chỗ / cùng ý
            t_["items"].remove(it_)
            ops[:] = [o for o in ops if o.get("target") != it_.get("ref")]
            hau.setdefault("bo_nhan", []).append(it_["text"])
        dh = []
        for j, x in enumerate(chon_do_hoa(cfg, words, broll + [{"start": a, "duration": b - a} for a, b in hau["vung_khung"]],
                                          fix, thumb_het + 0.2, person)):
            tren = x["kieu"] == "bien"
            if any(a0 < x["b"] and x["a"] < b0 for a0, b0 in (da_tren if tren else da_giua + an_duoi)):
                print(f"  · bỏ đồ hoạ {x['kieu']} {x['a']:.1f}s: trùng chữ khác")
                continue
            for t_, it_ in list(nhan_its):
                a0, b0 = it_["start"], it_["start"] + it_["duration"]
                if not (a0 < x["b"] and x["a"] < b0):
                    continue
                cung_y = x.get("chu") and _bd(re.sub(r"\W", "", x["chu"])) in _bd(re.sub(r"\W", "", it_["text"]))
                if (tren and it_.get("y", 0) > 0) or cung_y:
                    _bo_nhan(t_, it_)
                    nhan_its.remove((t_, it_))
            d = round(x["b"] - x["a"], 3)
            ref = f"hd_dh{j}"
            if x["kieu"] == "moc":
                che, sx, cy = _dat_moc(x, person)
                goc_q = -9 if sx < 0 else 8
                dh.append(("Do hoa", {"text": x["chu"], "fontSize": round(92 / PX, 1), "color": "#C8102E", "x": sx, "y": _y(cy),
                                      "start": x["a"], "duration": d, "ref": ref}))
                ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "bgColor": "#FFF6F0", "bgAlpha": 0.9,
                            "bgStyle": 1, "bgRoundRadius": 0.12, "bgWidth": 0.12, "bgHeight": 0.1,
                            "borderColor": "#C8102E", "borderWidth": 0.02, "borderAlpha": 1.0}})
                ops += [{"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0, "value": 2.1},
                        {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0.16, "value": 0.93, "easing": "ease-in"},
                        {"op": "keyframe", "target": ref, "property": "uniform_scale", "time": 0.26, "value": 1.0, "easing": "ease-out"},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0, "value": 0.0},
                        {"op": "keyframe", "target": ref, "property": "alpha", "time": 0.08, "value": 1.0},
                        {"op": "keyframe", "target": ref, "property": "rotation", "time": 0, "value": goc_q},
                        {"op": "keyframe", "target": ref, "property": "rotation", "time": max(0.3, d - 0.02), "value": goc_q}]
                hau["font"][x["chu"]] = 800
                hau["anim"].append({"text": x["chu"], "a": x["a"], "vao": None, "ra": "fade-out", "rd": 0.2})
                sfx.append((x["a"] + 0.14, "impact", 0.26))
                hau["bao"].append(f"dấu mộc «{x['chu']}» {x['a']:.1f}s")
            elif x["kieu"] == "hai_ben":
                che, cy = _dat_hai_ben(x, person)
                if che > 0.75:
                    print(f"  · bỏ 2 thẻ hai bên {x['a']:.1f}s: người che {che:.0%}")
                    continue
                for k, (chu, tk) in enumerate(x["muc"]):
                    r2 = f"{ref}m{k}"
                    sx = -0.52 if k == 0 else 0.52
                    a = round(max(x["a"], tk), 3)
                    txt = "• " + chu
                    dh.append((f"Do hoa {k + 2}", {"text": txt, "fontSize": round(46 / PX, 1), "color": "#FFFFFF", "x": sx,
                                                   "y": _y(cy), "start": a,
                                                   "duration": round(x["b"] - a, 3), "ref": r2}))
                    ops.append({"op": "text-style", "target": r2, "style": {"alignment": 1, "bgColor": mau, "bgAlpha": 0.95,
                                "bgStyle": 1, "bgRoundRadius": 0.5, "bgWidth": 0.2, "bgHeight": 0.18,
                                "shadow": True, "shadowColor": "#000000", "shadowAlpha": 0.35, "shadowDistance": 9,
                                "shadowAngle": -90, "shadowSmoothing": 0.95}})
                    goc = -3.0 if k == 0 else 3.0          # thẻ nghiêng nhẹ, lắc rồi đứng (kiểu thẻ dán)
                    ops += [{"op": "keyframe", "target": r2, "property": "rotation", "time": 0, "value": goc * 3},
                            {"op": "keyframe", "target": r2, "property": "rotation", "time": 0.24, "value": -goc * 0.6,
                             "easing": "ease-out"},
                            {"op": "keyframe", "target": r2, "property": "rotation", "time": 0.4, "value": goc, "easing": "ease-in-out"}]
                    ops += [{"op": "keyframe", "target": r2, "property": "position_x", "time": 0, "value": sx * 1.9},
                            {"op": "keyframe", "target": r2, "property": "position_x", "time": 0.24, "value": sx, "easing": "ease-out"},
                            {"op": "keyframe", "target": r2, "property": "alpha", "time": 0, "value": 0.0},
                            {"op": "keyframe", "target": r2, "property": "alpha", "time": 0.12, "value": 1.0}]
                    hau["font"][txt] = 700
                    sfx.append((a, "pop", 0.2))
                hau["bao"].append(f"2 thẻ hai bên «{x['muc'][0][0]} / {x['muc'][1][0]}» {x['a']:.1f}s")
            else:
                dd = _dinh_dau(person, x["a"], x["b"])
                cy = min(470, (dd if dd is not None else 600) - 110)
                sx, px_ = 0.0, 84
                if cy < 300:                    # đầu cao sát mép trên -> biển nhỏ đặt cạnh đầu, chỗ ít bị người che
                    px_, cy = 60, (dd if dd is not None else 400) + 70
                    w2 = int(len(x["chu"]) * px_ * 0.42) + 40
                    lua = min((_che(person, x["a"], x["b"], int(W / 2 + v * W / 2) - w2, cy - 50, int(W / 2 + v * W / 2) + w2,
                                    cy + 50), v) for v in (-0.5, 0.5))
                    if lua[0] > 0.25:
                        print(f"  · bỏ biển tên {x['a']:.1f}s: người che {lua[0]:.0%}")
                        continue
                    sx = lua[1]
                dh.append(("Do hoa", {"text": x["chu"], "fontSize": round(px_ / PX, 1), "color": "#FFE7B0", "x": sx, "y": _y(cy),
                                      "start": x["a"], "duration": d, "ref": ref}))
                ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "bgColor": "#121212", "bgAlpha": 0.9,
                            "bgStyle": 1, "bgRoundRadius": 0.18, "bgWidth": 0.16, "bgHeight": 0.16,
                            "shadow": True, "shadowColor": "#FFB547", "shadowAlpha": 0.75, "shadowDistance": 0,
                            "shadowAngle": -90, "shadowSmoothing": 1.0}})
                for tt_, v in ((0, 0.0), (0.05, 1.0), (0.11, 0.2), (0.18, 1.0), (0.26, 0.45), (0.32, 1.0),
                               (max(0.4, d - 0.2), 1.0), (d - 0.02, 0.0)):
                    ops.append({"op": "keyframe", "target": ref, "property": "alpha", "time": tt_, "value": v})
                hau["font"][x["chu"]] = 800
                if not any(z["chu"] == x["chu"] for z in sau):   # cùng chữ với chữ sau đầu -> không giãn (giãn theo nội dung)
                    hau["gian_chu"][x["chu"]] = 0.25
                sfx.append((x["a"], "ding", 0.22))
                hau["bao"].append(f"biển tên «{x['chu']}» {x['a']:.1f}s")
            (da_tren if tren else da_giua).append((x["a"], x["b"]))
        for name in dict.fromkeys(n for n, _ in dh):
            tracks.append({"type": "text", "name": name, "items": [i for n, i in dh if n == name]})

    # 2. PHỤ ĐỀ ĐỘNG Ở NGỰC
    if phan["phu_de"]:
        y_px = int(H / 2 - float(cfg.get("phu_de_y", -0.26)) * H / 2)
        nh = phu_de(P, cfg, words, fix, mau, y_px, [])
        khac = []                              # dải dọc các chữ khác: (a, b, y_tren, y_duoi)
        for t in tracks:
            if t["type"] != "text" or t["name"] in ("Nhan quang cao",):
                continue
            for it in t["items"]:
                pxs = it["fontSize"] * PX
                n = it["text"].count("\n") + 1
                cy = H / 2 - it.get("y", 0) * H / 2
                khac.append((it["start"], it["start"] + it["duration"], cy - n * pxs * 0.7 - 20, cy + n * pxs * 0.7 + 20))
        ban_do = _ban_do_roi(P, person)
        its = []
        vy_truoc = y_px
        for j, x in enumerate(nh):
            ref = f"hd_pd{j}"
            hc = (x["text"].count("\n") + 1) * PD_PX * 0.7
            best = None
            trong_khung = any(a0 - 0.05 < x["b"] and x["a"] < b0 + 0.05 for a0, b0 in hau["vung_khung"])
            ds_cand = (1470,) if trong_khung else (y_px, y_px + 200, y_px - 220, y_px + 300, y_px - 400, 1480)
            for cand in ds_cand:
                if any(a0 < x["b"] and x["a"] < b0 and t0 < cand + hc and cand - hc < t1 for a0, b0, t0, t1 in khac):
                    continue
                if cand - hc < 230 or cand + hc > 1560:
                    continue
                d = 0.0 if trong_khung else (_diem_vung(ban_do, x["a"], x["b"], cand - hc, cand + hc)
                                             + (0.3 if cand != y_px else 0) + (0.05 if cand != vy_truoc else 0))
                if best is None or d < best[0]:
                    best = (d, cand)
            if best is None:
                continue
            vy = vy_truoc = best[1]
            its.append({"text": x["text"], "fontSize": round(PD_PX / PX, 1), "color": "#FFFFFF", "x": 0.0, "y": _y(vy),
                        "start": x["a"], "duration": round(x["b"] - x["a"], 3), "ref": ref})
            ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "borderColor": "#000000", "borderWidth": 0.07,
                        "borderAlpha": 0.85, "shadow": True, "shadowColor": "#000000", "shadowAlpha": 0.4, "shadowDistance": 4,
                        "shadowAngle": -90, "shadowSmoothing": 0.5}})
            if x["nhan"]:
                # CHỮ NGHIÊNG CÓ CHÂN: cứ 2 nhóm có từ nhấn thì 1 nhóm đổi từ nhấn sang font có chân nghiêng (Playfair Display, OFL)
                nghieng = phan["chu_nghieng"] and len(hau["serif"]) * 2 <= sum(1 for y_ in its if y_.get("_nhan"))
                ops.append({"op": "text-ranges", "target": ref, "ranges": [
                    {"start": x["nhan"][0], "end": x["nhan"][1], "font_color": mau,
                     "font_size": round((PD_PX + 24 if nghieng else PD_PX + 12) / PX, 1)}]})
                if nghieng:
                    hau["serif"].append({"text": x["text"], "a": x["a"], "range": list(x["nhan"])})
                its[-1]["_nhan"] = True
            ds_an = ANIM_NHAN_PD if x["nhan"] else ANIM_PHU_DE
            vao = ds_an[j % len(ds_an)]
            if hau["anim"] and hau["anim"][-1].get("vao") == vao:
                vao = ds_an[(j + 1) % len(ds_an)]
            hau["anim"].append({"text": x["text"], "a": x["a"], "vao": vao, "vd": 0.18 if vao != "typewriter" else 0.35})
            hau["font"][x["text"]] = 700
        for y_ in its:
            y_.pop("_nhan", None)
        if its:
            tracks.append({"type": "text", "name": "Phu de dong", "items": its})
            hau["bao"].append(f"phụ đề {len(its)} nhóm")

    # 8. CHUYỂN CẢNH Ở VẾT CẮT NGƯỜI NÓI (11/12): ~1 lần / 6s, chỉ ở chỗ hết câu (không giữa câu), không khi cảnh trám che.
    #    Xoay vòng 3 kiểu tự làm: "đẩy" (phóng 1.14→1 nhanh + whoosh), "lia" (trượt ngang + whip), "mờ" (chuyển cảnh mờ CapCut).
    if phan.get("chuyen_canh", True) and cfg.get("chuyen_canh") is not False:
        main = next((t for t in tracks if t["name"] == "Hinh chinh"), None)
        if main:
            its_m = sorted(main["items"], key=lambda x: x["start"])
            co = [o["target"] for o in ops if o.get("op") == "transition"]
            moc = [x["start"] for x in its_m if x["ref"] in co] + [b["start"] for b in broll] + \
                  [b["start"] + b["duration"] for b in broll]
            het_cau = [w["te"] for w in words if re.search(r"[.?!…]$", w["w"])]
            kieu = ["day", "lia", "mo"]
            n = 0
            for x, y in zip(its_m, its_m[1:]):
                if n >= max(2, int(total / 8)):
                    break
                t = y["start"]
                if not y["ref"].startswith("a") or x["ref"] in co or x["duration"] < 1.2 or y["duration"] < 1.2 or t > total - 1.0:
                    continue
                if _trong_canh_tram(broll, t - 0.15, t + 0.15) or any(abs(t - u) < 1.5 for u in moc):
                    continue
                gan = [w for w in words if abs(w["ts"] - t) < 0.4]
                if not any(abs(h - t) < 0.7 for h in het_cau) and not (gan and gan[0]["w"][:1].isupper()):
                    continue                                    # giữa câu -> cắt thẳng
                k = kieu[n % 3]
                sc = float(y.get("scale") or 1.0)
                if k == "day":
                    ops += [{"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": 0, "value": round(sc * 1.14, 3)},
                            {"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": 0.22, "value": sc,
                             "easing": "ease-out"}]
                    sfx.append((t - 0.05, "whoosh", 0.2))
                elif k == "lia":
                    ops += [{"op": "keyframe", "target": y["ref"], "property": "position_x", "time": 0, "value": 0.14},
                            {"op": "keyframe", "target": y["ref"], "property": "position_x", "time": 0.18, "value": 0.0,
                             "easing": "ease-out"},
                            {"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": 0, "value": round(sc * 1.06, 3)},
                            {"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": 0.18, "value": sc,
                             "easing": "ease-out"}]
                    sfx.append((t - 0.05, "whip", 0.2))
                else:
                    ops.append({"op": "transition", "target": x["ref"], "slug": "blur",
                                "duration": round(min(0.3, x["duration"] / 4, y["duration"] / 4), 3)})
                    sfx.append((t - 0.1, "swish", 0.18))
                moc.append(t)
                n += 1
                hau["bao"].append(f"chuyển cảnh {k} {t:.1f}s")
            # RỜI CẢNH TRÁM về người nói: cú đẩy / lia trên đoạn người nói ngay lúc lộ ra (giống cú cắt có lực)
            bs = sorted(broll, key=lambda b: b["start"])
            for j, b in enumerate(bs):
                e = b["start"] + b["duration"]
                if b["ref"] in co or b["ref"] in co_ra or b["ref"] in hau["chia"] or e > total - 1.0:
                    continue
                if j + 1 < len(bs) and bs[j + 1]["start"] - e < 0.6:
                    continue                                     # cảnh trám nối cảnh trám
                y = next((x for x in its_m if x["start"] - 0.1 <= e < x["start"] + x["duration"] - 0.5), None)
                if not y or y["ref"] in [o["target"] for o in ops if o.get("op") == "keyframe"]:
                    continue
                tr_ = round(max(0.0, e - y["start"]), 3)
                sc = float(y.get("scale") or 1.0)
                k = "day" if n % 2 == 0 else "lia"
                if k == "day":
                    ops += [{"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": tr_, "value": round(sc * 1.12, 3)},
                            {"op": "keyframe", "target": y["ref"], "property": "uniform_scale", "time": tr_ + 0.22, "value": sc,
                             "easing": "ease-out"}]
                    sfx.append((e - 0.05, "whoosh", 0.18))
                else:
                    ops += [{"op": "keyframe", "target": y["ref"], "property": "position_x", "time": tr_, "value": -0.12},
                            {"op": "keyframe", "target": y["ref"], "property": "position_x", "time": tr_ + 0.18, "value": 0.0,
                             "easing": "ease-out"}]
                    sfx.append((e - 0.05, "whip", 0.18))
                n += 1
                hau["bao"].append(f"rời cảnh trám {k} {e:.1f}s")

    # 10. ĐOẠN KẾT: thẻ kêu gọi nhịp đập (viên màu thương hiệu + mũi tên, phóng nhẹ lặp lại) đúng lúc nói câu kêu gọi
    if phan.get("ket", True):
        s_, st_ = _chuoi(words)
        nut = " ".join(i.get("text", "") for t in tracks if t["name"] in ("Gio hang", "Chu sau dau") for i in t["items"]).upper()
        best = None
        for pat, chu in ((r"\bnhan tin\b", "NHẮN TIN NGAY"), (r"\binbox\b", "INBOX NGAY"), (r"\b(gio|do|ro|gio) hang\b", "BẤM GIỎ HÀNG"), (r"\bchot don\b", "CHỐT ĐƠN NGAY"),
                         (r"\bdat hang\b", "ĐẶT HÀNG NGAY"), (r"\bgoi (ngay|cho)\b", "GỌI NGAY"), (r"\bghe (ngay )?cua hang\b", "GHÉ CỬA HÀNG")):
            for m in re.finditer(pat, s_):
                k = _k(st_, m.start())
                ta = words[k]["ts"] - 0.05
                if ta < total * 0.6 or _bd(chu) in _bd(nut) or _trong_canh_tram(broll, ta, ta + 1.2):
                    continue
                if best is None or ta > best[0]:
                    best = (ta, chu)
        if best:
            ta, chu = best
            tb = min(total, max(ta + 2.2, _het_cau(words, ta) + 0.6))
            che_l = _che(person, ta, tb, 40, 1040, 520, 1160)
            che_r = _che(person, ta, tb, 560, 1040, 1040, 1160)
            sx = -0.42 if che_l <= che_r else 0.42
            txt = chu + "  →"
            ref = "hd_ket"
            d = round(tb - ta, 3)
            tracks.append({"type": "text", "name": "The ket", "items": [{"text": txt, "fontSize": round(50 / PX, 1),
                           "color": "#FFFFFF", "x": sx, "y": _y(1100), "start": round(ta, 3), "duration": d, "ref": ref}]})
            ops.append({"op": "text-style", "target": ref, "style": {"alignment": 1, "bgColor": mau, "bgAlpha": 1.0, "bgStyle": 1,
                        "bgRoundRadius": 0.5, "bgWidth": 0.22, "bgHeight": 0.2, "shadow": True, "shadowColor": "#000000",
                        "shadowAlpha": 0.35, "shadowDistance": 6, "shadowAngle": -90, "shadowSmoothing": 0.6}})
            ops.append({"op": "keyframe", "target": ref, "property": "rotation", "time": 0, "value": -2.0})
            kf = [(0, 0.5), (0.2, 1.08), (0.3, 1.0)]
            t_ = 0.9
            while t_ + 0.5 < d:
                kf += [(t_, 1.0), (t_ + 0.18, 1.07), (t_ + 0.4, 1.0)]
                t_ += 0.9
            ops += [{"op": "keyframe", "target": ref, "property": "uniform_scale", "time": round(a_, 3), "value": v,
                     "easing": "ease-in-out"} for a_, v in kf]
            ops += [{"op": "keyframe", "target": ref, "property": "alpha", "time": 0, "value": 0.0},
                    {"op": "keyframe", "target": ref, "property": "alpha", "time": 0.12, "value": 1.0}]
            hau["font"][txt] = 800
            sfx.append((ta, "ding", 0.22))
            hau["bao"].append(f"thẻ kêu gọi «{chu}» {ta:.1f}s")

    # 9. DÀN CẢNH: đo nhịp hình (mỗi 2–4s nên có 1 thay đổi: cảnh trám / khung / đồ hoạ / chữ nhấn / chữ sau đầu). Khoảng
    #    người nói trơn >= 3.5s -> máy quay đẩy chậm (1 -> 1.08) trên đoạn người nói đó để hình không đứng.
    ev = []
    for t in tracks:
        n_ = t["name"]
        if n_ in ("Canh tram", "Chu sau dau", "Nen khung tram") or n_.startswith(("Do hoa", "The do hoa", "Nhan nha")):
            ev += [(i["start"], i["start"] + i["duration"]) for i in t["items"]]
    ev.sort()
    main = next((t for t in tracks if t["name"] == "Hinh chinh"), None)
    da_kf = {o["target"] for o in ops if o.get("op") == "keyframe"}
    t0, trong = 0.0, []
    for a0, b0 in ev + [(total, total)]:
        if a0 - t0 >= 3.5:
            trong.append((t0, a0))
        t0 = max(t0, b0)
    nday = 0
    for g0, g1 in trong:
        for x in (main or {}).get("items", []):
            lo, hi = max(g0, x["start"]), min(g1, x["start"] + x["duration"])
            if hi - lo >= 2.0 and x["ref"] not in da_kf:
                sc = float(x.get("scale") or 1.0)
                ops += [{"op": "keyframe", "target": x["ref"], "property": "uniform_scale", "time": round(lo - x["start"], 3),
                         "value": sc},
                        {"op": "keyframe", "target": x["ref"], "property": "uniform_scale", "time": round(hi - x["start"], 3),
                         "value": round(sc * 1.08, 3), "easing": "ease-in-out"}]
                da_kf.add(x["ref"])
                nday += 1
    phu = sum(min(b0, total) - max(a0, 0) for a0, b0 in _gop(ev)) / max(total, 1)
    hau["bao"].append(f"dàn cảnh: {phu:.0%} thời lượng có điểm nhấn, {len(trong)} khoảng trơn >= 3.5s"
                      + (f" ({nday} đoạn đẩy máy chậm)" if nday else ""))

    # tiếng đi kèm
    if sfx:
        its = []
        last = -9
        for t, n, vol in sorted(sfx):
            f = ctx["sfx"](n)
            if not Path(f).exists() or t - last < 0.3:
                continue
            last = t
            its.append({"path": str(f), "start": round(max(0, t - 0.03), 3), "duration": round(min(_wav_dur(f), total - t), 3),
                        "volume": vol, "ref": f"hd_sfx{len(its)}"})
        if its:
            tracks.append({"type": "audio", "name": "SFX dong", "items": its})
    return hau


# ------------------------------------------------------------------ sau compile
def sau_compile(draft_path, hau, P):
    if not hau:
        return
    dp = str(draft_path)
    sh = os.name == "nt"
    dc = json.loads((Path(dp) / "draft_content.json").read_text(encoding="utf-8"))
    vseg = [(sg["id"], sg["target_timerange"]["start"] / 1e6) for tr in dc["tracks"]
            if tr["type"] == "video" and tr.get("name") == "Nguoi tach nen" for sg in tr["segments"]]
    mat = {t["id"]: json.loads(t["content"]).get("text", "") for t in dc["materials"].get("texts", [])}
    tseg = [(sg["id"], mat.get(sg["material_id"], ""), sg["target_timerange"]["start"] / 1e6)
            for tr in dc["tracks"] if tr["type"] == "text" for sg in tr["segments"]]
    nk = 0
    for c in hau["chroma"]:
        hit = [sid for sid, st in vseg if abs(st - c["start"]) < 0.05]
        if hit:
            r = subprocess.run(["capcut", "chroma", dp, hit[0], "--color", c["key"], "--intensity", "0.55"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", shell=sh)
            nk += r.returncode == 0
            if r.returncode:
                print("  ! khoá màu lỗi:", (r.stdout + r.stderr)[-200:])
    na = 0
    for a in hau["anim"]:
        hit = [sid for sid, tx, st in tseg if tx == a["text"] and abs(st - a["a"]) < 0.05]
        if not hit:
            continue
        cmd = ["capcut", "text-anim", dp, hit[0]]
        if a.get("vao"):
            cmd += ["--intro", a["vao"], "--intro-duration", f"{a['vd']:.2f}"]
        if a.get("ra"):
            cmd += ["--outro", a["ra"], "--outro-duration", f"{a['rd']:.2f}"]
        na += subprocess.run(cmd, capture_output=True, shell=sh).returncode == 0
    # mặt nạ bo góc: thẻ cảnh trám + người nói thu nhỏ
    nm = 0
    dc = json.loads((Path(dp) / "draft_content.json").read_text(encoding="utf-8"))
    for ten, ds in (("Canh tram", hau.get("khung_tram", [])), ("Nguoi khung tram", hau.get("khung_nho", []))):
        segs = [(sg["id"], sg["target_timerange"]["start"] / 1e6) for tr in dc["tracks"]
                if tr["type"] == "video" and tr.get("name") == ten for sg in tr["segments"]]
        for st in ds:
            hit = [sid for sid, s0 in segs if abs(s0 - st) < 0.05]
            if hit:
                r = subprocess.run(["capcut", "mask", dp, hit[0], "rectangle", "--size", "1", "--rect-width", "1",
                                    "--round-corner", "14" if ten == "Canh tram" else "22", "--feather", "0"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", shell=sh)
                nm += r.returncode == 0
                if r.returncode:
                    print("  ! mặt nạ khung lỗi:", (r.stdout + r.stderr)[-200:])
    # font Be Vietnam Pro theo độ đậm (chỉ chữ của gói này) + từ nhấn có chân nghiêng + giãn chữ biển tên
    import chu as tc
    serif = {x["text"]: x["range"] for x in hau.get("serif", [])}
    fserif = None
    if serif:
        src = Path(__file__).resolve().parent.parent / "fonts" / "google" / "co-chan" / "playfair-display-700.ttf"
        fserif = Path(P) / "font" / "PlayfairDisplay-700.ttf"
        if src.exists() and not fserif.exists():
            import shutil
            fserif.parent.mkdir(exist_ok=True)
            shutil.copy2(src, fserif)
        if not fserif.exists():
            fserif = None
    nf = 0
    fonts = {w: tc.project_font(P, w) for w in set(hau["font"].values())}
    for f in Path(dp).rglob("*"):
        if f.name not in ("draft_content.json", "template-2.tmp", "draft_info.json") or ".capcut-cli-history" in f.parts:
            continue
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        doi = False
        for t in j.get("materials", {}).get("texts", []):
            try:
                c = json.loads(t["content"])
            except Exception:
                continue
            w = hau["font"].get(c.get("text", ""))
            fp = fonts.get(w)
            if not fp:
                continue
            ten = tc.FONT_TEN.get(w, "Be Vietnam Pro Bold")
            t.update(font_path=Path(fp).as_posix(), font_resource_id="", font_source_platform=0, font_title=ten,
                     font_name=ten, font_id="", line_max_width=1.0)
            rg = serif.get(c.get("text", ""))
            for s in c.get("styles", []):
                s["font"] = {"path": Path(fp).as_posix(), "id": ""}
                s["useLetterColor"] = True
                if fserif and rg and list(s.get("range", [])) == list(rg):
                    s["font"] = {"path": fserif.as_posix(), "id": ""}
                    s["italic"] = True
            if c.get("text", "") in hau.get("gian_chu", {}):
                t["letter_spacing"] = hau["gian_chu"][c["text"]]
            t["content"] = json.dumps(c, ensure_ascii=False)
            doi = True
            nf += 1
        if doi:
            f.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    print(f"Hiệu ứng động: {'; '.join(hau['bao']) or 'không có'} · khoá màu {nk}/{len(hau['chroma'])} · hoạt ảnh chữ "
          f"{na}/{len(hau['anim'])} · bo góc khung {nm}/{len(hau.get('khung_tram', [])) + len(hau.get('khung_nho', []))}"
          f" · chữ nghiêng {len(serif)}")
