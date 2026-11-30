"""SOÁT CẮT (30/11/2026 — người dùng: "cắt chưa chỉn chu, diễn viên nói sai, nói lại rồi mà vẫn để"). Nghe lại ĐÚNG bản
đã cắt (cùng điểm cắt dung.py dùng), đánh dấu MỌI chỗ còn vấp, rồi (tuỳ chọn) tự cắt và nghe lại tới khi sạch.

  soat_cat.py projects/<du-an>             -> cat/soat.md: lời bản đã cắt, đánh số từng câu, mỗi chỗ khả nghi có
                                              [mã] + giây NGUỒN; AI ĐỌC KỸ như người dựng (nói sai rồi sửa, câu bỏ dở,
                                              lặp ý, lời thừa) — kể cả chỗ máy không đánh dấu
  soat_cat.py projects/<du-an> --tu-sua    -> tự cắt các chỗ máy chắc chắn (lặp từ / cụm, bắt đầu lại câu, câu bỏ dở,
                                              tiếng đệm, từ kéo dài) + nghe lại, tối đa 3 vòng
  soat_cat.py projects/<du-an> --bo "12.3-14.1,40.2-41.0"  -> AI cắt thêm các khoảng giây NGUỒN đã đọc ra trong soat.md
                                              (ghi vào cau-hinh "cat_tieng"), rồi tự soát lại

Bộ dò (mạnh hơn --kiem của cat_sach):
  lap_tu      : 1 từ nói 2 lần liền ("cái cái", "em em") có nhịp ngừng — bỏ lần đầu
  lap_cum     : cụm 2–5 từ lặp lại trong 6s — bỏ từ đầu lần trước tới đầu lần sau
  bat_dau_lai : câu mới bắt đầu giống đầu câu trước (>= 2 từ đầu trùng / gần trùng) trong 8s — bỏ câu trước (nói lại)
  bo_do       : mảnh ngắn (<= 4 từ) rồi ngừng >= 0,3s rồi nói câu khác — nói dở
  trung_y     : 2 câu giống nhau >= 65% trong 20s — giữ câu sau (nói lại cả câu, có thể khác vài chữ)
  dem         : tiếng đệm (ừ, ờ, à, ừm, ơ…) có ngừng
  keo_dai     : 1 từ ngắn kéo > 0,7s (ậm ừ / kéo giọng)
  mo_ho       : Whisper không chắc (xác suất < 0,35) liên tiếp >= 2 từ — thường là chỗ vấp, AI nghe lại / đọc kỹ
  ngoai_kb    : (có kich-ban.txt) cụm >= 4 từ không có trong kịch bản — lời ngoài lề / nói sai
"""
import difflib, json, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cat_sach as cs  # noqa: E402
import cat_vap  # noqa: E402

DEM = cat_vap.DEM | {"ờ", "ừ", "hử", "hả", "ơi"} - {"ơi"}
LAY = {"nho nhỏ", "xinh xinh", "nhè nhẹ", "từ từ", "dần dần", "thường thường", "nhiều nhiều", "lâu lâu", "mãi mãi",
       "luôn luôn", "rất rất", "cười cười", "đỏ đỏ", "vàng vàng", "xanh xanh", "trắng trắng", "đen đen", "nhanh nhanh",
       "khe khẽ", "hihi", "haha", "dạ dạ", "vâng vâng", "ừ ừ"}   # láy / thói quen nói hợp lệ: không coi là lặp


CUOI = {"nha", "nhá", "nhé", "nè", "đấy", "đó", "luôn", "ạ", "á", "nhỉ", "ha", "hen"}


def n_(w):
    return cat_vap.norm(w)


def _pieces(P):
    import dung
    cfg, mp4, wav = cs.du_an(P)
    segs = json.loads((P / "transcript.json").read_text(encoding="utf-8"))
    words = [w for sg in segs for w in sg.get("words", [])]
    sach = P / "cat" / "transcript-sach.json"
    if sach.exists():
        try:
            words = [w for sg in json.loads(sach.read_text(encoding="utf-8")) for w in sg.get("words", [])] or words
        except Exception:
            pass
    pieces, total = dung.build_pieces(cfg["keeps"], dung.silences(mp4), words=words, env=dung.envelope(mp4),
                                      dai_clip=dung.clip_dur(mp4), cam=cfg.get("cat_tieng", []),
                                      tho=(float(cfg["cho_giua_cau"]) / 2 if cfg.get("cho_giua_cau") else None))
    return cfg, wav, pieces, total


def nghe_ban_cat(P):
    cfg, wav, pieces, total = _pieces(P)
    am = cs.doc_am(wav)
    ra = np.concatenate([am[int(p["s"] * 16000):int(p["e"] * 16000)] for p in pieces])

    def ve_nguon(t):
        for p in pieces:
            if p["o"] - 0.005 <= t <= p["o"] + p["e"] - p["s"] + 0.005:
                return round(p["s"] + t - p["o"], 3)
        return None
    import os
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    if "m" not in cs._MODEL:
        from faster_whisper import WhisperModel
        cs._MODEL["m"] = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    MOI = "Ờ, ừm… thì, thì cái này… à không, cái này rất là… rất là tốt, dạ dạ. "
    try:
        import thuong_hieu as th
        tv = th.tai_thuong_hieu(P).get("tu_vung", "")
    except Exception:
        tv = ""
    sg, _ = cs._MODEL["m"].transcribe(ra, language="vi", word_timestamps=True, vad_filter=False,
                                      condition_on_previous_text=False, initial_prompt=MOI + tv + ".")
    OW = [{"w": w.word.strip(), "s": w.start, "e": w.end, "p": w.probability} for s in sg for w in (s.words or []) if n_(w.word)]
    # câu = tách theo dấu câu + ngừng >= 0,45s (đoạn Whisper hay gộp nhiều câu, che mất chỗ nói lại)
    cau, d0 = [], 0
    for i, w in enumerate(OW):
        het = re.search(r"[.?!]$", w["w"]) or (i + 1 < len(OW) and OW[i + 1]["s"] - w["e"] >= 0.45) or i + 1 == len(OW)
        if het:
            cau.append((d0, i + 1)); d0 = i + 1
    for w in OW:
        w["ns"], w["ne"] = ve_nguon(w["s"]), ve_nguon(w["e"])
    # CÓ TIẾNG MÀ KHÔNG THÀNH CHỮ (Whisper hay "làm sạch" chỗ vấp / ậm ừ / nói dở -> không hiện trong chữ): vùng có tiếng
    # >= 0,3s không chạm từ nào -> chỗ vấp bị giấu
    db, thr = cs.env_db(ra)
    vung, i = [], 0
    while i < len(db):
        if db[i] > thr:
            j = i
            while j < len(db) and db[j] > thr:
                j += 1
            a, b = i * cs.HOP, j * cs.HOP
            if b - a >= 0.3 and not any(w["s"] - 0.08 < b and w["e"] + 0.08 > a for w in OW):
                na, nb = ve_nguon(a), ve_nguon(b)
                if na is not None and nb is not None:
                    vung.append((round(na - 0.03, 2), round(nb + 0.03, 2), round(a, 2)))
            i = j
        else:
            i += 1
    cfg["_vung_khong_chu"] = vung
    return cfg, OW, cau, total


def do(cfg, OW, cau, kb=None):
    """-> [(mã, i0, i1 (chỉ số từ, i1 không lấy), mô tả, chắc chắn?)]"""
    out = []
    N = len(OW)
    t = [n_(w["w"]) for w in OW]
    # lap_tu
    for i in range(1, N):
        if t[i] == t[i - 1] and f"{t[i]} {t[i]}" not in LAY and OW[i]["s"] - OW[i - 1]["e"] >= 0.06:
            out.append(("lap_tu", i - 1, i, f"«{OW[i]['w']}» nói 2 lần", True))
    # lap_cum
    for j in range(1, N):
        for i in range(max(0, j - 14), j):
            L = 0
            while i + L < j and j + L < N and t[i + L] == t[j + L]:
                L += 1
            # lặp NGAY (vấp): lần sau bắt đầu sát sau lần trước (<= 2 từ chen, < 3s). Lặp có chủ ý cách xa (điệp ngữ
            # "tinh tế trong từng… thoải mái trong từng…", "nhẹ tay… vẫn nhẹ tay") KHÔNG phải vấp
            if L >= 2 and not all(t[i + k] in cat_vap.PHO for k in range(L)) and j - (i + L) <= 2 \
                    and OW[j]["s"] - OW[i]["s"] < 3.0 and not re.search(r"[.?!,]$", OW[j - 1]["w"]):
                out.append(("lap_cum", i, j, "lặp «" + " ".join(w["w"] for w in OW[i:i + L]) + "»", True))
                break
    # NÓI LẠI CẢ ĐOẠN (không cần tách câu — Whisper hay gộp câu, mốc từ dính liền): cụm >= 4 từ (hoặc 3 từ có >= 2 từ
    # "nặng") xuất hiện lại trong 25s -> lần đầu là lần hỏng: bỏ từ đầu cụm lần 1 tới đầu cụm lần 2 (gồm cả mảnh chen giữa)
    chay = []
    for j in range(1, N):
        for i in range(max(0, j - 90), j):
            if t[i] != t[j] or (i > 0 and t[i - 1] == t[j - 1]):
                continue
            L = 0
            while i + L < j and j + L < N and t[i + L] == t[j + L]:
                L += 1
            nang = sum(1 for x in t[i:i + L] if x not in cat_vap.PHO)
            # cụm càng dài càng chắc là nói lại; cụm ngắn (từ chủ đề như "sản phẩm…") chỉ tính khi lặp lại rất gần
            cach = OW[j]["s"] - OW[i]["s"]
            # 2 từ "nặng" mở đầu câu lặp lại sát (<= 4s, chen <= 5 từ), CẢ HAI lần đều ở đầu cụm nói (sau ngừng / dấu câu /
            # tiếng cuối câu): "Chất gel của em này nhá… Chất gel thì…" = bắt đầu lại câu. Điệp ngữ giữa câu ("tinh tế
            # trong từng… thoải mái trong từng…") không ở đầu cụm -> không tính
            dau_cum = lambda k: k == 0 or OW[k]["s"] - OW[k - 1]["e"] >= 0.2 or t[k - 1] in CUOI or re.search(r"[.?!,]$", OW[k - 1]["w"])
            if (L >= 5 and cach <= 25) or (L == 4 and nang >= 2 and cach <= 12) or (L == 3 and nang >= 2 and cach <= 6) or                     (L == 2 and nang == 2 and cach <= 4 and j - i - L <= 5 and dau_cum(i) and dau_cum(j)):
                chay.append((L, i, j))
    da_chay = []
    for L, i, j in sorted(chay, reverse=True):
        if any(not (j <= a or i >= b) for a, b in da_chay):
            continue
        # lần nào là lần HỎNG? Giữa 2 lần toàn mảnh vụn / lặp lại sau lần 2 -> lần 1 hỏng, nói lại: bỏ lần 1 tới đầu lần 2.
        # Giữa 2 lần là nội dung MỚI dài (>= 8 từ, phần lớn không lặp lại) -> lần 2 là câu lặp lạc chỗ: bỏ lần 2 (tới chỗ ngừng)
        giua = t[i + L:j]
        sau = set(t[j:j + L + 20])
        moi_ = [x for x in giua if x not in sau]
        if len(giua) >= 8 and len(moi_) / max(1, len(giua)) >= 0.5:
            j0 = j
            while j0 > max(0, j - 6) and OW[j0]["s"] - OW[j0 - 1]["e"] < 0.25:
                j0 -= 1
            j1 = j + L
            while j1 < min(N, j + L + 6) and OW[j1]["s"] - OW[j1 - 1]["e"] < 0.25                     and t[j1 - 1] not in ("nhé", "nha", "nè", "ạ", "đó", "nhá") and not re.search(r"[.?!,]$", OW[j1 - 1]["w"]):
                j1 += 1
            da_chay.append((j0, j1))
            out.append(("lap_lac", j0, j1, f"câu lặp lạc chỗ ({L} từ đã nói ở trước) «" + " ".join(w["w"] for w in OW[j0:j1])[:70] + "»", True))
        else:
            da_chay.append((i, j))
            out.append(("noi_lai", i, j, f"nói lại đoạn ({L} từ trùng) «" + " ".join(w["w"] for w in OW[i:min(j, i + 14)]) + "…»", True))
    # NÓI LẠI (theo câu, so với 1–4 câu SAU trong 20s): câu A được nói lại ở câu B (cùng đầu câu >= 2 từ, hoặc >= 60% từ
    # của A có trong B theo thứ tự, hoặc giống >= 65%) -> bỏ từ đầu A tới đầu B (cả những mảnh hỏng chen giữa)
    da_bo = set()
    for k in range(len(cau)):
        a0, a1 = cau[k]
        A = t[a0:a1]
        if len(A) < 2 or k in da_bo:
            continue
        for m_ in range(k + 1, min(len(cau), k + 5)):
            b0, b1 = cau[m_]
            B = t[b0:b1]
            if OW[b0]["s"] - OW[a0]["s"] > 20:
                break
            if len(B) < 2:
                continue
            dau = 0
            while dau < min(len(A), len(B)) and A[dau] == B[dau]:
                dau += 1
            sm = difflib.SequenceMatcher(None, A, B)
            chua = sum(x.size for x in sm.get_matching_blocks()) / len(A)
            ti = sm.ratio()
            if (dau >= 2 and len(A) <= len(B) + 2) or (chua >= 0.6 and len(A) >= 3) or (ti >= 0.65 and min(len(A), len(B)) >= 3):
                ly = "bắt đầu lại câu" if dau >= 2 else f"nói lại câu (trùng {max(chua, ti):.0%})"
                out.append(("noi_lai", a0, b0, ly + " «" + " ".join(w["w"] for w in OW[a0:a1])[:60] + "»"
                            + (f" + {m_ - k - 1} mảnh chen giữa" if m_ - k > 1 else ""), True))
                da_bo.update(range(k, m_))
                break
    for k in range(1, len(cau)):
        a0, a1 = cau[k - 1]; b0, b1 = cau[k]
        A, B = t[a0:a1], t[b0:b1]
        if k - 1 in da_bo:
            continue
        if len(A) <= 4 and OW[b0]["s"] - OW[a1 - 1]["e"] >= 0.3 and not re.search(r"[.?!]$", OW[a1 - 1]["w"]) \
                and any(x not in cat_vap.PHO for x in A) and len(B) >= 3:
            out.append(("bo_do", a0, b0, "nói dở «" + " ".join(w["w"] for w in OW[a0:a1]) + "»", False))
    # NÓI SAI RỒI SỬA: "à không", "nhầm", "lộn", "xin lỗi", "ý là", "à mà không" -> bỏ khúc nói sai (từ chỗ ngừng gần nhất
    # trước đó, tối đa 8 từ) tới hết từ sửa
    ds = " ".join(t)
    for mm in re.finditer(r"(?:^| )((?:à|ờ|ơ) không|nói nhầm|nhầm|nói lộn|lộn|xin lỗi|ý là|à mà không|không phải)(?= |$)", ds):
        k = ds[:mm.start(1)].count(" ") + (0 if mm.start(1) == 0 else 0)
        k = len(ds[:mm.start(1)].split())
        k2 = k + len(mm.group(1).split())
        if k == 0 or k2 > N:
            continue
        i0 = k - 1
        while i0 > max(0, k - 8) and OW[i0]["s"] - OW[i0 - 1]["e"] < 0.2:
            i0 -= 1
        out.append(("sua_sai", i0, k2, "nói sai rồi sửa «" + " ".join(w["w"] for w in OW[i0:k2]) + "»",
                    mm.group(1) not in ("không phải", "ý là")))
    # dem, keo_dai, mo_ho
    for i, w in enumerate(OW):
        if t[i] in DEM and not cfg.get("hoi_thoai"):
            out.append(("dem", i, i + 1, f"tiếng đệm «{w['w']}»", True))
        elif w["e"] - w["s"] > 0.7 and len(t[i]) <= 4 and t[i] not in ("nha", "nhé", "nè", "luôn", "á", "ạ"):
            out.append(("keo_dai", i, i + 1, f"«{w['w']}» kéo {w['e'] - w['s']:.1f}s", False))
    i = 0
    while i < N:
        if OW[i]["p"] < 0.35:
            j = i
            while j < N and OW[j]["p"] < 0.35:
                j += 1
            if j - i >= 2:
                out.append(("mo_ho", i, j, "Whisper không chắc «" + " ".join(w["w"] for w in OW[i:j]) + "»", False))
            i = j
        else:
            i += 1
    # ngoài kịch bản: câu (Whisper) không giống câu kịch bản nào (khớp mờ < 45%, >= 4 từ)
    if kb:
        kb_cau = [cs.toks(x) for x in re.split(r"[.?!\n]+", kb) if len(cs.toks(x)) >= 3]
        kb_tu = [cs.bo_dau(x) for c in kb_cau for x in c]
        for a0, a1 in cau:
            A = [cs.bo_dau(x) for x in t[a0:a1]]
            if len(A) < 4:
                continue
            best = max((difflib.SequenceMatcher(None, A, [cs.bo_dau(x) for x in c]).ratio() for c in kb_cau), default=0)
            phu = sum(1 for x in A if x in kb_tu) / len(A)
            if best < 0.45 and phu < 0.6:
                out.append(("ngoai_kb", a0, a1, f"câu ngoài kịch bản (giống {best:.0%}) «" + " ".join(w["w"] for w in OW[a0:a1])[:60] + "»", False))
    # bỏ trùng (giữ khoảng rộng nhất)
    out.sort(key=lambda x: (x[1], -(x[2] - x[1])))
    gon = []
    for x in out:
        if gon and x[1] < gon[-1][2] and x[4] <= gon[-1][4]:
            continue
        gon.append(x)
    return gon


def khoang(OW, i0, i1):
    """khoảng giây NGUỒN cần cắt cho đoạn từ i0..i1 (không lấy i1): từ đầu i0 tới ngay trước i1."""
    a = OW[i0]["ns"]
    b = OW[i1]["ns"] - 0.03 if i1 < len(OW) and OW[i1]["ns"] is not None else (OW[i1 - 1]["ne"] or a) + 0.03
    if a is None or b is None or b <= a:
        return None
    return round(a - 0.02, 2), round(b, 2)


def bao_cao(P, OW, cau, tim, total, vong="", vung=()):
    L = [f"# Soát bản cắt {vong}", "", f"Dài {total:.1f}s · {len(OW)} từ · {len(tim)} chỗ khả nghi "
         f"({sum(x[4] for x in tim)} chắc chắn). Giây trong [ ] là giây NGUỒN — cắt thêm: "
         f"`soat_cat.py {P} --bo \"a-b,...\"`", "",
         "AI ĐỌC TỪNG CÂU như người dựng: nói sai rồi sửa, câu bỏ dở, lặp ý, lời thừa, chữ vô nghĩa -> cắt, kể cả khi máy "
         "không đánh dấu. Chỉ cắt trọn từ (giây nguồn đầu từ -> trước từ giữ lại).", ""]
    co = {}
    for x in tim:
        co.setdefault(x[1], []).append(x)
    for k, (a, b) in enumerate(cau, 1):
        dong = []
        for i in range(a, b):
            w = OW[i]
            tag = "".join(f"⟦{x[0]}⟧" for x in co.get(i, []))
            dong.append(f"{tag}{w['w']}" + ("ˀ" if w["p"] < 0.35 else ""))
        ns = OW[a]["ns"]
        L.append(f"{k}. [{ns if ns is not None else '?'}s] " + " ".join(dong))
    L += ["", "## Chỗ khả nghi", ""]
    for a, b, t in vung:
        L.append(f"- **CHẮC** khong_chu · có tiếng mà không thành chữ ({b - a:.2f}s, giây {t:.1f} bản cắt) — vấp / ậm ừ bị "
                 f"Whisper giấu · cắt nguồn {a}–{b}s")
    for x in tim:
        kh = khoang(OW, x[1], x[2])
        L.append(f"- {'**CHẮC**' if x[4] else 'xem'} {x[0]} · {x[3]} · cắt nguồn {kh[0]}–{kh[1]}s" if kh else
                 f"- {x[0]} · {x[3]} · (không tính được giây nguồn)")
    (P / "cat").mkdir(exist_ok=True)
    (P / "cat" / "soat.md").write_text("\n".join(L), encoding="utf-8")


def them_cat(P, khs, ly_do):
    f = P / "cau-hinh.json"
    cfg = json.loads(f.read_text(encoding="utf-8"))
    ct = cfg.setdefault("cat_tieng", [])           # định dạng dung.py: [[a, b], ...] giây nguồn
    luu = P / "cat" / "soat-cat.json"            # nhớ riêng -> cat_sach --chot chạy lại vẫn giữ các chỗ soát đã cắt
    nho = json.loads(luu.read_text(encoding="utf-8")) if luu.exists() else []
    moi = 0
    for a, b in khs:
        if b - a < 0.05 or any(abs(c[0] - a) < 0.05 and abs(c[1] - b) < 0.05 for c in ct):
            continue
        ct.append([a, b]); nho.append({"a": a, "b": b, "ly_do": ly_do}); moi += 1
    f.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    luu.parent.mkdir(exist_ok=True)
    luu.write_text(json.dumps(nho, ensure_ascii=False, indent=1), encoding="utf-8")
    return moi


def main():
    a = sys.argv[1:]
    P = Path(a[0]).resolve()
    kb = (P / "kich-ban.txt").read_text(encoding="utf-8") if (P / "kich-ban.txt").exists() else None
    if "--bo" in a:
        khs = [tuple(float(x) for x in sp.split("-")) for sp in a[a.index("--bo") + 1].split(",") if sp.strip()]
        print("Đã thêm", them_cat(P, khs, "soát: AI đọc lại"), "khoảng cắt")
    vong = 3 if "--tu-sua" in a else 1
    for v in range(1, vong + 1):
        cfg, OW, cau, total = nghe_ban_cat(P)
        (P / "cat").mkdir(exist_ok=True)
        (P / "cat" / "soat.json").write_text(json.dumps({"OW": OW, "cau": cau, "total": total,
                                                         "vung": cfg.get("_vung_khong_chu", [])}, ensure_ascii=False), encoding="utf-8")
        tim = do(cfg, OW, cau, kb)
        vung = cfg.get("_vung_khong_chu", [])
        bao_cao(P, OW, cau, tim, total, f"(vòng {v})", vung)
        chac = [x for x in tim if x[4]]
        print(f"Vòng {v}: dài {total:.1f}s · khả nghi {len(tim)} (chắc {len(chac)}): "
              + "; ".join(f"{x[0]} {x[3][:40]}" for x in tim[:12]) + f" -> {P / 'cat' / 'soat.md'}")
        if vung:
            print(f"  có tiếng mà không thành chữ: {len(vung)} chỗ " + ", ".join(f"{a}-{b}" for a, b, _ in vung[:8]))
        if "--tu-sua" not in a or not (chac or vung):
            break
        khs = [k for k in (khoang(OW, x[1], x[2]) for x in chac) if k] + [(a_, b_) for a_, b_, _ in vung]
        if not them_cat(P, khs, "soát tự động: " + ", ".join(sorted({x[0] for x in chac}))):
            break


if __name__ == "__main__":
    main()
