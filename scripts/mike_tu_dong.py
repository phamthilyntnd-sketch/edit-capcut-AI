"""TỰ GỌI MIKE (điểm nhấn) — 30/11/2026, người dùng: "tự gọi Mike, không cần chỉnh gì".
GỌI Mike đã cài trên máy (~/.claude/skills/edit-video-mike-2, bản quyền của chính người dùng máy đó), KHÔNG chép file /
mã / thiết kế Mike vào skill này. Máy không có Mike -> in "MIKE: không có trên máy" và thôi (dựng CapCut như thường).

  PY -I -X utf8 SK/scripts/mike_tu_dong.py chuan_bi projects/<du-an>
      1. chọn 2–3 câu đắt giá từ noi-dung.json (mở đầu > thương hiệu > lợi ích; KHÔNG câu chi tiết sản phẩm)
      2. dung.py --mike-edl -> mike-edl.json (đúng các đoạn giữ trong những câu đó)
      3. tạo dự án Mike nhỏ projects/<du-an>/mike-tu-dong: chép template CỦA MIKE ĐÃ CÀI (theo hướng dẫn của Mike),
         takes.py với clip A-roll, edl.json = mike-edl.json
      4. in các bước Mike còn lại (Claude làm theo SKILL.md của Mike, không hỏi người dùng)
  PY -I -X utf8 SK/scripts/mike_tu_dong.py ghep projects/<du-an>
      khi Mike đã render xong -> ghi "mike_diem_nhan" vào cau-hinh.json (sao lưu) -> dựng lại bằng dung.py
"""
import json, shutil, subprocess, sys, time
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
MIKE = Path.home() / ".claude" / "skills" / "edit-video-mike-2"
UU = {"mo_dau": 0, "cau_hoi": 0, "thuong_hieu": 1, "loi_ich": 2}


def co_mike():
    return (MIKE / "SKILL.md").exists() and (MIKE / "template").exists()


def py_mike():
    try:
        return json.loads((MIKE / "machine.json").read_text(encoding="utf-8"))["python"]
    except Exception:
        return str(MIKE / ".venv" / "Scripts" / "python.exe")


def chon_cau(nd, toi_da=3):
    ds, da = [], set()
    for x in sorted([x for x in nd if x["loai"] in UU and x["b"] - x["a"] >= 1.5], key=lambda x: (UU[x["loai"]], x["a"])):
        k = "mo_dau" if x["loai"] == "cau_hoi" else x["loai"]
        if k in da and k != "loi_ich":
            continue
        da.add(k); ds.append(x)
        if len(ds) >= toi_da:
            break
    return sorted(ds, key=lambda x: x["a"])


def chuan_bi(P):
    if not co_mike():
        print("MIKE: không có trên máy -> bỏ qua điểm nhấn Mike, dựng CapCut như thường")
        return 0
    cfg = json.loads((P / "cau-hinh.json").read_text(encoding="utf-8"))
    if cfg.get("mike") is False:
        print("MIKE: cau-hinh \"mike\": false -> bỏ qua")
        return 0
    if not (P / "noi-dung.json").exists():
        subprocess.run([sys.executable, "-I", "-X", "utf8", str(SK / "scripts" / "noi_dung.py"), str(P)])
    nd = json.loads((P / "noi-dung.json").read_text(encoding="utf-8"))
    cau = chon_cau(nd)
    if not cau:
        print("MIKE: không có câu hợp làm điểm nhấn -> bỏ qua")
        return 0
    spans = ",".join(f"{x['a'] - 0.1:.2f}-{x['b'] + 0.15:.2f}" for x in cau)
    print("MIKE điểm nhấn:", "; ".join(f"{x['a']:.1f}s {x['loai']}: {x['text'][:40]}" for x in cau))
    subprocess.run([sys.executable, "-I", "-X", "utf8", str(SK / "scripts" / "dung.py"), str(P), "--mike-edl", spans],
                   check=True)
    M = P / "mike-tu-dong"
    M.mkdir(exist_ok=True)
    for f in (MIKE / "template").iterdir():          # template của Mike đã cài, chép vào dự án theo đúng hướng dẫn Mike
        dst = M / f.name
        if not dst.exists():
            (shutil.copytree if f.is_dir() else shutil.copy2)(f, dst)
    aroll = P / "raw" / cfg["aroll"]
    if not (M / "script.txt").exists():
        print("Mike takes.py (phiên âm, vài phút)…")
        r = subprocess.run([py_mike(), "-X", "utf8", str(MIKE / "scripts" / "takes.py"), str(M), str(aroll)])
        if r.returncode:
            print("MIKE: takes.py lỗi -> bỏ qua điểm nhấn Mike (dựng CapCut như thường)")
            return 1
    # clip id takes.py đặt cho A-roll (thường c1)
    try:
        src = json.loads((M / "sources.json").read_text(encoding="utf-8"))
        cid = next((k for k, v in src.items() if Path(v).name == aroll.name), next(iter(src)))
    except Exception:
        cid = "c1"
    edl = json.loads((P / "mike-edl.json").read_text(encoding="utf-8"))
    for e in edl:
        e["clip"] = cid
    (M / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"""MIKE: đã chuẩn bị {M}
Bước tiếp (Claude làm theo SKILL.md của Mike, KHÔNG chọn lại edl.json, KHÔNG hỏi người dùng):
  1. {py_mike()} {MIKE / 'scripts' / 'run.py'} "{M}" aroll   (chạy nền) -> wait.py ... aroll
  2. work/lines.json chỉ các câu trên -> storyboard.py -> build.py: Reel(place='top'), KHÔNG locked_on (khung vuông mặt),
     KHÔNG cảnh phủ kín khung ở câu chi tiết sản phẩm, chữ trên đầu / sau đầu, biển LED cho tên thương hiệu
  3. render: run.py "{M}" final renders/mike-tu-dong-v1-raw.mp4 (chạy nền) -> wait.py ... final
  4. {sys.executable} -I -X utf8 {SK / 'scripts' / 'mike_tu_dong.py'} ghep "{P}"   rồi dựng lại dung.py""")
    return 0


def ghep(P):
    M = P / "mike-tu-dong"
    rd = sorted((M / "renders").glob("*.mp4"), key=lambda f: f.stat().st_mtime) if (M / "renders").exists() else []
    if not rd:
        print("MIKE: chưa có bản render trong", M / "renders")
        return 1
    f = P / "cau-hinh.json"
    cfg = json.loads(f.read_text(encoding="utf-8"))
    shutil.copy2(f, P / f"cau-hinh.truoc-mike-{time.strftime('%Y%m%d-%H%M%S')}.json")
    cfg["mike_diem_nhan"] = [str(M).replace("\\", "/")]
    f.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("MIKE: đã ghi mike_diem_nhan ->", M, "· dựng lại: dung.py", P)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    viec, P = sys.argv[1], Path(sys.argv[2]).resolve()
    sys.exit(chuan_bi(P) if viec == "chuan_bi" else ghep(P) if viec == "ghep" else 2)
