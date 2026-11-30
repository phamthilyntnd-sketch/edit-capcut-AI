"""CÔNG THỨC DỰNG (19/11/2026) — tự chỉnh cách dựng theo NGÀNH x LOẠI VIDEO x SẢN PHẨM x YÊU CẦU bằng lời.

Dữ liệu: kho/cong-thuc.json (16 ngành, 10 loại video, từ điển yêu cầu). dung.py gọi ap() ngay khi đọc cau-hinh.json.
Thứ tự ưu tiên: cau-hinh.json (khoá đã ghi) > "yeu_cau" > hồ sơ thương hiệu (khoá ghi trong file hồ sơ) > loại video > ngành.
Chỉ ĐIỀN khoá còn trống — không bao giờ ghi đè khoá người dùng / AI đã ghi trong cau-hinh.json.

Trong cau-hinh.json:
  "nganh": "am-thuc"                (không ghi -> theo hồ sơ thương hiệu, rồi tự đoán theo lời nói / kịch bản)
  "loai_video": "khuyen_mai"        (không ghi -> tự đoán; mặc định review)
  "yeu_cau": "sôi động hơn, ít chữ"  (lời thường của người dùng)
  "da_dang": "cao"                  -> thap | thuong | cao: xoay vòng nhiều kiểu tiếng / chuyển cảnh hơn, thêm mặt nạ
  "mat_na": false                   -> tắt mặt nạ cảnh trám (hoặc "mat_na_toi_da": 0)
  "bo_chu": "kho_team"              -> chữ nhấn tự lấy kiểu trong kho chữ team theo VAI (hook, giá, tên SP, CTA…), đổi sang màu
                                       thương hiệu đang dựng
Ghi báo cáo: projects/<du-an>/cong-thuc.md (đã áp gì, vì sao; gợi ý chữ theo sản phẩm; khung video).

Chạy:  cong_thuc.py ds                  -> các ngành / loại video / từ khoá yêu cầu
       cong_thuc.py xem <du-an>         -> xem trước công thức sẽ áp cho dự án (không dựng)
"""
import json, re, sys, unicodedata
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
CT = SK / "kho" / "cong-thuc.json"
NUM = {"chu_moi_phut", "chuyen_toi_da", "hieu_ung_toi_da", "mat_na_toi_da", "punch", "sfx_db", "cho_giua_cau", "tram_min", "chuyen_cach", "tram_chia"}
NUM_THUC = {"punch", "sfx_db", "cho_giua_cau", "tram_min", "chuyen_cach", "tram_chia"}
KNOB = NUM | {"phong_cach", "bo_chu", "nhip", "hoat_anh_tram", "hoi_thoai", "da_dang", "mat_na_kieu"}
# giới hạn an toàn (cộng dồn ngành + loại + yêu cầu không vượt): tiếng nhấn nghe rõ mà không át giọng, ít hiệu ứng (góp ý 17/11)
GIOI_HAN = {"sfx_db": (-6, 4), "punch": (1.0, 1.12), "chuyen_toi_da": (0, 5), "hieu_ung_toi_da": (0, 3), "mat_na_toi_da": (0, 2),
            "cho_giua_cau": (0.12, 0.26), "tram_chia": (5, 14), "tram_min": (2.5, 6), "chu_moi_phut": (5, 22)}
BIDANH = {"thuc-pham": "am-thuc", "do-an": "am-thuc", "spa": "spa-tham-my", "tpcn": "thuc-pham-chuc-nang",
          "o-to-xe-may": "xe", "noi-that": "bat-dong-san", "cafe": "do-uong", "cong-nghe-saas": "cong-nghe",
          "dien-tu": "cong-nghe", "thuong-mai": "gia-dung", "tiktok-shop": "gia-dung",
          # 40 ngành của gói TechPro Text & Motion V2 -> ngành gần nhất có bộ chữ (30/11/2026)
          "nuoc-hoa": "my-pham", "cham-soc-ca-nhan": "my-pham", "vat-lieu-xay-dung": "dich-vu", "sach": "giao-duc",
          "the-thao": "thoi-trang", "giai-tri": "do-uong", "thuong-hieu": "my-pham", "pet-care": "me-va-be",
          "thu-cung": "me-va-be", "automotive": "xe", "finance": "tai-chinh", "insurance": "tai-chinh",
          "bao-hiem": "tai-chinh", "real-estate": "bat-dong-san", "healthcare": "thuc-pham-chuc-nang",
          "y-te": "thuc-pham-chuc-nang", "fitness": "thoi-trang", "gym": "thoi-trang", "gaming": "cong-nghe",
          "books": "giao-duc", "stationery": "gia-dung", "van-phong-pham": "gia-dung", "jewelry": "trang-suc",
          "home-cleaning": "dich-vu", "gardening": "gia-dung", "outdoor": "du-lich", "restaurants": "am-thuc",
          "hotels": "du-lich", "khach-san": "du-lich", "travel-services": "du-lich", "b2b-saas": "cong-nghe",
          "recruitment": "giao-duc", "tuyen-dung": "giao-duc", "events": "dich-vu", "su-kien": "dich-vu"}


# BỘ KIỂU KHO (người dùng 19/11: "nhiều kiểu đẹp mà toàn dùng 1 kiểu"): mỗi bộ = các kiểu cùng 1 dự án team đã edit thật
# (cùng font / viền / bóng -> đồng bộ trong video). Mỗi video chọn 1 bộ (đổi giữa các video), trong video xoay vòng kiểu
# của từng vai để 2 chữ liền nhau không giống hệt. Vai thiếu trong bộ -> bảng vai mặc định / ngành. Bộ "it_dung" (ít kiểu,
# ý chính chỉ 1 kiểu -> lặp) không tự chọn, chỉ dùng khi cau-hinh ghi "bo_kho".
BO_KHO = {
    "dam_vien_den": {"ten": "Montserrat đậm viền đen + bóng, 2 màu (kiểu Anlene)",
                     "hook": ["H05", "T01"], "y": ["T01", "T06", "T18"], "tu_khoa": ["K01"], "gia": ["K01"],
                     "danh_sach": ["T06"], "ten_sp": ["N03"], "cta": ["N05"], "uu_dai": ["N03"], "mo_ta": ["T06"]},
    "hai_mau_nau": {"ten": "Montserrat đậm 2 màu viền nâu + bóng (kiểu video giày)",
                    "hook": ["T02"], "y": ["T11", "T14", "T02"], "tu_khoa": ["T16", "K01"], "gia": ["K01"],
                    "danh_sach": ["T11"], "ten_sp": ["N15"], "cta": ["N08"], "uu_dai": ["N19"], "mo_ta": ["T14"]},
    "do_trang": {"ten": "Chữ đậm 2 màu đỏ / trắng viền đen (kiểu app dịch vụ)",
                 "hook": ["H03", "H02"], "y": ["T07", "H03"], "tu_khoa": ["K02", "H02"], "gia": ["K01"],
                 "danh_sach": ["T07"], "ten_sp": ["N02"], "cta": ["N06", "N07"], "uu_dai": ["N10"], "mo_ta": ["M05", "M07"]},
    "trang_vien_mau": {"ten": "Chữ đen / màu trên viền trắng + bóng (kiểu Sim)", "it_dung": True,
                       "hook": ["T05"], "y": ["T05"], "tu_khoa": ["K01"], "gia": ["K01"], "danh_sach": ["T05"],
                       "ten_sp": ["N04"], "cta": ["N04"], "uu_dai": ["N04"], "mo_ta": ["M13", "M17"]},
    "neon_nghieng": {"ten": "Chữ nghiêng đậm neon viền tối (kiểu quán / booking)", "chi_nganh": ["am-thuc", "do-uong", "du-lich"],
                     "hook": ["K01", "T09"], "y": ["T09", "T12", "T13"], "tu_khoa": ["K01", "K02", "K03"], "gia": ["K01"],
                     "danh_sach": ["T04"], "ten_sp": ["K03"], "cta": ["M14"], "uu_dai": ["K02"], "mo_ta": ["M14", "M19"]},
    "pastel_vien_kem": {"ten": "Chữ đậm màu dịu viền kem (kiểu Noé)", "it_dung": True,
                        "hook": ["H01"], "y": ["T03", "T08"], "tu_khoa": ["T03"], "gia": ["K01"], "danh_sach": ["T08"],
                        "ten_sp": ["N01"], "cta": ["N12"], "uu_dai": ["N13"], "mo_ta": ["M18"]},
}


# BỘ "tiktok" (mặc định, 20/11/2026 — người dùng: "sưu tầm nhiều kiểu đẹp mà lúc edit không dùng"): kiểu chữ theo VAI lấy từ
# 25 kiểu dựng từ kho 1.035 mẫu TikTok (kho/kieu-tiktok.json, mã TTxx); trong mỗi vai, nhóm nào NGÀNH ĐÓ dùng nhiều nhất
# (đếm trong kho/mau-chu-tiktok.json) thì chọn trước. Mỗi vai lấy 1 nhóm (ý chính 2 nhóm xoay vòng) -> tối đa ~4 họ font / video.
VAI_NHOM = {"hook": [14, 7, 21, 16, 6, 4, 17, 8, 12, 5], "y": [25, 2, 8, 7, 12, 22, 21],
            "tu_khoa": [7, 9, 8, 17, 22, 12], "gia": [9, 17], "uu_dai": [17, 9, 10], "ten_sp": [10, 15, 4, 6, 5, 12],
            "cta": [10, 2, 13], "danh_sach": [11, 18, 2], "mo_ta": [1, 25, 2, 18]}
NGANH_THEM = {"cong-nghe": {"hook": "TT26", "ten_sp": "TT26"}, "xe": {"hook": "TT26", "ten_sp": "TT26"}}


def bo_tiktok(ng):
    """{vai: [mã TTxx]} cho ngành ng theo số mẫu thật trong kho TikTok."""
    import mau_chu
    try:
        _, dem, _ = mau_chu.thong_ke(ng) if ng else (None, {}, None)
    except Exception:
        dem = {}
    dem = {int(k): v for k, v in dict(dem).items()}
    tt = json.loads((SK / "kho" / "kieu-tiktok.json").read_text(encoding="utf-8"))["kieu"]
    co = {v["nhom"]: k for k, v in tt.items() if v.get("nhom")}
    out = {}
    for vai, ds in VAI_NHOM.items():
        ds = [g for g in ds if g in co]
        xep = sorted(ds, key=lambda g: (-dem.get(g, 0), ds.index(g)))
        out[vai] = [co[g] for g in xep[:2 if vai == "y" else 1]]
    for vai, ma in NGANH_THEM.get(ng, {}).items():
        out[vai] = [ma]
    # ý chính / mô tả không trùng kiểu câu mở đầu (đỡ lặp, đỡ quá nhiều chữ viết tay)
    for vai in ("y", "mo_ta"):
        con = [m for m in out[vai] if m not in out["hook"]]
        if not con:
            con = [co[g] for g in VAI_NHOM[vai] if g in co and co[g] not in out["hook"]][:1]
        out[vai] = con
    return out


VAI_TT = ("hook", "y", "tu_khoa", "gia", "uu_dai", "ten_sp", "cta", "danh_sach", "mo_ta")


# nhóm tính chất của từng phong cách (theo khoá trong bo-chu-nganh.json) -> loại câu nói làm nó hợp hơn
PC_NHOM = {
    "ban": ({"uu_dai", "khuyen_mai", "ban_nong", "ban_hang", "hook_gia", "con_so", "ngon_dam"}, {"gia": 3, "uu_dai": 3, "cta": 1}),
    "review": ({"review", "review_quan", "so_sanh", "hoi_dap", "meo_nha", "truoc_sau", "ket_qua", "top_list", "the_hoc",
                "me_chia_se"}, {"cau_hoi": 2, "van_de": 2, "so_sanh": 2, "huong_dan": 2, "danh_sach": 2, "cam_nhan": 1}),
    "chuyen": ({"chuyen_gia", "thong_tin", "ky_thuat", "tin_cay", "an_tam", "chuyen_nghiep", "hud", "series"},
               {"chi_tiet": 2, "thong_so": 3, "huong_dan": 1, "dich_vu": 2}),
    "sang": ({"sang", "luxury", "toi_gian", "cao_cap", "thu_gian", "chill", "nhat_ky", "diem_den", "qua_tang", "cau_chuyen",
              "ra_mat", "gon_gang"}, {"thuong_hieu": 3, "loi_ich": 1, "cam_nhan": 1}),
    "vui": ({"genz", "lap_lanh", "phoi_do", "quan_xinh", "tre_trung", "de_thuong", "street", "manh_me"},
            {"cam_nhan": 2, "loi_ich": 1}),
}


def nhom_phong_cach(k):
    """khoá phong cách (bo-chu-nganh.json) -> nhóm tính chất: ban | review | chuyen | sang | vui."""
    for g, (ks, _) in PC_NHOM.items():
        if k in ks:
            return g
    return "review"


def phong_cach_chu(ng, cfg=None, P=None, nd=None, TH=None):
    """PHONG CÁCH CHỮ THEO NGÀNH (kho/bo-chu-nganh.json, 30/11): mỗi ngành 3 phong cách, mỗi video 1 phong cách.
    Thứ tự: cau-hinh "phong_cach_chu" > hồ sơ thương hiệu "phong_cach_chu" (giữ 1 giọng cho 1 khách) > chấm điểm theo NỘI
    DUNG video (noi-dung: nhiều giá / ưu đãi -> bán hàng; nhiều câu hỏi / vấn đề -> review; nhiều chi tiết / thông số ->
    chuyên gia; slogan / lợi ích -> sang) rồi đổi giữa 2 phong cách hợp nhất theo tên dự án (video sau khác video trước)."""
    cfg, TH = cfg or {}, TH or {}
    f = SK / "kho" / "bo-chu-nganh.json"
    if not f.exists() or cfg.get("phong_cach_chu") is False:
        return None, None
    ds = json.loads(f.read_text(encoding="utf-8"))["nganh"].get(ng) or {}
    if not ds:
        return None, None
    for k in (cfg.get("phong_cach_chu"), TH.get("phong_cach_chu")):
        if k in ds:
            return k, ds[k]
    from collections import Counter
    dem = Counter(x["loai"] for x in nd or [])

    def diem(k):
        for kh, w in PC_NHOM.values():
            if k in kh:
                return sum(dem.get(l, 0) * v for l, v in w.items())
        return 0
    xep = sorted(ds, key=lambda k: -diem(k))
    hop = [k for k in xep if diem(k) >= 0.6 * diem(xep[0])][:2]   # chỉ đổi giữa các phong cách hợp gần bằng nhau
    import zlib
    seed = str(cfg.get("draft") or cfg.get("title") or (Path(P).name if P else "")) or "x"
    k = hop[zlib.crc32(seed.encode("utf-8")) % len(hop)]
    return k, ds[k]


def chon_bo_kho(cfg, ng, P=None):
    """Bộ kiểu kho cho 1 video: cau-hinh "bo_kho" thắng; không thì chọn theo tên dự án (mỗi video 1 bộ, đổi giữa các video)."""
    if cfg.get("bo_kho") in BO_KHO or cfg.get("bo_kho") == "tiktok":
        return cfg["bo_kho"]
    if not cfg.get("bo_kho"):
        return "tiktok"
    ds = [k for k, v in BO_KHO.items() if not v.get("it_dung") and (not v.get("chi_nganh") or ng in v["chi_nganh"])]
    import zlib
    seed = str(cfg.get("draft") or cfg.get("title") or (Path(P).name if P else "")) or "x"
    return ds[zlib.crc32(seed.encode("utf-8")) % len(ds)]


def _kd(s):
    return unicodedata.normalize("NFC", (s or "").lower())


def _doc(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except Exception:
        return ""


def _van_ban(cfg, P):
    """Lời nói + kịch bản + chữ nhấn + yêu cầu -> chữ thường để đoán ngành / loại / sản phẩm."""
    t = []
    if P:
        try:
            t += [s.get("text", "") for s in json.loads(_doc(Path(P) / "transcript.json") or "[]")]
        except Exception:
            pass
        t.append(_doc(Path(P) / "kich-ban.txt"))
    kb = cfg.get("kich_ban")
    if kb:
        t.append(_doc(kb) if Path(str(kb)).exists() else str(kb))
    t += [" ".join(n.get("chu", [])) for n in cfg.get("nhan", [])]
    return _kd(" \n".join(t))


def _dem(text, tu):
    return sum(text.count(_kd(k)) for k in tu)


def _ap_gia_tri(cur, v):
    if isinstance(v, str) and v[:1] in "+-x" and re.match(r"^[+\-x]\d", v):
        try:
            x = float(v[1:])
        except ValueError:
            return v
        base = float(cur if isinstance(cur, (int, float)) else 0)
        return base * x if v[0] == "x" else base + (x if v[0] == "+" else -x)
    return v


def thong_tin_san_pham(text):
    """Phần 3: giá, ưu đãi, thông số, thành phần trong lời nói / kịch bản -> gợi ý kiểu chữ."""
    goi = []
    gia = sorted(set(re.findall(r"\b\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?\s?(?:k|nghìn|ngàn|đ|đồng|triệu|tr|tỷ)\b", text)))[:5]
    if gia:
        goi.append(f"GIÁ {', '.join(gia)} -> chữ SỐ TO (vai 'gia'), đặt đúng lúc nói giá")
    uu = sorted(set(re.findall(r"(giảm \d+ ?%|giảm giá|sale \d+|freeship|tặng [^,.\n]{2,20}|mua \d+ tặng \d+|voucher)", text)))[:5]
    if uu:
        goi.append(f"ƯU ĐÃI {', '.join(uu)} -> nhãn đỏ / vàng (vai 'uu_dai')")
    ts = sorted(set(re.findall(r"\b\d+(?:[.,]\d+)?\s?(?:ml|g|kg|mah|w|inch|cm|mm|gb|tb|m2|lít|viên|ngày)\b", text)))[:6]
    if ts:
        goi.append(f"THÔNG SỐ {', '.join(ts)} -> chữ to / danh sách (vai 'tu_khoa' / 'danh_sach')")
    tp = re.findall(r"(?:chiết xuất|thành phần|chứa|có)\s([^,.\n]{3,40})", text)[:3]
    if tp:
        goi.append(f"THÀNH PHẦN «{' / '.join(x.strip() for x in tp)}» -> danh sách 2–3 dòng")
    return goi


def vai_chu(n, dau_tien, TH):
    """Vai của 1 chữ nhấn -> chọn kiểu trong kho chữ team."""
    t = _kd(" ".join(n.get("chu", [])))
    if re.search(r"giỏ hàng|mua ngay|đặt hàng|link|inbox|góc trái|bấm vào", t):
        return "cta"
    if re.search(r"\d{1,3}(?:[.,]\d{3})*\s?(?:k|nghìn|ngàn|đ|triệu|tr|tỷ)\b|\bgiá\b", t):
        return "gia"
    if re.search(r"giảm|sale|%|tặng|freeship|ưu đãi|voucher", t):
        return "uu_dai"
    if dau_tien:
        return "hook"
    ten = [_kd(x) for x in (TH.get("ten"), TH.get("san_pham"), TH.get("ten_sp")) if x]
    if any(x and x in t for x in ten):
        return "ten_sp"
    if n.get("nhom") or len(n.get("chu", [])) >= 3:
        return "danh_sach"
    if re.search(r"\b\d+(?:[.,]\d+)?\s?(?:ml|g|kg|mah|w|inch|cm|mm|gb|tb|m2|lít|viên|giờ|phút)\b", t):
        return "tu_khoa"
    if len(t) <= 14:
        return "tu_khoa"
    if len(t) > 34:
        return "mo_ta"
    return "y"


def _noi_dung(cfg, TH, P, gan):
    """Nhận diện nội dung từng câu (noi_dung.py) -> noi-dung.md; [] nếu thiếu transcript / tắt bằng "nhan_dien": false."""
    if not P or cfg.get("nhan_dien") is False or not (Path(P) / "transcript.json").exists():
        return []
    try:
        import noi_dung
        nd = noi_dung.phan_tich(P, cfg, TH)
    except Exception as e:
        gan.append(f"- (bỏ qua nhận diện nội dung: {e})")
        return []
    from collections import Counter
    gan.append(f"- Nhận diện nội dung: {len(nd)} câu " + str(dict(Counter(x['loai'] for x in nd)))
               + " -> noi-dung.md (cảnh trám / Mike gợi ý theo từng câu)")
    return nd


def _cau_tai(nd, n):
    if not nd:
        return None
    try:
        t = float(n.get("sau", -1))
    except (TypeError, ValueError):
        return None
    import noi_dung
    return noi_dung.vai_tai(nd, t + 0.2)


def ap(cfg, TH, P=None, in_ra=True, ghi=True):
    ct = json.loads(CT.read_text(encoding="utf-8"))
    text = _van_ban(cfg, P)
    yc = _kd(cfg.get("yeu_cau", ""))
    bc = ["# Công thức dựng", ""]
    # ---- ngành
    ng = cfg.get("nganh") or TH.get("nganh") or ""
    ng = BIDANH.get(ng, ng)
    ng_ly_do = "cau-hinh / hồ sơ thương hiệu"
    if ng not in ct["nganh"]:
        diem = {k: _dem(text + " " + _kd(TH.get("ten", "")), v["tu_khoa"]) for k, v in ct["nganh"].items()}
        best = max(diem, key=diem.get)
        ng, ng_ly_do = (best, f"tự đoán theo lời nói ({diem[best]} từ khoá)") if diem[best] else ("", "không rõ")
    # ---- loại video
    lo = cfg.get("loai_video") or ""
    lo_ly_do = "cau-hinh"
    if lo not in ct["loai"]:
        if cfg.get("hoi_thoai"):
            lo, lo_ly_do = "hoi_thoai", "cau-hinh hoi_thoai"
        else:
            diem = {k: _dem(yc, v["tu_khoa"]) * 5 + _dem(text, v["tu_khoa"]) for k, v in ct["loai"].items()}
            best = max(diem, key=diem.get)
            lo, lo_ly_do = (best, "tự đoán theo yêu cầu / lời nói") if diem[best] >= 2 else ("review", "mặc định")
    # ---- gộp các lớp
    p, nguon = {}, {}

    def dat(k, v, src):
        if k == "nhip" and v in ct["nhip"]:
            p["nhip"] = v; nguon["nhip"] = src
            for k2, v2 in ct["nhip"][v].items():
                p[k2] = v2; nguon[k2] = f"{src} (nhịp {v})"
            return
        p[k] = _ap_gia_tri(p.get(k), v); nguon[k] = src

    if ng:
        for k in KNOB:
            if k in ct["nganh"][ng]:
                dat(k, ct["nganh"][ng][k], f"ngành {ct['nganh'][ng]['ten']}")
    for k, v in ct["loai"][lo]["dat"].items():
        dat(k, v, f"loại video {ct['loai'][lo]['ten']}")
    ro = set(TH.get("_ro", []))
    for k in KNOB:
        if k in ro and k in TH:
            dat(k, TH[k], "hồ sơ thương hiệu")
    trung = []
    for e in ct["yeu_cau"]:
        hit = [w for w in e["tu_khoa"] if _kd(w) in yc]
        if hit:
            trung.append(hit[0])
            for k, v in e["dat"].items():
                dat(k, v, f"yêu cầu «{hit[0]}»")
    # ---- MẶC ĐỊNH CHỮ = KHO CHỮ TEAM (người dùng 19/11: video phải ra kiểu chữ như trong kho). Bộ chữ gợi ý theo ngành / loại
    # video chỉ là 6 bộ dáng đơn giản -> thay bằng kho team (kiểu theo vai + bảng kho riêng của ngành). Chỉ giữ bộ khác khi
    # yêu cầu bằng lời hoặc hồ sơ thương hiệu khoá ("_ro") chọn; cau-hinh ghi "bo_chu" vẫn thắng (bước điền bên dưới).
    if not str(nguon.get("bo_chu", "")).startswith(("yêu cầu", "hồ sơ")):
        p["bo_chu"] = "kho_team"; nguon["bo_chu"] = "mặc định: kho chữ team theo vai, đổi sang màu thương hiệu"
    # ---- mức ĐA DẠNG (20/11): thap | thuong | cao -> cộng thêm chuyển cảnh / mặt nạ (kho/cong-thuc.json "da_dang")
    dd = cfg.get("da_dang") or p.get("da_dang") or "thuong"
    if dd in ct.get("da_dang", {}):
        p.setdefault("da_dang", dd); nguon.setdefault("da_dang", "mặc định")
        p.setdefault("mat_na_toi_da", 1); nguon.setdefault("mat_na_toi_da", "mặc định (dùng thưa)")
        for k, v in ct["da_dang"][dd].items():
            dat(k, v, f"đa dạng «{dd}»")
    # ---- điền vào cau-hinh (không ghi đè)
    da_ap = []
    for k, v in p.items():
        if k in ("nhip", "chu_moi_phut"):
            continue
        if k in GIOI_HAN and isinstance(v, (int, float)):
            v = min(max(v, GIOI_HAN[k][0]), GIOI_HAN[k][1])
        if isinstance(v, float) and k in NUM and k not in NUM_THUC:
            v = int(round(v))
        if isinstance(v, float):
            v = round(v, 3)
        if k in cfg:
            da_ap.append(f"- `{k}` = {cfg[k]!r} (giữ theo cau-hinh; công thức gợi ý {v!r} — {nguon[k]})")
            continue
        cfg[k] = v
        da_ap.append(f"- `{k}` = {v!r} — {nguon[k]}")
    # ---- bộ chữ kho team: gắn kiểu theo vai cho chữ nhấn chưa có "kho"
    gan = []
    if cfg.get("bo_chu") == "kho_team":
        vai_map = dict(ct["vai_kho_mac_dinh"])
        if ng:
            vai_map.update(ct["nganh"][ng].get("kho", {}))
        bk = chon_bo_kho(cfg, ng, P)
        nd = _noi_dung(cfg, TH, P, gan)
        BO_TT = bo_tiktok(ng) if bk == "tiktok" else {}
        if bk == "tiktok":
            pk, pc = phong_cach_chu(ng, cfg, P, nd, TH)
            if pc:
                BO_TT.update({v: pc[v] for v in VAI_TT if pc.get(v)})
                cfg["phong_cach_chu"] = pk
                gan.append(f"- Phong cách chữ ngành: **{pk}** — {pc['ten']} (hợp: {pc['hop']}); đổi bằng \"phong_cach_chu\": "
                           + " | ".join(json.loads((SK / 'kho' / 'bo-chu-nganh.json').read_text(encoding='utf-8'))['nganh'][ng]))
        cfg["bo_kho"] = bk
        ten_bo = "kiểu chữ TikTok theo ngành (kho 1.035 mẫu)" if bk == "tiktok" else BO_KHO[bk]["ten"]
        gan.append(f"- Bộ kiểu: **{bk}** — {ten_bo} (đổi bằng \"bo_kho\": tiktok | {' | '.join(BO_KHO)})")
        dem_vai = {}
        nh = sorted(enumerate(cfg.get("nhan", [])), key=lambda x: float(x[1].get("sau", 0)))
        truoc = None
        for j, (i, n) in enumerate(nh):
            c = _cau_tai(nd, n)
            if c:
                n.setdefault("loai", c["loai"])
                if c.get("vi_tri") and not n.get("vi_tri"):
                    n["vi_tri"] = c["vi_tri"]      # câu chi tiết sản phẩm / thông số / hướng dẫn: chữ TRÊN ĐẦU, không che sản phẩm
            v = vai_chu(n, j == 0, TH)
            if c and v in ("y", "mo_ta") and c["vai"] != "mo_ta" and c["loai"] != "ke":
                v = c["vai"]
            n["vai"] = v                              # vai -> chuyển động chữ theo phong cách (dung.py)
            if n.get("kho"):
                truoc = n["kho"]
                continue
            # NỘI DUNG CÂU ĐANG NÓI quyết định vai khi chữ tự nó không nói rõ (ý / từ khoá / mô tả)
            if c and v in ("y", "mo_ta") and c["vai"] != "mo_ta" and c["loai"] != "ke":
                v = c["vai"]
            pool = BO_TT.get(v) if bk == "tiktok" else BO_KHO[bk].get(v)
            pool = pool or [vai_map.get(v, vai_map["y"])]
            k = dem_vai.get(v, 0)
            ma = pool[k % len(pool)]
            if ma == truoc and len(pool) > 1:          # 2 chữ liền nhau không cùng 1 kiểu
                k += 1; ma = pool[k % len(pool)]
            dem_vai[v] = k + 1
            n["kho"] = truoc = ma
            gan.append(f"- «{' / '.join(n.get('chu', []))[:40]}» -> vai {v} -> {n['kho']}"
                       + (f" · câu {n['loai']}" if n.get("loai") else "") + (" · trên đầu" if n.get("vi_tri") == "tren" else ""))
        cfg.setdefault("kho_doi_mau", True)
    # ---- báo cáo
    bc += [f"**Ngành:** {ct['nganh'][ng]['ten'] if ng else 'không rõ (dùng mặc định)'} — {ng_ly_do}",
           f"**Loại video:** {ct['loai'][lo]['ten']} — {lo_ly_do}",
           f"**Yêu cầu nhận ra:** {', '.join(trung) if trung else '(không có)'}", ""]
    bc += ["## Thông số đã áp", ""] + (da_ap or ["- (không đổi gì)"]) + [""]
    cpm = p.get("chu_moi_phut")
    if cpm:
        bc.append(f"**Mật độ chữ nhấn gợi ý:** ~{round(cpm)} chữ / phút video (AI viết `nhan` theo mật độ này)")
    if ng:
        bc.append(f"**Lưu ý ngành:** {ct['nganh'][ng]['goi_y']}")
    bc += ["", "## Khung video (" + ct["loai"][lo]["ten"] + ")", ""] + [f"{i + 1}. {x}" for i, x in enumerate(ct["loai"][lo]["khung"])]
    sp = thong_tin_san_pham(text)
    if sp:
        bc += ["", "## Gợi ý chữ theo sản phẩm (từ lời nói / kịch bản)", ""] + [f"- {x}" for x in sp]
    if gan:
        bc += ["", "## Kiểu chữ kho team đã gắn theo vai (đổi sang màu thương hiệu)", ""] + gan
    if P and ghi:
        (Path(P) / "cong-thuc.md").write_text("\n".join(bc), encoding="utf-8")
    if in_ra:
        print(f"Công thức: ngành {ct['nganh'][ng]['ten'] if ng else '?'} · {ct['loai'][lo]['ten']}"
              + (f" · yêu cầu: {', '.join(trung)}" if trung else "") + f" · {sum(1 for x in da_ap if 'giữ theo' not in x)} thông số"
              + (f" · {len(gan)} chữ theo kho team" if gan else "") + (f" -> {Path(P) / 'cong-thuc.md'}" if P else ""))
    return cfg, bc


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    a = sys.argv[1:]
    if a[:1] == ["ds"]:
        ct = json.loads(CT.read_text(encoding="utf-8"))
        print("NGÀNH:", ", ".join(f"{k} ({v['ten']})" for k, v in ct["nganh"].items()))
        print("LOẠI VIDEO:", ", ".join(f"{k} ({v['ten']})" for k, v in ct["loai"].items()))
        print("YÊU CẦU:", " · ".join(e["tu_khoa"][0] for e in ct["yeu_cau"]))
    elif a[:1] == ["xem"] and len(a) > 1:
        P = Path(a[1]).resolve()
        sys.path.insert(0, str(Path(__file__).parent))
        import thuong_hieu as th
        cfg = json.loads((P / "cau-hinh.json").read_text(encoding="utf-8"))
        _, bc = ap(cfg, th.tai_thuong_hieu(P), P, in_ra=False, ghi=False)
        print("\n".join(bc))
    else:
        print(__doc__)
