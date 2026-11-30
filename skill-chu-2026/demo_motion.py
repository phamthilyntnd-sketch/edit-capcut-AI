"""DEMO TEXT MOTION 2026: kiểu chữ thật của edit-capcut-ai (chu.html_kho) + chuyển động của gói TechPro Text & Motion,
theo 16 ngành x 3 phong cách. Ra 1 file HTML chạy trong trình duyệt (chữ động lặp lại)."""
import sys, json, html as H
from pathlib import Path
SK = Path(__file__).resolve().parents[1]   # thư mục skill edit-capcut-ai
# Chạy: PY -X utf8 SK/skill-chu-2026/demo_motion.py <ra.html> <ảnh nền 9:16 .jpg>  (mở file html bằng Chrome)
sys.path.insert(0, str(SK / "scripts"))
import dung, chu, cong_thuc as ct

OUT = Path(sys.argv[1]); NEN = Path(sys.argv[2])      # ảnh nền: 1 file .jpg, hoặc thư mục khung NN.jpg (nhiều video)
DUAN = [Path(x) for x in sys.argv[3:]]                  # (tuỳ chọn) dự án thật: lấy đúng chữ nhấn + khung của video đó
KHUNG = sorted(NEN.glob("*.jpg")) if NEN.is_dir() else [NEN]
BG = KHUNG[0].as_uri()
BO = json.loads((SK / "kho" / "bo-chu-nganh.json").read_text(encoding="utf-8"))["nganh"]
MO = json.loads((SK / "kho" / "chuyen-dong-chu.json").read_text(encoding="utf-8"))
PAL = json.loads((SK / "skill-chu-2026" / "tham-khao" / "palettes.json").read_text(encoding="utf-8"))
TEN = {"my-pham": "Mỹ phẩm", "spa-tham-my": "Spa / thẩm mỹ", "trang-suc": "Trang sức", "thoi-trang": "Thời trang",
       "am-thuc": "Ẩm thực", "do-uong": "Đồ uống", "gia-dung": "Gia dụng", "cong-nghe": "Công nghệ",
       "me-va-be": "Mẹ và bé", "thuc-pham-chuc-nang": "TP chức năng", "du-lich": "Du lịch",
       "bat-dong-san": "Bất động sản", "xe": "Ô tô / xe máy", "giao-duc": "Giáo dục", "tai-chinh": "Tài chính",
       "dich-vu": "Dịch vụ tại nhà"}
MAU = {"my-pham": (["Da khô", "mùa lạnh?"], ["SERUM B5"], ["-30%"]),
       "spa-tham-my": (["Mỏi vai gáy?"], ["GỘI DƯỠNG SINH"], ["199K"]),
       "trang-suc": (["Quà tặng nàng"], ["NHẪN BẠC"], ["2.990K"]),
       "thoi-trang": (["Mặc gì", "đi làm?"], ["ÁO BLAZER"], ["-50%"]),
       "am-thuc": (["Ăn thử", "quán mới"], ["BÚN BÒ"], ["49K"]),
       "do-uong": (["Trà sữa", "mới nè"], ["OOLONG SỮA"], ["MUA 1", "TẶNG 1"]),
       "gia-dung": (["Bếp gọn", "hơn hẳn"], ["NỒI CHIÊN"], ["159K"]),
       "cong-nghe": (["Tai nghe", "300K?"], ["TAI NGHE X1"], ["299K"]),
       "me-va-be": (["Bé ngủ", "ngon hơn"], ["BỈM SIÊU MỎNG"], ["-20%"]),
       "thuc-pham-chuc-nang": (["Ngủ chưa", "đủ giấc?"], ["TRÀ HOA CÚC"], ["TẶNG 1 HỘP"]),
       "du-lich": (["3 ngày", "ở Đà Lạt"], ["HOMESTAY ĐỒI"], ["890K"]),
       "bat-dong-san": (["Căn 2PN", "giá bao nhiêu?"], ["CĂN HỘ A1"], ["2,1 TỶ"]),
       "xe": (["Xe ga", "đáng mua?"], ["XE GA 125"], ["TRẢ GÓP 0%"]),
       "giao-duc": (["Sai 3 lỗi", "này không?"], ["IELTS 6.5"], ["HỌC THỬ 0Đ"]),
       "tai-chinh": (["Lãi suất", "bao nhiêu?"], ["GÓI TIẾT KIỆM"], ["6,5%/NĂM"]),
       "dich-vu": (["Máy lạnh", "kêu to?"], ["VỆ SINH MÁY LẠNH"], ["150K"])}


def nhom(k):
    for g, (ks, _) in ct.PC_NHOM.items():
        if k in ks:
            return g
    return "review"


def accent(m):
    return max(m, key=lambda h: max(int(h[i:i + 2], 16) for i in (1, 3, 5)) - min(int(h[i:i + 2], 16) for i in (1, 3, 5)))


def layer(tt, chu_, top, mau, ho, dur, delay, lab):
    inner = chu.html_kho({"kho": tt, "chu": chu_}, mau=mau).replace("top:40px", f"top:{top}px")
    return (f'<div class="ly" data-ho="{ho}" data-dur="{dur}" data-delay="{delay}" title="{H.escape(lab)}">{inner}</div>')


# khung nền gần nội dung ngành nhất trong footage có sẵn (mã khung trong thư mục nền); thiếu -> xoay vòng
NEN_NGANH = {"my-pham": ["20", "26", "27"], "spa-tham-my": ["07", "21", "28"], "trang-suc": ["15", "17", "03"],
             "thoi-trang": ["16", "09", "08"], "am-thuc": ["29", "22", "24"], "do-uong": ["22", "06", "21"],
             "gia-dung": ["25", "04", "29"], "cong-nghe": ["11", "12", "18"], "me-va-be": ["21", "23", "20"],
             "thuc-pham-chuc-nang": ["24", "26", "20"], "du-lich": ["19", "01", "06"], "bat-dong-san": ["01", "19", "09"],
             "xe": ["19", "14", "05"], "giao-duc": ["13", "10", "05"], "tai-chinh": ["05", "10", "13"],
             "dich-vu": ["02", "10", "12"]}
TEN_KHUNG = {k.stem: k for k in KHUNG}
_vong = [0]


def nen(ma=None):
    if ma and ma in TEN_KHUNG:
        return TEN_KHUNG[ma].as_uri()
    _vong[0] += 1
    return KHUNG[_vong[0] % len(KHUNG)].as_uri()


tiles = []
# 1) 10 họ chuyển động trên cùng 1 chữ
for ho, v in MO["ho"].items():
    if ho == "exit":
        continue
    body = layer("TT28", ["Đừng bỏ lỡ", "ưu đãi này"], 300, "#FFD600", ho, 0.6, 0.3, ho)
    body += layer("TT45", ["199K"], 1250, None, ho, 0.4, 1.0, ho)
    tiles.append(("motion", f"{v['ten']} · {ho}", f"CapCut gần nhất: {v['capcut'] or '—'} · tiếng: {v['tieng'] or '—'}", body, nen("16")))
# 2) 16 ngành x 3 phong cách
for ng, ds in BO.items():
    hk, sp, gia = MAU[ng]
    for j, (k, pc) in enumerate(ds.items()):
        g = nhom(k); mm = MO["nhom"][g]; acc = accent(pc["mau"])
        vg = "uu_dai" if not any(c.isdigit() for c in gia[0]) or "%" in gia[0] else "gia"
        body = (layer(pc["hook"][0], hk, 260, acc, *mm["hook"], 0.3, "hook")
                + layer(pc["ten_sp"][0], sp, 1150, acc, *mm["ten_sp"], 1.3, "ten_sp")
                + layer(pc[vg][0], gia, 1330, acc, *mm[vg], 2.1, vg))
        sub = f"{pc['hook'][0]} {mm['hook'][0]} · {pc['ten_sp'][0]} {mm['ten_sp'][0]} · {pc[vg][0]} {mm[vg][0]}"
        tiles.append((ng, f"{TEN[ng]} · {pc['ten']}", f"nhóm {g} · {sub}", body, nen((NEN_NGANH.get(ng) or [None] * 3)[j])))
# 3) VIDEO THẬT: chữ nhấn đúng như dự án đã viết, kiểu + phong cách skill tự chọn, khung lấy đúng giây câu đó
import subprocess, thuong_hieu as th
for P in DUAN:
    try:
        cfg = json.loads((P / "cau-hinh.json").read_text(encoding="utf-8")); TH = th.tai_thuong_hieu(P)
        for n in cfg.get("nhan", []):
            n.pop("kho", None)
        cfg.pop("phong_cach_chu", None)
        cfg, _ = ct.ap(cfg, TH, P, in_ra=False, ghi=False)
    except Exception as e:
        print("bỏ", P.name, e); continue
    nh = sorted([n for n in cfg.get("nhan", []) if n.get("kho") and n.get("chu")], key=lambda n: float(n.get("sau", 0)))
    if not nh:
        continue
    pk = cfg.get("phong_cach_chu") or ""; g = nhom(pk); mm = MO["nhom"][g]
    chon = [nh[0], nh[len(nh) // 2], nh[-1]] if len(nh) >= 3 else nh
    for j, n in enumerate(chon):
        t = float(n.get("sau", 0)) + 0.6
        anh = OUT.parent / "nen" / f"{P.name}-{t:.1f}.jpg"
        anh.parent.mkdir(exist_ok=True)
        if not anh.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(P / "raw" / cfg["aroll"]), "-frames:v", "1",
                            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", str(anh)])
        vai = ct.vai_chu(n, n is nh[0], TH)
        ho, du = mm.get(vai, mm["y"])
        top = 260 if (n.get("vi_tri") == "tren" or vai == "hook" or j == 0) else 1150
        body = layer(n["kho"], n["chu"], top, "#FFD600", ho, du, 0.4, vai)
        tiles.append(("video", f"{P.name} · giây {float(n.get('sau', 0)):.1f}",
                      f"tự chọn: {pk or 'tiktok'} ({g}) · {n['kho']} · vai {vai} · {ho} {du}s"
                      + (f" · câu {n['loai']}" if n.get("loai") else ""), body, anh.as_uri()))

KF = json.dumps({k: v["keyframes"] for k, v in MO["ho"].items()})
cards = "".join(
    f'<figure class="card" data-ng="{ng}"><div class="ph"><div class="stage" style="background-image:url(\'{bg}\')">{b}</div></div>'
    f'<figcaption><b>{H.escape(t)}</b><span>{H.escape(s)}</span></figcaption></figure>' for ng, t, s, b, bg in tiles)
nav = ('<button data-f="all" class="on">Tất cả</button>' + ('<button data-f="video">Video thật</button>' if DUAN else '')
       + '<button data-f="motion">10 chuyển động</button>') + "".join(
    f'<button data-f="{ng}">{TEN[ng]}</button>' for ng in BO)
page_css = """
body{margin:0;background:#0d0d10!important;color:#eee;font-family:'Be Vietnam Pro';overflow:auto!important;width:auto!important;height:auto!important}
header{position:sticky;top:0;z-index:9;background:#0d0d10ee;padding:14px 16px 10px;border-bottom:1px solid #222}
header h1{font-size:20px;margin:0 0 4px;font-weight:800}header p{margin:0 0 10px;font-size:13px;color:#aaa;font-weight:500}
nav{display:flex;flex-wrap:wrap;gap:6px}nav button{font:600 12px 'Be Vietnam Pro';background:#1d1d22;color:#ddd;border:1px solid #333;border-radius:20px;padding:5px 11px;cursor:pointer}
nav button.on{background:#FFD600;color:#111;border-color:#FFD600}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;padding:16px}
.card{margin:0;background:#17171b;border-radius:12px;overflow:hidden}
.ph{position:relative;width:100%;aspect-ratio:9/16;overflow:hidden}
.stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;background-size:cover;background-position:center;filter:none}
.stage::after{content:'';position:absolute;inset:0;background:rgba(0,0,0,.18)}
.ly{position:absolute;inset:0;z-index:2}.ly>.t{will-change:transform,opacity,filter}
figcaption{padding:8px 10px 10px;font-size:12px;line-height:1.35}figcaption b{display:block;font-size:13px;font-weight:800}
figcaption span{color:#8fd18f;font-weight:500}
"""
page_js = """
const KF=__KF__;
function frames(ho){return KF[ho].map(k=>{const o={offset:k.t};const tf=[];
 if(k.dy!==undefined)tf.push(`translateY(${k.dy}px)`);if(k.scale!==undefined)tf.push(`scale(${k.scale})`);
 if(k.scale_x!==undefined)tf.push(`scaleX(${k.scale_x})`);if(k.rotation!==undefined)tf.push(`rotate(${k.rotation}deg)`);
 if(tf.length)o.transform=tf.join(' ');if(k.opacity!==undefined)o.opacity=k.opacity;if(k.blur!==undefined)o.filter=`blur(${k.blur}px)`;return o;});}
function fit(){document.querySelectorAll('.ph').forEach(p=>{p.firstChild.style.transform=`scale(${p.clientWidth/1080})`;});}
function play(){document.querySelectorAll('.card:not([hidden]) .ly').forEach(l=>{const t=l.firstElementChild;if(!t)return;
 const ho=l.dataset.ho,d=+l.dataset.dur*1000,dl=+l.dataset.delay*1000;t.getAnimations().forEach(a=>a.cancel());
 t.style.transformOrigin='50% 40px';
 if(ho==='float'){t.animate(frames('fade'),{duration:300,delay:dl,fill:'both'});t.animate(frames('float'),{duration:1600,delay:dl,iterations:3,easing:'ease-in-out',composite:'add'});}
 else t.animate(frames(ho),{duration:d,delay:dl,easing:'cubic-bezier(.2,.8,.2,1)',fill:'both'});
 t.animate(frames('exit'),{duration:250,delay:4300,easing:'ease-in',fill:'forwards',composite:'replace'});});}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('on',x===b));
 const f=b.dataset.f;document.querySelectorAll('.card').forEach(c=>c.hidden=!(f==='all'||c.dataset.ng===f));fit();play();});
window.addEventListener('resize',fit);
document.fonts.ready.then(()=>{fit();play();setInterval(play,5000);});
""".replace("__KF__", KF)
body = (f"<header><h1>Demo chữ + chuyển động 2026 — TechPro</h1><p>Kiểu chữ thật của edit-capcut-ai (45 kiểu, 31 font đủ dấu) "
        f"× chuyển động gói TechPro Text &amp; Motion (10 họ) × 16 ngành, 3 phong cách / ngành. Chữ lặp lại mỗi 5 giây.</p>"
        f"<nav>{nav}</nav></header><main>{cards}</main><script>{page_js}</script>")
doc = dung.html_page(body).replace("</head>", f"<style>{page_css}</style></head>", 1)
OUT.write_text(doc, encoding="utf-8")
print("ok", len(tiles), OUT)
