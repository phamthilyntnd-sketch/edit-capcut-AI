"""ĐA DẠNG BẰNG TÀI NGUYÊN CAPCUT (30/11/2026 — người dùng: "dùng nguồn tài nguyên của CapCut để đẩy sự đa dạng cho
video hơn nữa"). Trước đây skill khoá rất chặt (9 hiệu ứng cảnh "mượt", tối đa 2; cảnh trám không hoạt ảnh; chữ không
hiệu ứng lặp) -> video nào cũng gần giống nhau. Module này lên KẾ HOẠCH dùng kho CapCut có sẵn (kho/capcut.json — 311
hiệu ứng cảnh, 59 hiệu ứng người, 51 hiệu ứng chữ lặp, 93 hoạt ảnh kết hợp cho video), theo:
  · NỘI DUNG câu đang nói (noi-dung.json): giá / ưu đãi -> lấp lánh, kim tuyến · thương hiệu -> vệt sáng, hào quang ·
    mở đầu / câu hỏi -> phóng ống kính, lấy nét · so sánh -> chia khung · kêu gọi -> tim, sao · cảm nhận -> ánh nắng, bướm
  · NHÓM PHONG CÁCH chữ (bán hàng / review / chuyên gia / sang / vui): số lượng + độ "mạnh" của hiệu ứng
  · luôn giữ luật cũ: không chớp / rung / nhấp nháy / nhiễu, không hiệu ứng trong 1s đầu, cách nhau >= 3s.
Mỗi video chọn khác nhau (theo tên dự án) nên video sau không giống video trước.
Tắt từng phần trong cau-hinh: "capcut_hieu_ung_canh": false · "capcut_cam_tram": false · "capcut_chu_lap": true (chưa chạy được với capcut-cli hiện tại) ·
"capcut_hieu_ung_nguoi": false.
"""
import hashlib, json, re
from pathlib import Path

SK = Path(__file__).resolve().parents[1]
CAM = r"flash|strobe|shake|blink|flicker|glitch|noise|jitter|tv|vhs|camcorder|1998|70s|distort|invisible|bad-|snow-glitch|" \
      r"xsignal|chromatic|warning|explosion|lightning|black-|torn|paper|fold|old|grain|dark|fisheye|spinning|vortex|" \
      r"quick-math|question|oh-my|xmas|snow|rain|binoculars|delay|unreal|jittered|edgy|level|develop|reversal|film-frame|" \
      r"white-out|low-exposure|cold-lab|screens|split-screen|mirror|circuit|bw|alt-|cartoon|painting|dot-|striped|energy"
# hiệu ứng cảnh theo loại câu (regex trên slug, chỉ trong kho thật)
CANH_NOI_DUNG = {
    "gia": r"gold-sparkles|sparkle-spiral|gold-dust|rainbow-sparkle|spark$|spark-2|gold-sequins|confetti",
    "uu_dai": r"confetti|gold-sequins|sparkle-spiral|gold-sparkles|star-rain|super-like",
    "thuong_hieu": r"leak|gleam|halo|glowburst|light-leak|backlit|ethereal|iridescent|luminance|angel",
    "mo_dau": r"zoom-lens|camera-focus|rotary-focus|diamond-zoom|magnifying|blurry-focus|mini-zoom",
    "cau_hoi": r"zoom-lens|camera-focus|magnifying|heart-magnifier|rotary-focus",
    "so_sanh": r"dual-screens|three-screens|blinds|window|wipe-board",
    "cta": r"pink-hearts|heart-kisses|mini-stars|starry|super-like|radiating-love",
    "loi_ich": r"sun$|soft$|soft-rose|mist|hazy|tree-shade|sunset|butterfl|feathers|cherry",
    "cam_nhan": r"soft-rose|butterfly|cherry-blossom|pink-hearts|heart-kisses|sunset",
    "chi_tiet": r"gleam|mini-stars|halo|sharpen-edges|backlit-focus|constellation",
    "danh_sach": r"pulse|throb|heartbeat|ripple",
}
# nhóm nào được dùng loại câu nào (sang: chỉ ánh sáng / lấy nét; vui: dùng cả tim, kim tuyến)
NHOM_DUNG = {
    "ban": ["gia", "uu_dai", "cta", "mo_dau", "thuong_hieu", "chi_tiet", "so_sanh"],
    "vui": ["cta", "cam_nhan", "loi_ich", "uu_dai", "gia", "mo_dau", "danh_sach"],
    "review": ["mo_dau", "cau_hoi", "so_sanh", "chi_tiet", "gia", "uu_dai", "loi_ich"],
    "chuyen": ["chi_tiet", "mo_dau", "cau_hoi", "so_sanh", "thuong_hieu", "danh_sach"],
    "sang": ["thuong_hieu", "chi_tiet", "loi_ich", "mo_dau"],
}
SO_HIEU_UNG = {"ban": 5, "vui": 5, "review": 4, "chuyen": 3, "sang": 3}
# hoạt ảnh KẾT HỢP cho cảnh trám (chuyển động trong suốt cảnh — kiểu Ken Burns / nảy nhẹ)
CAM_TRAM = {
    "ban": ["zoom-1", "enlarge-and-bounce", "zoom-2", "right-zoom", "left-zoom", "bounce-1"],
    "vui": ["bounce-1", "sway-in", "pendulum-1", "slide-and-wave", "yoyo-1", "enlarge-and-bounce"],
    "review": ["zoom-1", "pan-right", "pan-left", "zoom-2", "sway-in"],
    "chuyen": ["pan-right", "zoom-1", "pan-left", "zoom-2", "3-d-card-1"],
    "sang": ["zoom-1", "pan-left", "zoom-2", "pan-right"],
}
# hiệu ứng LẶP cho chữ quan trọng (giá / ưu đãi / CTA / tên thương hiệu) — thay cho hiệu ứng vào của chữ đó
CHU_LAP = {
    "ban": {"gia": ["jiggly", "pulse", "jump"], "uu_dai": ["jiggle", "pulse", "random-bounce"], "cta": ["pulse", "jump"]},
    "vui": {"gia": ["jump", "dance", "jiggly"], "uu_dai": ["dance", "random-bounce", "wobble"], "cta": ["jump", "wobble-2"],
            "ten_sp": ["wave", "wave-2"]},
    "review": {"gia": ["pulse", "jiggle"], "uu_dai": ["pulse", "jump"], "cta": ["pulse"]},
    "chuyen": {"gia": ["pulse"], "uu_dai": ["pulse"]},
    "sang": {"ten_sp": ["flare"], "gia": ["flare"]},
}
# hiệu ứng NGƯỜI (bám người trong khung) — chỉ nhóm vui / bán hàng, 1 lần, ở câu cảm nhận / kêu gọi
NGUOI = {"vui": ["heart-background", "star-trails", "bubbles-2", "club-hearts", "loving-gaze", "starlight"],
         "ban": ["starlight", "aura", "halo", "light-trails"]}


def _kho():
    return json.loads((SK / "kho" / "capcut.json").read_text(encoding="utf-8"))


def _xep(ds, hat):
    return sorted(ds, key=lambda s: hashlib.md5((hat + s).encode()).hexdigest())


def ke_hoach(cfg, nhom, nd, m, nhans, broll, total, hat):
    """-> dict: hieu_ung [{slug, at, dur, ly_do}], tram {ref: combo}, chu_lap {ten chữ: slug}, nguoi [{slug, at, dur}]"""
    kho = _kho()
    out = {"hieu_ung": [], "tram": {}, "chu_lap": {}, "nguoi": []}
    if not nhom:
        return out
    # 1) hiệu ứng cảnh theo câu
    if cfg.get("capcut_hieu_ung_canh", True) is not False and nd:
        co = {x["slug"] for x in kho.get("hieu_ung_canh", []) if not x.get("pro")}
        da, dung_slug = [], set()
        dem = {}
        for c in nd:
            lo = c["loai"]
            if lo not in NHOM_DUNG[nhom] or lo not in CANH_NOI_DUNG:
                continue
            try:
                t = float(m(c["a"], "start"))
            except Exception:
                continue
            if t < 1.0 or t > total - 1.0 or any(abs(t - u) < 3.0 for u in da):
                continue
            if any(b["start"] - 0.1 <= t <= b["start"] + b["duration"] for b in broll) and lo not in ("chi_tiet", "gia", "uu_dai"):
                continue                     # cảnh trám đang phủ: chỉ giữ hiệu ứng cho câu sản phẩm / giá
            hop = _xep([s for s in co if re.search(CANH_NOI_DUNG[lo], s) and not re.search(CAM, s) and s not in dung_slug
                        and not (nhom in ("sang", "chuyen") and re.search(r"butterfl|feather|cherry|heart|confetti|kiss", s))],
                       hat + lo)
            if not hop:
                continue
            s = hop[dem.get(lo, 0) % len(hop)]
            dem[lo] = dem.get(lo, 0) + 1
            dung_slug.add(s); da.append(t)
            out["hieu_ung"].append({"slug": s, "at": round(t, 3), "dur": 1.2 if nhom != "sang" else 1.6, "ly_do": lo})
            if len(out["hieu_ung"]) >= int(cfg.get("hieu_ung_toi_da_dd", SO_HIEU_UNG[nhom])):
                break
    # 2) cảnh trám có chuyển động suốt cảnh (chỉ cảnh không có hoạt ảnh vào / ra riêng)
    if cfg.get("capcut_cam_tram", True) is not False:
        co = {x["slug"] for x in kho.get("video_ket_hop", [])}
        ds = [s for s in CAM_TRAM[nhom] if s in co]
        j = 0
        for b in sorted(broll, key=lambda b: b["start"]):
            if b.get("vao") or b.get("ra") or b["duration"] < 1.8 or not ds:
                continue
            out["tram"][b["ref"]] = ds[(j + int(hashlib.md5(hat.encode()).hexdigest(), 16)) % len(ds)]
            j += 1
    # 3) chữ quan trọng có hiệu ứng lặp
    # capcut-cli 0.33.1 bỏ qua --combo của text-anim (đã thử 30/11: chỉ gắn vào / ra) -> TẮT mặc định; bật lại khi CLI hỗ trợ
    if cfg.get("capcut_chu_lap", False):
        co = {x["slug"] for x in kho.get("chu_lap", [])}
        bang = CHU_LAP.get(nhom, {})
        dem = {}
        for n in nhans:
            vai = n.get("vai") or ""
            lo = n.get("loai") or ""
            khoa = vai if vai in bang else lo if lo in bang else None
            if not khoa or n["b"] - n["a"] < 1.2:
                continue
            ds = [s for s in bang[khoa] if s in co]
            if ds:
                out["chu_lap"][n["name"]] = ds[dem.get(khoa, 0) % len(ds)]
                dem[khoa] = dem.get(khoa, 0) + 1
    # 4) hiệu ứng người: 1 lần
    if cfg.get("capcut_hieu_ung_nguoi", True) is not False and nhom in NGUOI and nd:
        co = {x["slug"] for x in kho.get("hieu_ung_nguoi", [])}
        ds = _xep([s for s in NGUOI[nhom] if s in co], hat + "ng")
        for c in nd:
            if c["loai"] in ("cam_nhan", "cta", "loi_ich") and ds:
                try:
                    t = float(m(c["a"], "start"))
                except Exception:
                    continue
                if 1.0 < t < total - 1.5 and not any(b["start"] - 0.1 <= t <= b["start"] + b["duration"] for b in broll) \
                        and not any(abs(t - e["at"]) < 2.0 for e in out["hieu_ung"]):
                    out["nguoi"].append({"slug": ds[0], "at": round(t, 3), "dur": 1.5})
                    break
    return out
