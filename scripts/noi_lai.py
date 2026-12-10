"""TÌM NÓI LẠI kiểu biên tập viên (10/12/2026 — người dùng: "còn vấp, nói lại").

Người nói hỏng 1 câu thường BẮT ĐẦU LẠI chính câu đó (có khi 3–4 lần, cách nhau tới ~20s, Whisper nghe mỗi lần một kiểu:
"sách/xách", "Syneria/Scenaria", chèn thêm "thì", "rất là"…). Các luật cũ chỉ bắt lặp sát nhau (<= 8s, trùng >= 2 từ đầu)
nên sót. Ở đây:
  1. Chia lời thành CỤM theo chỗ ngừng >= 0,25s hoặc dấu câu (. ? ! … ,).
  2. Cụm A bị coi là LẦN NÓI HỎNG nếu một cụm B sau nó (bắt đầu trong 20s) mở đầu bằng gần như chính A:
     các từ đầu của A (tối đa 8) xuất hiện ĐÚNG THỨ TỰ trong (số từ đó + 3) từ đầu của B, đủ >= 75% và >= 3 từ,
     trong đó có >= 1 từ nội dung (không phải từ đệm/từ nối) — so sau khi bỏ dấu và gộp lỗi nghe hay gặp (x/s, tr/ch, gi/d/r).
  3. Bỏ TRỌN từ đầu A tới ngay trước B (giữ LẦN NÓI CUỐI, không ghép nửa câu hỏng với nửa câu đúng). Lặp lại cho chuỗi
     nhiều lần nói: A -> A' -> A'' chỉ giữ A''.
Dùng chung: cat_sach.py (bước phân tích) gọi tim(W, bo, ly_do).
"""
import re
import unicodedata

PHO = {"moi", "nguoi", "cac", "bac", "ban", "em", "anh", "chi", "minh", "nay", "day", "do", "la", "thi", "va", "voi", "cho",
       "cua", "rat", "lam", "qua", "cuc", "ky", "dung", "khong", "a", "nhe", "nha", "nho", "luon", "co", "duoc", "mot",
       "nhung", "cai", "chiec", "ca", "nua", "di", "ve", "tu", "khi", "nen", "no", "nhu", "the", "nao", "day", "ay", "oi",
       "roi", "cung", "ma", "de", "o", "vao", "ra", "len", "u", "o", "ah", "um", "ba", "con", "nhi", "chinh", "dau"}
NGAT = re.compile(r"[.?!…,;:]$")


def gap(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
    t = re.sub(r"[^a-z0-9]", "", t)
    for a, b in (("tr", "ch"), ("gi", "d"), ("x", "s"), ("r", "d")):
        if t.startswith(a):
            t = b + t[len(a):]
            break
    return t


def _lcs(a, b):
    """Số từ khớp đúng thứ tự + danh sách từ khớp."""
    n, m = len(a), len(b)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            L[i + 1][j + 1] = L[i][j] + 1 if a[i] == b[j] and a[i] else max(L[i][j + 1], L[i + 1][j])
    i, j, khop = n, m, []
    while i and j:
        if a[i - 1] == b[j - 1] and a[i - 1]:
            khop.append(a[i - 1]); i -= 1; j -= 1
        elif L[i - 1][j] >= L[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return L[n][m], khop[::-1]


def cum(W):
    """[(k0, k1)] chỉ số từ đầu/cuối mỗi cụm."""
    out, k0 = [], 0
    for k in range(1, len(W) + 1):
        if k == len(W) or W[k]["s"] - W[k - 1]["e"] >= 0.25 or NGAT.search((W[k - 1].get("w") or "").strip()):
            out.append((k0, k - 1)); k0 = k
    return out


def tim(W, bo=None, ly_do=None, cua_so=20.0):
    """Đánh dấu bo[k]=True cho các lần nói hỏng. Trả danh sách [(a_giây, b_giây, chữ_bỏ, chữ_nói_lại)].
    Neo theo CHỖ NÓI LẠI: mỗi đầu cụm B; tìm lùi trong 20s vị trí p (bất kỳ từ nào, không cần đầu cụm) mà lời từ p tới
    trước B (tối đa 8 từ) nằm đúng thứ tự trong đầu B -> lấy p GẦN B NHẤT (an toàn), nới p về đầu cụm của nó nếu chỉ
    hụt <= 3 từ dẫn ("Mà em là …"). Chuỗi nhiều lần nói tự xử lý vì mỗi lần nói lại cũng là 1 đầu cụm."""
    bo = bo if bo is not None else [False] * len(W)
    ly_do = ly_do if ly_do is not None else {}
    T = [gap(w.get("w") or w.get("n") or "") for w in W]
    C = cum(W)
    # chỗ bắt đầu câu = đầu cụm (ngừng / dấu câu) HOẶC đầu câu Whisper (trường "g") — nói lại hay nối liền không ngừng
    dau = sorted({c0 for c0, _ in C} | {k for k in range(1, len(W)) if W[k].get("g") is not None and W[k].get("g") != W[k - 1].get("g")})
    C = [(d, 0) for d in dau]
    dau_cum, cur = {}, 0
    for k in range(len(W)):
        if k in dau:
            cur = k
        dau_cum[k] = cur
    ra = []
    for b0, _ in C:
        B = [T[k] for k in range(b0, min(len(W), b0 + 40)) if T[k]][:11]
        if len(B) < 3:
            continue
        chon = None
        for p in range(b0 - 1, -1, -1):
            if W[b0]["s"] - W[p]["s"] > cua_so:
                break
            if not T[p] or T[p] != B[0] or bo[p]:
                continue
            A = [T[k] for k in range(p, b0) if T[k]][:8]
            if len(A) < 3:
                continue
            n, khop = _lcs(A, B[:len(A) + 3])
            if n >= 3 and n >= 0.75 * len(A) and (any(x not in PHO for x in khop) or n >= 5):
                chon = p
                break
        if chon is None:
            continue
        c0 = dau_cum.get(chon, chon)
        if 0 < sum(1 for k in range(c0, chon) if T[k]) <= 3:
            chon = c0
        # lần nói SAU bị luật "câu trùng ý" cũ (giữ lần đầu, bỏ lần sau) bỏ nhầm -> có bằng chứng bắt đầu lại: giữ lần sau
        k = b0
        while k < len(W) and bo[k] and str(ly_do.get(k, "")).startswith("câu trùng ý"):
            bo[k] = False
            ly_do.pop(k, None)
            k += 1
        moi = [k for k in range(chon, b0) if not bo[k]]
        if not moi:
            continue
        for k in moi:
            bo[k] = True
            ly_do[k] = "nói lại (bắt đầu lại câu, giữ lần sau)"
        ra.append((W[chon]["s"], W[b0 - 1]["e"], " ".join((W[k].get("w") or "").strip() for k in range(chon, b0)),
                   " ".join((W[k].get("w") or "").strip() for k in range(b0, min(len(W), b0 + 8)))))
    # luật cũ "câu trùng ý" (giữ lần đầu, bỏ lần sau) mà lần đầu đã bị bỏ vì là lần nói hỏng -> giữ lại lần sau
    if ra:
        import re as _re
        for k in range(len(W)):
            m = _re.match(r"câu trùng ý với câu lúc ([\d.]+)s", str(ly_do.get(k, ""))) if bo[k] else None
            if not m:
                continue
            x = float(m.group(1))
            i0 = min(range(len(W)), key=lambda t: abs(W[t]["s"] - x))
            cau = [t for t in range(i0, min(len(W), i0 + 12))]
            if sum(1 for t in cau if bo[t] and str(ly_do.get(t, "")).startswith("nói lại")) >= 0.5 * len(cau):
                bo[k] = False
                ly_do.pop(k, None)
    return ra
