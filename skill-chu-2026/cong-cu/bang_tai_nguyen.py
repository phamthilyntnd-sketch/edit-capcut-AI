# Ảnh timeline tài nguyên CapCut từng video. Chạy: PY -X utf8 bang_tai_nguyen.py <ra.jpg> <thư mục projects> (sửa danh sách VID trong file)
"""Ảnh TIMELINE tài nguyên CapCut dùng trong từng video (chạy dung.py --capcut --chi-spec, đọc spec.json + log)."""
import json, re, subprocess, sys, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
SK = Path(__file__).resolve().parents[2]   # thư mục skill edit-capcut-ai
PY = str(Path.home() / ".claude/skills/edit-capcut-ai/.venv/Scripts/python.exe")
F = SK / "fonts"
fb = lambda n: ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), n)
fs = lambda n: ImageFont.truetype(str(F / "be-vietnam-pro-600.ttf"), n)
OUT = Path(sys.argv[1]); ROOT = Path(sys.argv[2])
VID = [("eyemedi-kb4-chu-kho", "EYEMEDI Kb4 · kính · phong cách sang"),
       ("santav-man-t5-chu-kho", "SANTAV T-5 · mỹ phẩm · phong cách review"),
       ("eyemedi-kb5-chu-kho", "EYEMEDI Kb5 · tròng kính · phong cách vui")]
TRUOC = {k: "Trước: tối đa 2 hiệu ứng cảnh trong 9 kiểu 'mượt' · cảnh trám chỉ có vào/ra ở vài chỗ, không chuyển động trong cảnh · khung người nói xen kẽ 1 / 1.08 cố định" for k in ("eyemedi-kb4-chu-kho", "santav-man-t5-chu-kho", "eyemedi-kb5-chu-kho")}
MAU = {"chu": (255, 214, 0), "chuyen": (255, 120, 90), "hieu": (120, 200, 255), "tram": (150, 230, 140), "khung": (210, 160, 255)}
W = 1900
rows_all = []
for ten, mo in VID:
    P = ROOT / ten
    r = subprocess.run([PY, "-I", "-X", "utf8", str(SK / "scripts" / "dung.py"), str(P), "--capcut", "--chi-spec"],
                       capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT.parent))
    log = r.stdout
    spec = json.loads((P / "spec.json").read_text(encoding="utf-8"))
    total = max(x["start"] + x["duration"] for t in spec["tracks"] for x in t["items"] if x.get("duration"))
    main = next(t["items"] for t in spec["tracks"] if t["name"] == "Hinh chinh")
    chu = re.search(r"Chuyển động chữ theo phong cách: (.+)", log)
    nhan = next((t["items"] for t in spec["tracks"] if t["name"].startswith("Nhan nha")), [])
    nh_all = [x for t in spec["tracks"] if t["name"].startswith("Nhan nha") for x in t["items"]]
    nh_all.sort(key=lambda x: x["start"])
    anims = [a.split(":")[1] for a in chu.group(1).split(", ")] if chu else []
    ev = {"chu": [(x["start"], anims[i] if i < len(anims) else "") for i, x in enumerate(nh_all)]}
    ev["chuyen"] = [(float(t), s) for s, t in []]
    ct = re.findall(r"(b\d+)/(vao|ra):([\w-]+)", (re.search(r"^Chuyển cảnh: (.+)$", log, re.M) or [None, ""])[1] or "")
    tram = next((t["items"] for t in spec["tracks"] if t["name"] == "Canh tram"), [])
    st = {x["ref"]: x for x in tram}
    ev["chuyen"] = [((st[b]["start"] if k == "vao" else st[b]["start"] + st[b]["duration"]) if b in st else 0, s) for b, k, s in ct]
    for o in spec["operations"]:
        if o.get("op") == "transition" and str(o.get("target", "")).startswith("a"):
            i = int(o["target"][1:])
            ev["chuyen"].append((main[i]["start"] + main[i]["duration"], o["slug"]))
    tn = re.search(r"Tài nguyên CapCut theo nội dung: (.+)", log)
    hu = re.findall(r"([\w-]+)@([\d.]+)s\((\w+)\)", tn.group(1)) if tn else []
    ev["hieu"] = [(float(t), f"{s}") for s, t, lo in hu]
    combo = dict(re.findall(r"(b\d+):([\w-]+)", tn.group(1).split("| cảnh trám chuyển động")[1].split("|")[0])) if tn else {}
    ev["tram"] = [(x["start"], combo.get(x["ref"], "vào/ra" if False else "")) for x in tram]
    cg = re.search(r"Cắt ghép theo nội dung \(độ phóng từng đoạn\): (.+)", log)
    zs = cg.group(1).split() if cg else []
    ev["khung"] = [(x["start"], zs[i] if i < len(zs) else "") for i, x in enumerate(main)]
    rows_all.append((ten, mo, total, ev, tram, main))

H = 120 + len(rows_all) * 470
img = Image.new("RGB", (W, H), (13, 13, 16)); d = ImageDraw.Draw(img)
d.text((24, 18), "Tài nguyên CapCut được dùng trong từng video (sau nâng cấp 30/11)", font=fb(34), fill=(255, 255, 255))
d.text((24, 64), "Mỗi dòng là 1 lớp trên timeline CapCut; vạch = chỗ đặt, chữ = tên hiệu ứng có thật trong thư viện CapCut. Đã gắn thật vào project Kb4.",
       font=fs(19), fill=(190, 190, 190))
L, R = 300, W - 40
y = 120
NHAN = [("chu", "Chữ hiện ra"), ("chuyen", "Chuyển cảnh"), ("hieu", "Hiệu ứng cảnh"), ("tram", "Cảnh trám chuyển động"), ("khung", "Khung người nói")]
for ten, mo, total, ev, tram, main in rows_all:
    d.text((24, y), mo, font=fb(26), fill=(255, 255, 255))
    d.text((24, y + 36), TRUOC[ten], font=fs(17), fill=(255, 150, 150))
    sx = lambda t: L + (R - L) * t / total
    yy = y + 76
    for k, lab in NHAN:
        d.text((24, yy + 8), lab, font=fs(18), fill=MAU[k])
        d.rectangle([L, yy + 30, R, yy + 34], fill=(45, 45, 52))
        if k == "tram":
            for x in tram:
                d.rectangle([sx(x["start"]), yy + 24, sx(x["start"] + x["duration"]), yy + 40], fill=(60, 90, 60))
        if k == "khung":
            for i, x in enumerate(main):
                z = float(ev["khung"][i][1] or 1)
                c = (210, 160, 255) if z > 1.001 else (90, 80, 110)
                d.rectangle([sx(x["start"]), yy + 24, sx(x["start"] + x["duration"]) - 2, yy + 40], fill=c)
        last = -999
        for t, s in ev[k]:
            if not s:
                continue
            X = sx(t)
            d.rectangle([X - 2, yy + 20, X + 2, yy + 44], fill=MAU[k])
            off = 0 if X - last > 110 else 22
            d.text((X + 4, yy + 46 + off - 22 if off else yy + 2), s if k != "khung" else f"x{s}", font=fs(14), fill=MAU[k])
            last = X
        yy += 70
    d.text((L, yy - 4), "0s", font=fs(14), fill=(150, 150, 150)); d.text((R - 40, yy - 4), f"{total:.0f}s", font=fs(14), fill=(150, 150, 150))
    y += 470
img.save(OUT, quality=90)
print("ok")
