# Ảnh KHO TEXT (đủ kiểu TT). Chạy: PY -X utf8 demo_kho.py <thư mục ra> <thư mục khung NN.jpg>
"""Ảnh demo KHO TEXT: đủ 45 kiểu TT của edit-capcut-ai, vẽ bằng bộ chữ thật, trên khung của nhiều video."""
import sys, json
from pathlib import Path
SK = Path(__file__).resolve().parents[2]   # thư mục skill edit-capcut-ai
sys.path.insert(0, str(SK / "scripts"))
import dung, chu
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NEN = sorted(Path(sys.argv[2]).glob("[0-9][0-9].jpg"))
NEN = [n for n in NEN if n.stem not in ("00", "18")]          # bỏ khung đen / mờ
K = json.loads((SK / "kho" / "kieu-tiktok.json").read_text(encoding="utf-8"))["kieu"]
MAU = {"TT01": ["Đeo cả ngày", "vẫn nhẹ tênh"], "TT02": ["Tư vấn chọn", "khung kính"], "TT03": ["Trả lời @linh:", "có ship toàn quốc"],
       "TT04": ["Tinh tế", "trong từng chi tiết"], "TT05": ["Mê quá đi", "đeo là thích"], "TT06": ["Gọng", "TITANIUM"],
       "TT07": ["SIÊU NHẸ"], "TT08": ["Xinh xỉu", "luôn nè"], "TT09": ["199K"], "TT10": ["ƯU ĐÃI", "tặng gọng bất kỳ"],
       "TT11": ["TOP 3", "gọng đáng mua"], "TT12": ["Nhẹ. Bền. Đẹp."], "TT13": ["TẬP 2", "chọn kính đúng"],
       "TT14": ["Đeo kính", "đau sống mũi?"], "TT15": ["SERUM B5"], "TT16": ["ĐỪNG MUA", "KHI CHƯA XEM"],
       "TT17": ["SALE SỐC", "chỉ hôm nay"], "TT18": ["Lưu ý:", "đọc kỹ thành phần"], "TT19": ["Bé thích", "lắm luôn"],
       "TT21": ["BỘ SƯU TẬP", "Thu Đông 2026"], "TT22": ["Lấp lánh", "mỗi ngày"], "TT24": ["Xinh xỉu", "luôn nè"],
       "TT25": ["Gọng titanium", "SIÊU NHẸ"], "TT26": ["LỌC 99%", "ánh sáng xanh"], "TT27": ["Góc nhỏ", "xinh xắn"],
       "TT28": ["Đừng bỏ lỡ", "trận này"], "TT29": ["Tin nóng hôm nay"], "TT30": ["Học 5 phút", "mỗi ngày"],
       "TT31": ["Mềm mại cho bé"], "TT32": ["thư giãn sau", "ngày dài"], "TT33": ["Trà sữa", "mới nè"],
       "TT34": ["Bánh flan", "ngon mê ly"], "TT35": ["mẹo nhỏ:", "rửa bằng giấm"], "TT36": ["Câu chuyện", "của chị Lan"],
       "TT37": ["Tinh tế", "vượt thời gian"], "TT38": ["BST mới", "Thu Đông"], "TT39": ["Lẩu bò", "nhúng giấm"],
       "TT40": ["Tăng tốc", "0–100 km/h"], "TT41": ["Tối giản", "mỗi ngày"], "TT42": ["Ăn là ghiền", "luôn á"],
       "TT43": ["Bé thích", "lắm luôn"], "TT44": ["chỉ còn", "199K"], "TT45": ["49K"], "TT46": ["Lãi suất", "6,5% / năm"],
       "TT47": ["Rạng rỡ", "mỗi ngày"]}
ma = [k for k in K if k in MAU]
ACC = ["#FF5C8A", "#FFD600", "#22C3E6", "#8BD450", "#FF8A3D"]
jobs = [(k, chu.html_kho({"kho": k, "chu": MAU[k]}, mau=ACC[i % len(ACC)]).replace("top:40px", "top:330px")) for i, k in enumerate(ma)]
dung.render_pngs(jobs, OUT)
F = SK / "fonts"
fb = ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), 26); fs = ImageFont.truetype(str(F / "be-vietnam-pro-600.ttf"), 19)
fh = ImageFont.truetype(str(F / "be-vietnam-pro-800.ttf"), 34)
TW, TH_ = 360, 560          # cắt phần trên khung (chữ ở trên đầu) để chữ to, dễ xem
tiles = []
for i, k in enumerate(ma):
    bg = ImageEnhance.Brightness(Image.open(NEN[(i * 3) % len(NEN)]).convert("RGB").resize((1080, 1920))).enhance(0.9)
    im = Image.open(OUT / f"{k}.png").convert("RGBA"); bg.paste(im, (0, 0), im)
    fr = bg.crop((0, 120, 1080, 120 + 1680 * 0 + 1680)).resize((TW, int(TW * 1680 / 1080)))
    fr = fr.crop((0, 0, TW, TH_))
    t = Image.new("RGB", (TW, TH_ + 78), (24, 24, 28)); t.paste(fr, (0, 0)); d = ImageDraw.Draw(t)
    d.text((10, TH_ + 6), f"{k} · {K[k]['ten']}"[:28], font=fb, fill=(255, 255, 255))
    d.text((10, TH_ + 44), f"{K[k]['font'].rsplit('.', 1)[0]} · {K[k].get('dung', '')}"[:40], font=fs, fill=(140, 220, 140))
    tiles.append(t)
per = 15
for s in range(0, len(tiles), per):
    part = tiles[s:s + per]; rows = (len(part) + 4) // 5
    sheet = Image.new("RGB", (5 * TW + 6 * 12, rows * (TH_ + 90) + 80), (12, 12, 14))
    ImageDraw.Draw(sheet).text((14, 20), f"KHO TEXT edit-capcut-ai — {len(tiles)} kiểu chữ, 31 font đủ dấu tiếng Việt (phần {s // per + 1}/{(len(tiles) + per - 1) // per})",
                               font=fh, fill=(255, 255, 255))
    for i, t in enumerate(part):
        sheet.paste(t, (12 + (i % 5) * (TW + 12), 76 + (i // 5) * (TH_ + 90)))
    sheet.save(OUT.parent / f"KHO-TEXT-{s // per + 1}.jpg", quality=90)
print("ok", len(tiles))
