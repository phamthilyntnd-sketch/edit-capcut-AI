"""KHO NHÃN DÁN + CHUYỂN CẢNH THƯ VIỆN CAPCUT (03/12/2026) — người dùng: "thêm kho chuyển cảnh, nhãn dán, mặt nạ của CapCut".

Nguồn THẬT, không bịa mã:
  1. project CapCut người dùng thả sẵn tài nguyên ("-KHO TAI NGUYEN"): material + segment do CapCut ghi -> KHUÔN chép nguyên
  2. bộ nhớ đệm danh mục của CapCut (Cache/ressdk_db/*/rp.db, bảng http_cache): mọi nhãn dán / chuyển cảnh người dùng đã
     cuộn qua trong CapCut (mã, tên, mô tả, Pro, md5)
capcut-cli `add-sticker` ghi thiếu ~40 trường so với CapCut -> KHÔNG dùng; module tự chép khuôn thật, chỉ đổi mã / tên / đường dẫn.
Máy khác chưa có file trong bộ nhớ đệm: CapCut tự tải theo mã khi mở project (như tiếng thư viện).

  PY -X utf8 tai_nguyen_capcut.py thu ["<tên project kho>"]   -> kho/nhan-dan.json + kho/chuyen-canh-capcut.json
  PY -X utf8 tai_nguyen_capcut.py xem                          -> đếm theo nhóm

Khi dựng (dung.py --capcut): ke_hoach_nhan_dan() chọn nhãn dán theo NỘI DUNG câu (giá / ưu đãi -> SALE, %, giá sốc;
kêu gọi -> mũi tên, bấm, giỏ hàng; câu hỏi -> dấu hỏi; cảm nhận -> tim, lấp lánh…), thưa, né 1s đầu; gan_nhan_dan() ghi vào
draft. doi_chuyen_canh() thay một phần chuyển cảnh CLI bằng chuyển cảnh thư viện cùng phong cách; gan_chuyen_canh() ghi.
Tắt: "nhan_dan": false · "chuyen_canh_thu_vien": false (cau-hinh.json).
"""
import copy, glob, hashlib, json, os, re, sqlite3, shutil, sys, tempfile, uuid
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
KHO_ND = SK / "kho" / "nhan-dan.json"
KHO_CC = SK / "kho" / "chuyen-canh-capcut.json"
DRAFTS = Path(os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft"))
CACHE = Path(os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Cache"))

# ---- nhóm nhãn dán theo tên / mô tả (tiếng Anh của CapCut) -> loại câu dùng
NHOM_ND = [
    ("gia", r"\b(sale|discount|deals?|coupons?|vouchers?|promo|price|cheap|bargain|money|cash|coins?|dollars?)\b|\d+ ?%|% ?off|\boff\b"),
    ("cta", r"\b(arrows?|click|clicks|cursor|tap|pointer|pointing|finger|follow|subscribe|share|shopping|cart|buy|order|swipe|button|bell)\b"),
    ("moi", r"\b(new|hot|best ?seller|trending|top|limited|exclusive|premium|crown|award|badge|quality)\b"),
    ("hoi", r"\b(question|think|thinking|hmm|confused|ask)\b|\?"),
    ("dung", r"\b(check|checkmark|tick|correct|ok|oke|okay|yes|done|approved|perfect|thumbs? ?up)\b"),
    ("tim", r"\b(hearts?|love|loved|kiss|cute|adorable)\b"),
    ("lap_lanh", r"\b(sparkles?|sparkling|glitter|shine|shiny|stars?|twinkle|glow|magic|bling|highlight|megaphone)\b"),
    ("wow", r"\b(wow|omg|amazing|surprised?|shocked?|boom|pow|bang|fire)\b|!"),
    ("vui", r"\b(emoji|smile|laugh|happy|lol|haha|cat|dog|bear|bunny|cartoon|doodles?|meme)\b"),
    ("qua", r"\b(gifts?|present|ribbon|party|confetti|celebrate|celebration|balloons?)\b"),
]
# không dùng cho video bán hàng tiếng Việt quanh năm
CAM_ND = r"halloween|trick or treat|pumpkin|christmas|xmas|santa|easter|ramadan|diwali|thanksgiving|new.?year|lunar|firework|" \
         r"skull|blood|ghost|zombie|\bgun|weapon|beer|wine|cigar|smok|sexy|bikini|carnival|brazil|japan|activism|censor|" \
         r"subscribe|\bfollow|youtube|\bjp\b|korea|\bkr\b|anime|kawaii|birthday|graduat|wedding|funeral|\bsad\b|\bcry|angry|middle finger|troll|spider|grunge|[\u3040-\u30ff\u4e00-\u9fff]"
# loại câu (noi_dung.py) -> nhóm nhãn dán (ưu tiên trước)
CAU_ND = {"gia": ["gia", "wow"], "uu_dai": ["gia", "qua"], "cta": ["cta"], "cau_hoi": ["hoi"]}
# (03/12 người dùng: "chưa phù hợp, hơi nhiều" -> chỉ dán ở câu mạnh: giá, ưu đãi, kêu gọi, câu hỏi; không dán câu kể/chi tiết)
# nhóm phong cách video -> số nhãn dán tối đa + nhóm được dùng
SO_ND = {"ban": 2, "vui": 3, "review": 1, "chuyen": 0, "sang": 0}
NHOM_OK = {"sang": {"lap_lanh", "moi", "dung"}, "chuyen": {"dung", "hoi", "cta", "moi"}}

# ---- chuyển cảnh thư viện -> phong cách (theo tên)
PC_CC = [
    ("co_dien", r"paper|torn|rip|needle|sepia|yellow|polaroid|vintage|film|knit|punched|channel|retro"),
    ("cong_nghe", r"rgb|glitch|pixel|crash|bit\b|grid|neon|laser|scan|fuzz|click|digital|cyber|warp shift|strobe"),
    ("de_thuong", r"bubble|flower|rainbow|money|cartoon|lotus|ripple|swirl|spiral|heart|sweet|hue|aura|spark|snow|woozy"),
    ("sang_trong", r"light|glow|bloom|frost|soft|bright|sky|faint|glitter|gold|shine|haze|melt|fade|flare|iris|focus|elegant"),
    ("nang_dong", r"slam|panel|column|swipe|cube|vortex|twirl|elastic|flip|tilt|gel|block|puzzle|carousel|deck|slide|wheel|"
                  r"smack|spin|slice|fracture|liquid|zoom|scale|row|merge|pull|drag"),
]
CAM_CC = r"trick or treat|halloween|christmas|x-shake|shake|strobe|galaxy stadium"


def _id():
    return str(uuid.uuid4()).upper()


def _nhom_nd(ten):
    t = ten.lower()
    if re.search(CAM_ND, t):
        return None
    for k, rx in NHOM_ND:
        if re.search(rx, t):
            return k
    return "khac"


def _pc_cc(ten):
    t = ten.lower()
    if re.search(CAM_CC, t):
        return None
    for k, rx in PC_CC:
        if re.search(rx, t):
            return k
    return "nang_dong"


def _doc_cache():
    """-> ({id: common_attr nhãn dán}, {id: common_attr chuyển cảnh}) từ bản sao các rp.db (không đụng file của CapCut)."""
    nd, cc = {}, {}
    tmp = Path(tempfile.mkdtemp(prefix="rpdb_"))
    try:
        for d in glob.glob(str(CACHE / "ressdk_db" / "*")):
            if not os.path.exists(os.path.join(d, "rp.db")):
                continue
            o = tmp / Path(d).name
            o.mkdir()
            for f in glob.glob(os.path.join(d, "rp.db*")):
                shutil.copy2(f, o)
            c = sqlite3.connect(str(o / "rp.db"))
            try:
                for url, body in c.execute("select url, response_body from http_cache"):
                    mm = re.search(r"_[0-9A-F]{32}_(default|transitions)_capcutpc", url or "")
                    if not mm:
                        continue
                    try:
                        data = json.loads(body if isinstance(body, str) else body.decode("utf-8", "ignore")).get("data") or {}
                    except Exception:
                        continue
                    for it in data.get("effect_item_list") or []:
                        ca = it.get("common_attr") or {}
                        if ca.get("id"):
                            (nd if mm.group(1) == "default" else cc)[ca["id"]] = ca
            finally:
                c.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return nd, cc


def _pro(ca):
    try:
        return bool(json.loads(ca.get("business_info", {}).get("json_str") or "{}").get("is_vip"))
    except Exception:
        return False


def thu(ten_kho="-KHO TAI NGUYEN"):
    d = DRAFTS / ten_kho
    j = json.loads((d / "draft_content.json").read_text(encoding="utf-8"))
    m = j["materials"]
    nd_c, cc_c = _doc_cache()
    # ---- nhãn dán: khuôn material + segment thật
    sts = m.get("stickers", [])
    if not sts:
        sys.exit(f"Project '{ten_kho}' chưa có nhãn dán")
    mau_mat = copy.deepcopy(sts[0])
    seg0 = next(sg for t in j["tracks"] if t["type"] == "sticker" for sg in t["segments"] if sg["material_id"] == mau_mat["id"])
    mau_seg = copy.deepcopy(seg0)
    ds = {}
    for x in sts:
        ds[x["resource_id"]] = {"id": x["resource_id"], "ten": x.get("name", ""), "md5": Path(x.get("path", "")).name,
                                "icon": x.get("icon_url", ""), "cat_id": x.get("category_id", ""), "cat": x.get("category_name", ""),
                                "nguon": "project"}
    for k, ca in nd_c.items():
        e = ds.setdefault(k, {"id": k, "ten": ca.get("title", ""), "md5": ca.get("md5", ""),
                              "icon": (ca.get("cover_url") or {}).get("small", ""), "cat_id": "", "cat": "", "nguon": "cache"})
        e["mo_ta"] = ca.get("description", "")
        e["pro"] = _pro(ca)
        e["ty_le"] = ca.get("aspect_ratio", 1)
    for e in ds.values():
        e["nhom"] = _nhom_nd(e["ten"] + " " + e.get("mo_ta", ""))
    out = {"_huong_dan": __doc__.split("\n\n")[0], "mau_material": mau_mat, "mau_segment": mau_seg,
           "ds": sorted((e for e in ds.values() if e["nhom"]), key=lambda e: (e["nhom"], e["ten"]))}
    KHO_ND.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    # ---- chuyển cảnh
    trs = m.get("transitions", [])
    cc = {}
    for x in trs:
        cc[x["resource_id"]] = {"id": x["resource_id"], "effect_id": x.get("effect_id", x["resource_id"]), "ten": x.get("name", ""),
                                "md5": Path(x.get("path", "")).name, "dur": x.get("duration", 1000000), "overlap": x.get("is_overlap", True),
                                "cat_id": x.get("category_id", ""), "cat": x.get("category_name", ""), "nguon": "project"}
    for k, ca in cc_c.items():
        e = cc.setdefault(k, {"id": k, "effect_id": ca.get("effect_id", k), "ten": ca.get("title", ""), "md5": ca.get("md5", ""),
                              "dur": 1000000, "overlap": True, "cat_id": "", "cat": "", "nguon": "cache"})
        e["pro"] = _pro(ca)
    for e in cc.values():
        e["phong_cach"] = _pc_cc(e["ten"])
    mau_tr = copy.deepcopy(trs[0]) if trs else None
    KHO_CC.write_text(json.dumps({"mau_material": mau_tr, "ds": sorted((e for e in cc.values() if e["phong_cach"]),
                                                                      key=lambda e: (e["phong_cach"], e["ten"]))},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    xem()


def _kho(f):
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


def xem():
    from collections import Counter
    nd, cc = _kho(KHO_ND), _kho(KHO_CC)
    print("Nhãn dán:", len(nd.get("ds", [])), dict(Counter(e["nhom"] for e in nd.get("ds", []))))
    print("Chuyển cảnh thư viện:", len(cc.get("ds", [])), dict(Counter(e["phong_cach"] for e in cc.get("ds", []))))


def _ban_draft(draft_path):
    """Mọi bản nội dung của draft (CapCut giữ draft_content.json + template-2.tmp; bước sau có thể chép bản này sang bản kia)."""
    return [f for f in Path(draft_path).rglob("*") if f.name in ("draft_content.json", "template-2.tmp")
            and ".capcut-cli-history" not in f.parts]


def _xep(ds, hat):
    return sorted(ds, key=lambda e: hashlib.md5((hat + e["id"]).encode()).hexdigest())


# ======================= NHÃN DÁN =======================
def ke_hoach_nhan_dan(cfg, nhom, nd, m, broll, total, hat, pro=True, thumb_end=0.0):
    """nd: câu đã nhận loại [{loai, a, ...}]; m(a, 'start') -> giây trên video. -> [{id, at, dur, x, y, scale, ly_do, ten}]"""
    if cfg.get("nhan_dan") is False or not nhom or not nd:
        return []
    kho = [e for e in _kho(KHO_ND).get("ds", []) if not re.search(CAM_ND, e.get("ten", "").lower())]   # lọc lại lúc dùng (kho cũ)
    if not kho:
        return []
    toi_da = int(cfg.get("nhan_dan_toi_da", SO_ND.get(nhom, 1)))
    if toi_da <= 0:
        return []
    ok = NHOM_OK.get(nhom)
    out, da, dung = [], [], set()
    vt = [(0.58, 0.30), (-0.58, 0.30), (0.58, -0.25), (-0.58, -0.25)]       # 2 bên vai / ngang ngực, không giữa khung (mặt, SP)
    for c in nd:
        nhoms = [g for g in CAU_ND.get(c.get("loai"), []) if not ok or g in ok]
        if not nhoms:
            continue
        try:
            t = float(m(c["a"], "start"))
        except Exception:
            continue
        if t < max(1.0, thumb_end) or t > total - 1.5 or any(abs(t - u) < 8.0 for u in da):
            continue
        if any(b["start"] - 0.1 <= t <= b["start"] + b["duration"] for b in broll):
            continue                                  # cảnh trám (cận sản phẩm) đang phủ: không dán
        hop = [e for g in nhoms for e in _xep([e for e in kho if e["nhom"] == g and e["id"] not in dung
                                               and (pro or not e.get("pro"))], hat + g)]
        if not hop:
            continue
        e = hop[0]
        dung.add(e["id"]); da.append(t)
        x, y = vt[len(out) % len(vt)]
        out.append({"id": e["id"], "ten": e["ten"], "at": round(t, 3), "dur": round(min(2.2, total - t - 0.1), 3),
                    "x": x, "y": y, "scale": float(cfg.get("nhan_dan_co", 0.32)), "ly_do": c.get("loai")})
        if len(out) >= toi_da:
            break
    return out


def gan_nhan_dan(draft_path, items, track_name="Nhan dan"):
    """Ghi nhãn dán vào mọi bản nội dung của draft bằng KHUÔN THẬT (material + segment CapCut ghi). Trả số nhãn đã gắn."""
    if not items:
        return 0
    kho = _kho(KHO_ND)
    by = {e["id"]: e for e in kho.get("ds", [])}
    moi = []
    for it in items:
        e = by.get(it["id"])
        if not e:
            continue
        mt = copy.deepcopy(kho["mau_material"])
        mt.update(id=_id(), resource_id=e["id"], sticker_id=e["id"], name=e["ten"], icon_url=e.get("icon", ""),
                  preview_cover_url=e.get("icon", ""), category_id=e.get("cat_id", ""), category_name=e.get("cat", ""),
                  path=(CACHE / "artistEffect" / e["id"] / e["md5"]).as_posix() if e.get("md5") else "", request_id="")
        sg = copy.deepcopy(kho["mau_segment"])
        sg.update(id=_id(), material_id=mt["id"], extra_material_refs=[],
                  target_timerange={"start": round(it["at"] * 1e6), "duration": round(it["dur"] * 1e6)})
        sg["clip"]["transform"] = {"x": it["x"], "y": it["y"]}
        sg["clip"]["scale"] = {"x": it["scale"], "y": it["scale"]}
        if isinstance(sg.get("uniform_scale"), dict):
            sg["uniform_scale"]["value"] = it["scale"]
        moi.append((mt, sg))
    if not moi:
        return 0
    tr_id = _id()
    for f in _ban_draft(draft_path):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if any(t_.get("id") == tr_id for t_ in j.get("tracks", [])):
            continue
        mats = j.setdefault("materials", {}).setdefault("stickers", [])
        rmax = max([sg.get("render_index", 0) for t_ in j.get("tracks", []) for sg in t_["segments"]] + [0])
        tr = {"attribute": 0, "flag": 0, "id": tr_id, "is_default_name": False, "name": track_name, "segments": [], "type": "sticker"}
        for k, (mt, sg) in enumerate(moi):
            sg = copy.deepcopy(sg)
            sg["render_index"] = rmax + 1 + k
            sg["track_render_index"] = len(j["tracks"])
            mats.append(copy.deepcopy(mt))
            tr["segments"].append(sg)
        j["tracks"].append(tr)
        f.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    return len(moi)


# ======================= CHUYỂN CẢNH THƯ VIỆN =======================
def doi_chuyen_canh(cfg, trans_ops, phong_cach, hat, pro=True):
    """Thay một phần chuyển cảnh CLI (op 'transition') bằng chuyển cảnh thư viện CÙNG phong cách (tối đa 1 / video, "chuyen_canh_thu_vien_toi_da").
    -> (trans_ops còn lại cho CLI, [op thư viện {target, id, ten, duration}])"""
    if cfg.get("chuyen_canh_thu_vien") is False:
        return trans_ops, []
    kho = _kho(KHO_CC)
    ds = _xep([e for e in kho.get("ds", []) if e["phong_cach"] == phong_cach and (pro or not e.get("pro"))], hat + "cc")
    if not ds or not kho.get("mau_material"):
        return trans_ops, []
    giu, tv = [], []
    toi_da = int(cfg.get("chuyen_canh_thu_vien_toi_da", 1))      # 03/12: tối đa 1 chuyển cảnh thư viện / video
    for op in trans_ops:
        if op.get("op") == "transition" and len(tv) < toi_da:
            e = ds[len(tv) % len(ds)]
            tv.append({"target": op["target"], "id": e["id"], "ten": e["ten"], "duration": op.get("duration", 0.4)})
        else:
            giu.append(op)
    return giu, tv


def gan_chuyen_canh(draft_path, items, ref_moc):
    """items: [{target, id, duration}]; ref_moc: {ref: (tên track, giây bắt đầu)} -> ghi material chuyển cảnh (khuôn thật) và
    gắn vào extra_material_refs của đoạn trước vết nối (như CapCut), trên mọi bản nội dung của draft. Trả số đã gắn."""
    if not items:
        return 0
    kho = _kho(KHO_CC)
    by = {e["id"]: e for e in kho.get("ds", [])}
    moi = []
    for it in items:
        e, mc = by.get(it["id"]), ref_moc.get(it["target"])
        if not e or not mc:
            continue
        mt = copy.deepcopy(kho["mau_material"])
        mt.update(id=_id(), name=e["ten"], effect_id=e["effect_id"], resource_id=e["id"], category_id=e.get("cat_id", ""),
                  category_name=e.get("cat", ""), request_id="", duration=round(float(it["duration"]) * 1e6),
                  is_overlap=e.get("overlap", True),
                  path=(CACHE / "effect" / e["effect_id"] / e["md5"]).as_posix() if e.get("md5") else "")
        moi.append((mt, mc))
    n = 0
    for f in _ban_draft(draft_path):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        mats = j["materials"].setdefault("transitions", [])
        ph = {x["id"] for x in j["materials"].get("placeholder_infos", [])}
        n_f = 0
        for mt, mc in moi:
            if any(x["id"] == mt["id"] for x in mats):
                continue
            sg = next((s for t_ in j["tracks"] if t_.get("type") == "video" and t_.get("name") == mc[0] for s in t_["segments"]
                       if abs(s["target_timerange"]["start"] / 1e6 - mc[1]) < 0.05), None)
            if not sg or any(r in {x["id"] for x in mats} for r in sg["extra_material_refs"]):
                continue                               # không thấy đoạn / đoạn đã có chuyển cảnh
            mats.append(copy.deepcopy(mt))
            refs = sg["extra_material_refs"]
            pos = next((i + 1 for i, r in enumerate(refs) if r in ph), 1)
            refs.insert(min(pos, len(refs)), mt["id"])
            n_f += 1
        f.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
        n = max(n, n_f)
    return n


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    a = sys.argv[1:] or ["xem"]
    if a[0] == "thu":
        thu(*(a[1:2] or []))
    else:
        xem()
