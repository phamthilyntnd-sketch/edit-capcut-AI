"""ĐÁNH GIÁ BỘ CẮT (30/11/2026): chạy TRỌN bộ cắt tự động từ bản gốc rồi so TỪNG TỪ với bản cắt tay đã duyệt.

  danh_gia_cat.py <dự án gốc (có raw/, transcript.json, kich-ban.txt)> <dự án chuẩn (keeps cắt tay đã duyệt)> <tên> [--chi-so]
      -> tạo projects/_dg-<tên> (raw = liên kết tới dự án gốc, không chép video), chạy cat_sach (phân tích) -> --chot ->
         soat_cat --tu-sua, rồi so: ĐỦ = % từ bản tay giữ mà máy cũng giữ; SẠCH = % từ máy giữ mà bản tay cũng giữ;
         liệt kê từng khúc lệch (máy bỏ thiếu / máy cắt nhầm) -> projects/_dg-<tên>/danh-gia.md
  --chi-so: không chạy lại bộ cắt, chỉ so (dùng kết quả đã có).
"""
import json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PY = sys.executable


def chay(args):
    r = subprocess.run([PY, "-I", "-X", "utf8"] + [str(a) for a in args], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


def giu_theo(P):
    import soat_cat as sc
    cfg, wav, pieces, total = sc._pieces(P)
    return [(p["s"], p["e"]) for p in pieces], total


def main():
    a = sys.argv[1:]
    goc, chuan, ten = Path(a[0]).resolve(), Path(a[1]).resolve(), a[2]
    T = goc.parent / f"_dg-{ten}"
    if "--chi-so" not in a:
        if T.exists():
            for x in T.iterdir():
                if x.name != "raw":
                    (shutil.rmtree if x.is_dir() else Path.unlink)(x)
        T.mkdir(exist_ok=True)
        if not (T / "raw").exists():
            subprocess.run(["cmd", "/c", "mklink", "/J", str(T / "raw"), str(goc / "raw")], capture_output=True)
        for f in ("transcript.json", "kich-ban.txt"):
            if (goc / f).exists():
                shutil.copy2(goc / f, T / f)
        cfg = json.loads((goc / "cau-hinh.json").read_text(encoding="utf-8"))
        for k in ("keeps", "cat_tieng"):
            cfg.pop(k, None)
        (T / "cau-hinh.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        log = chay([HERE / "cat_sach.py", T]) + chay([HERE / "cat_sach.py", T, "--chot"]) + \
            chay([HERE / "soat_cat.py", T, "--tu-sua"])
        (T / "danh-gia.log").write_text(log, encoding="utf-8")
    # bản chuẩn: keeps tay áp lên cùng raw / transcript của dự án thử
    C = goc.parent / f"_dg-{ten}-chuan"
    C.mkdir(exist_ok=True)
    if not (C / "raw").exists():
        subprocess.run(["cmd", "/c", "mklink", "/J", str(C / "raw"), str(goc / "raw")], capture_output=True)
    shutil.copy2(goc / "transcript.json", C / "transcript.json")
    cc = json.loads((chuan / "cau-hinh.json").read_text(encoding="utf-8"))
    cg = json.loads((goc / "cau-hinh.json").read_text(encoding="utf-8"))
    cg["keeps"], cg["cat_tieng"] = cc["keeps"], cc.get("cat_tieng", [])
    (C / "cau-hinh.json").write_text(json.dumps(cg, ensure_ascii=False, indent=1), encoding="utf-8")
    may, tm = giu_theo(T)
    tay, tt = giu_theo(C)
    segs = json.loads((goc / "transcript.json").read_text(encoding="utf-8"))
    W = [w for sg in segs for w in sg.get("words", []) if (w.get("w") or w.get("word") or "").strip()]
    trong = lambda t, ds: any(s - 0.02 <= t <= e + 0.02 for s, e in ds)
    nhan = []
    for w in W:
        g = (w.get("s", w.get("start")) + w.get("e", w.get("end"))) / 2
        nhan.append((w, trong(g, tay), trong(g, may)))
    tay_n = sum(1 for _, x, _ in nhan if x); may_n = sum(1 for _, _, y in nhan if y)
    ca = sum(1 for _, x, y in nhan if x and y)
    du, sach = ca / max(1, tay_n), ca / max(1, may_n)
    # khúc lệch
    lech, cur = [], None
    for w, x, y in nhan:
        k = "máy CẮT NHẦM (tay giữ)" if x and not y else "máy GIỮ THỪA (tay bỏ)" if y and not x else None
        if k and cur and cur[0] == k:
            cur[2].append(w)
        else:
            if cur:
                lech.append(cur)
            cur = [k, None, [w]] if k else None
    if cur:
        lech.append(cur)
    L = [f"# Đánh giá bộ cắt — {ten}", "", f"Bản tay {tt:.1f}s · máy {tm:.1f}s · **ĐỦ {du:.1%}** (lời tay giữ, máy cũng giữ) · "
         f"**SẠCH {sach:.1%}** (lời máy giữ, tay cũng giữ) · {len(lech)} khúc lệch", ""]
    for k, _, ws in lech:
        s0 = ws[0].get("s", ws[0].get("start")); s1 = ws[-1].get("e", ws[-1].get("end"))
        L.append(f"- {k} {s0:.2f}–{s1:.2f}s: «" + " ".join((w.get("w") or w.get("word")).strip() for w in ws)[:120] + "»")
    (T / "danh-gia.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:3 + 40]))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
