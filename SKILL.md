---
name: edit-capcut-ai
description: Dựng video bán hàng / review / KOC dọc 9:16 từ footage thô (1 clip người nói + vài clip cảnh trám sản phẩm) thành PROJECT CAPCUT SỬA ĐƯỢC + MP4 xem thử, theo hồ sơ thương hiệu (màu, logo, nút kêu gọi, nhãn pháp lý, từ cấm). Tự cắt vấp, chọn đoạn cảnh trám đẹp, chữ nhấn là chữ CapCut thật né người & sản phẩm, nhận diện nội dung từng câu để chọn phong cách chữ theo ngành (45 kiểu, 1.200 font đủ dấu kèm sẵn trong skill: Google OFL + UTM), chuyển động chữ, màu chữ nổi trên nền, cắt ghép đổi khung, chuyển cảnh + hiệu ứng cảnh + cảnh trám chuyển động từ thư viện CapCut, tiếng nhấn, giữ nguyên giọng và màu gốc (V2), kiểm luật quảng cáo, cập nhật TẠI CHỖ project đang góp ý. Dùng khi nói "dựng video này trong CapCut", "edit video bán hàng", "làm video KOC/review cho <thương hiệu>", "sửa lại project <tên>", hoặc /edit-capcut-ai.
---

# Edit video bán hàng thành project CapCut (edit-capcut-ai) — PHIÊN BẢN V2

> **V2 (17/11/2026)** — theo góp ý dựng thật: **KHÔNG chỉnh màu / làm đẹp** (chỉnh màu làm trong CapCut) · **KHÔNG lọc âm** (giữ giọng gốc, chỉ chỉnh to/nhỏ không vượt đỉnh) · **cảnh trám ÍT mà CHẤT** (≥ 4s, có nội dung, ~1 cảnh / 9s, bỏ cảnh điểm thấp) · **xếp cảnh theo kịch bản / nội dung** (khớp lời, theo thứ tự quay).

Đầu vào: 1 thư mục footage (1 clip người nói = A-roll, vài clip cận sản phẩm/minh hoạ = cảnh trám), kịch bản/brief (nếu có).
Đầu ra: project CapCut (chữ, chuyển cảnh, hiệu ứng, tiếng nhấn sửa được) + `<MÃ>_thumbnail.png` (+ `<MÃ>_FINAL.mp4` xem thử chỉ khi được yêu cầu).

Cách làm việc với người dùng: **hỏi hết 1 lần ngay đầu, sau đó làm tới xong không hỏi nữa.** Trả lời tiếng Việt, ngắn, không thuật ngữ.

## TOÀN BỘ NÂNG CẤP 20–30/11/2026 — MẶC ĐỊNH BẬT, TỰ CHẠY KHI `dung.py` DỰNG
Không cần gọi skill khác. Mỗi lần dựng, đọc các dòng log sau để biết skill đã chọn gì (ghi vào `nhat-ky.md`):

| # | Việc | Dòng log | Tắt bằng (cau-hinh) | Chi tiết |
|---|---|---|---|---|
| 1 | Nhận diện loại từng câu (mở đầu, giá, chi tiết SP…) → `noi-dung.md` | "Nhận diện nội dung" (cong-thuc.md) | `"nhan_dien": false` | mục NHẬN DIỆN NỘI DUNG |
| 2 | Phong cách chữ theo ngành (16 ngành × 3, + 40 ngành gói V2 quy về) | "Phong cách chữ ngành" | `"phong_cach_chu": false` hoặc ép khoá | mục 6b skill chữ |
| 3 | 45 kiểu chữ TT, 31 font OFL đủ dấu, kiểu theo vai | cong-thuc.md "-> vai … -> TTxx" | `"bo_kho"` | `skill-chu-2026/SKILL.md` |
| 4 | Vị trí chữ: câu chi tiết / thông số / hướng dẫn lên trên đầu | "· trên đầu" | ghi `vi_tri` tay | — |
| 5 | Chuyển động chữ theo vai + phong cách (hiệu ứng vào thật của CapCut) | "Chuyển động chữ theo phong cách" | `"chuyen_dong_chu": false` | `kho/chuyen-dong-chu.json` |
| 6 | Màu chữ nổi trên nền từng chữ, giữ tông thương hiệu | "Màu chữ chỉnh cho nổi" | `"mau_noi_bat": false` | mục MÀU CHỮ NỔI |
| 7 | Cắt ghép đổi khung theo câu (rộng ở câu sản phẩm, gần ở câu mở đầu / giá) | "Cắt ghép theo nội dung" | `"cat_da_dang": false` | mục CHUYỂN CẢNH + CẮT GHÉP |
| 8 | Chuyển cảnh theo câu + nhịp theo phong cách; chuyển cảnh ở chỗ đổi phần | "Chuyển cảnh …" | `"chuyen_cat": false`, `"chuyen_co_dinh": true` | như trên |
| 9 | Tài nguyên CapCut: hiệu ứng cảnh theo câu, cảnh trám chuyển động, hiệu ứng người | "Tài nguyên CapCut theo nội dung" | `capcut_hieu_ung_canh` / `capcut_cam_tram` / `capcut_hieu_ung_nguoi` | mục ĐA DẠNG BẰNG TÀI NGUYÊN CAPCUT |
| 10 | Mike TỰ GỌI (điểm nhấn) khi máy có Mike: `mike_tu_dong.py chuan_bi` → các bước Mike → `ghep`; không chép Mike | "MIKE điểm nhấn", "Điểm nhấn Mike" | `"mike": false` | mục CHẾ ĐỘ MIKE |

Luật giữ nguyên qua mọi nâng cấp: không chỉnh màu video / lọc âm (V2); chữ không che mặt, người, sản phẩm; không chớp /
rung / nhấp nháy / hiệu ứng trong 1s đầu; giá / ưu đãi / thông số chỉ từ brief; cập nhật TẠI CHỖ project đang góp ý.
Khi CapCut của người dùng không mở được: làm ảnh minh hoạ bằng `skill-chu-2026/cong-cu/` — `minh_hoa_cat.py` (timeline cắt
ghép + chuyển cảnh), `bang_tai_nguyen.py` (tài nguyên CapCut từng lớp), `so_mau.py` (màu chữ trước / sau), `demo_kho.py`
(kho kiểu chữ); trang chữ động: `skill-chu-2026/demo_motion.py`.

## GÓI HIỆU ỨNG ĐỘNG — bản riêng kiểu video người nói hiện đại, TRONG CAPCUT (10/12/2026)
Người dùng: "cần các hiệu ứng video của Mike, tạo 1 bản riêng" → chọn: ra project CapCut sửa được; cả 4 phần. Mã TỰ VIẾT
(`scripts/hieu_ung_dong.py`), KHÔNG chép mã / thiết kế / tài nguyên Mike. Bật: `"hieu_ung_dong": true` trong cau-hinh.json
(hoặc `{"sau_dau": true, "phu_de": true, "the": true, "chia_khung": true}` bật từng phần). Mỗi phần là track riêng để sửa / tắt:
- **Chữ sau đầu** (`Chu sau dau` + `Nguoi tach nen`): lấy từ chữ nhấn AI đã viết (≤ 2 dòng, ≤ 13 ký tự/dòng, không "?"),
  tối đa 3, cách ≥ 6s, sau thumbnail, không khi có cảnh trám; chữ đó rời track chữ nhấn. Đầu người che ~15–20% chân chữ.
  Người nói tách nền bằng u2net trên máy → clip nền màu khoá (xanh lá / hồng / xanh dương, màu ít gặp nhất) đặt TRÊN chữ,
  khoá màu bằng Chroma key CapCut. AI tự chọn: `"sau_dau": [{"khi": "<cụm lời>", "chu": "CHỮ"}]`.
- **Phụ đề động ở ngực** (`Phu de dong`): nhóm 1–2 dòng theo nhịp nói, 1 từ nhấn màu thương hiệu to hơn, hiện kiểu xoay
  vòng, giữ tới nhóm sau. Mặc định ở ngực; dời đi khi đè mặt (cấm) hoặc đè chữ khác đang hiện. `"phu_de_y": -0.32`.
- **Thẻ đồ hoạ** (`The do hoa…`): "so" (nhãn + số lớn, nền trắng bo góc, bật lên) cho câu có số + đơn vị; "ds" (danh sách,
  từng viên màu trượt vào đúng lúc nói) cho câu liệt kê ≥ 3 mục. Số chỉ lấy từ lời nói. AI viết tay được: `"the": [...]`
  (xem đầu file hieu_ung_dong.py).
- **Chia khung + chuyển cảnh**: cảnh trám QUAY NGANG → thẻ cảnh trám nửa trên, bản sao người nói dời xuống nửa dưới, nền
  màu đậm thương hiệu (`broll[i]["chia_khung"]: true/false` để ép). Cảnh trám dọc: xen kẽ phóng vào (1.15→1) / thu nhỏ rời đi
  (→0.6 + mờ) bằng keyframe, kèm whoosh / whip (track `SFX dong`). Cảnh chia khung không nhận mặt nạ.
- Bản MP4 xem thử của dung.py CHƯA vẽ các lớp này — xem trong CapCut. Đã thử 10/12 trên bản sao Túi và KB4 (draft
  "TUI HIEU UNG DONG (thu)", "KB4 HIEU UNG DONG (thu)"): lint 0 lỗi, khoá màu 3/3, hoạt ảnh chữ đủ. CHƯA xem trong CapCut
  (khoá màu + cỡ chữ thật cần người dùng mở kiểm). Chia khung chưa thử được (chưa có video có cảnh trám ngang).
- Sửa kèm: `may.json` có BOM (bộ cài Windows ghi) làm skill không đọc được → không tách người cho bố cục chữ; nay đọc utf-8-sig.
- **NÂNG CẤP 12/12/2026 — CẮT + PHỤ ĐỀ CHUẨN NHƯ MIKE** (bật trong `hieu_ung_dong: true`):
  - **Nhịp khung**: mở đầu RỘNG; đổi rộng ↔ cận mạnh (1.22, sang/chuyên gia 1.18; `zoom_manh`) chỉ ở đầu câu/phần và cách
    lần đổi trước ≥ `khung_cach` 5.5s; vết cắt nhảy thật luôn đổi khung. Cận thì DỜI KHUNG LÊN (tâm ~42% chiều cao,
    `zoom_cy`) giữ đỉnh đầu. Tắt: `"nhip_khung": "cu"`.
  - **Phụ đề BIÊN TẬP** (giống người dựng viết tay): Claude viết `projects/<du-an>/phu-de.json` cho MỖI câu —
    `[{"khi": "<2–4 chữ đầu câu>", "phu_de": ["dòng 1/dòng 2", "…"]}]`, `/` = xuống dòng, `*cụm*` = cụm nhấn (màu thương
    hiệu, nghiêng có chân). Viết RÚT GỌN: bỏ từ đệm (nè, nha, thì, với lại…), mỗi nhóm ≤ ~26 ký tự, 1 dòng ngắn + 1 dòng
    nhấn, sửa chữ Whisper nghe sai, không vắt 2 câu. Skill tự canh giờ theo chữ đầu mỗi nhóm. Câu không có trong file →
    tự chia: theo câu, sửa `fix` trên cả câu, bỏ đệm đầu/cuối câu, ngắt ở chỗ nghỉ khi nói / trước từ nối, không cắt đôi
    từ ghép (danh sách `TU_GHEP`) hay tên riêng, nhấn cụm 1–3 từ. Giữ đệm: `"phu_de_giu_dem": true`.
  - **Cảnh trám cuối video** (cửa hàng / sản phẩm, 25% cuối) luôn TOÀN KHUNG, không đặt vào khung thẻ.
- **NÂNG CẤP 11/12/2026** (người dùng: "nâng cấp lên giống Mike tiếp"; so KB4 với bản Mike: ~65% → ~78%). Thêm 3 phần,
  bật sẵn trong `hieu_ung_dong: true` (tắt riêng: `{"do_hoa": false, "khung_tram": false, "chu_nghieng": false}`):
  - **Đồ hoạ minh hoạ** (track `Do hoa…`, tối đa 1 mỗi kiểu): *dấu mộc* (chữ đỏ nghiêng trên nền kem, đập vào 2.1→1 +
    tiếng impact) khi nói "quá hời / siêu hời / giảm X% / miễn phí / siêu rẻ / chính hãng / bảo hành X tháng"; *2 thẻ hai
    bên* người nói (viên màu thương hiệu trượt vào đúng lúc nói từng vế) khi nói "từ X đến Y / cả X lẫn Y / vừa X vừa Y";
    *biển tên thương hiệu* (chữ vàng nhạt trên nền đen, giãn chữ, nhấp nháy như đèn) ở lần nhắc tên đầu sau thumbnail —
    trên đầu, hoặc cạnh đầu khi đầu sát mép trên. Tên lấy từ `"ten_thuong_hieu"` hoặc giá trị IN HOA trong `fix`.
    Đồ hoạ trùng giờ chữ nhấn cùng dải trên / cùng ý → thay chữ nhấn đó; cảnh trám che đầu câu → lùi ra sau cảnh trám.
  - **Khung cảnh trám** (`Nen khung tram` + `Nguoi khung tram`): cứ ~3 cảnh trám dọc có 1 cảnh thành thẻ bo góc (cỡ 0.5)
    trên nền trơn sáng / tối xen kẽ, người nói thu nhỏ (0.27) ở góc dưới phải, phụ đề dời xuống y 1470. Ép / cấm:
    `broll[i]["khung"]: true|false`.
  - **Chữ nghiêng có chân** trong phụ đề: cứ 2 nhóm có từ nhấn thì 1 nhóm đổi từ nhấn sang Playfair Display 700 (OFL, kèm
    skill) + nghiêng của CapCut, cỡ 84px. Không dùng font UTM (cần giấy phép thương mại).
  - Chuyển cảnh dày hơn khi bật gói: `chuyen_toi_da` 6, `chuyen_cach` 4.5s, vết cắt người nói thêm khi đổi sang câu chi
    tiết / lợi ích / dịch vụ (+3). KB4 thực tế vẫn chỉ 4 chỗ (ít vết cắt đủ dài) — Mike có 9.
  - Thử 11/12 trên KB4 (draft "KB4 SKILL MOI (so Mike)", `projects/_so-mike-kb4`, bảng so `so-mike.jpg`): lint 0 lỗi, bo góc
    8/8, chữ nghiêng 18 nhóm. CHƯA xem trong CapCut: góc xoay dấu mộc, mặt nạ bo góc, giãn chữ, chữ nghiêng.
  - Còn thua Mike: chuyển cảnh ít hơn; chưa có đoạn kết chiếu cửa hàng + biểu tượng nhắn tin; chưa có quét sáng / nền lấp lánh.

## BƯỚC 0 — LUÔN DÙNG BẢN MỚI NHẤT
Trước khi làm bất cứ việc gì: `git -C SK pull --ff-only -q` (im lặng; lỗi mạng thì bỏ qua và làm tiếp). Nhờ vậy máy nào dùng
skill cũng tự nhận bản sửa mới nhất trên GitHub. (Bộ cài cũng đặt lịch tự cập nhật khi mở máy + mỗi 2 giờ.)

## V4 — DÙNG KHO HIỆU ỨNG CÓ SẴN CỦA CAPCUT (17/11/2026)
- `kho/capcut.json` (tạo bằng `scripts/kho_capcut.py tao`, đi kèm skill): ~830 mục có sẵn của CapCut — 111 chuyển cảnh,
  311 hiệu ứng cảnh, 59 hiệu ứng nhân vật, 76 kiểu chữ vào, 68 kiểu chữ ra, 51 kiểu chữ lặp, 42 + 22 + 93 hoạt ảnh video
  vào / ra / kết hợp — đã bỏ mục không hợp video bán hàng (ma quái, buồn, biến dạng mặt…), gắn PHONG CÁCH + VAI TRÒ + tiếng.
- PHONG CÁCH theo hồ sơ thương hiệu `"phong_cach"`: `nang_dong` (bán hàng, review) · `sang_trong` (mỹ phẩm, cao cấp — santav)
  · `de_thuong` (mẹ & bé, quà) · `cong_nghe` (điện tử, app) · `co_dien` (retro). Ghi đè từng video bằng cau-hinh.
- Tự áp (mỗi dự án chọn ổn định, không lặp kiểu): mỗi chữ 1 kiểu VÀO + 1 kiểu RA khác nhau; mỗi cảnh trám 1 hoạt ảnh video
  vào / ra (thay cho chuyển cảnh trên lớp phủ); hiệu ứng cảnh tự chọn khi cấu hình không ghi `hieu_ung_capcut`: 1 mở đầu
  + tối đa 3 lần nhấn (tên sản phẩm, câu chốt). Tiếng nhấn theo đúng loại hoạt ảnh (zoom → whoosh, trượt → swipe, lật/xoay →
  whip, nảy → bubble, lấp lánh → sparkle, gõ chữ → tick, nhiễu → shutter…), không để 2 tiếng giống nhau liền nhau.
- **MƯỢT & GỌN (mặc định, góp ý 17/11)**: chỉ chọn trong danh sách đã duyệt `kho_capcut.MUOT` — chữ hiện bật / nảy / trượt /
  mờ dần (KHÔNG xoay, lật, lắc, nhiễu); cảnh trám hiện NHẸ (mờ dần, phóng nhẹ, trượt lên/ngang); KHÔNG hiệu ứng ngay mở đầu
  video; không hiệu ứng chớp / lắc / nhấp nháy (cả khi cấu hình cũ có ghi); hiệu ứng nhấn chỉ loại ánh sáng nhẹ (mini zoom,
  gleam, leak, halo); tiếng nhấn nhẹ, hợp kiểu hiện. Mở toàn bộ kho: `"kho_muot": false`.
- Máy có CapCut Pro (`may.json` `"capcut_pro": true`, mặc định) được dùng cả hiệu ứng Pro; máy miễn phí đặt `false`.
- Tắt kho cho 1 video: `"kho_capcut": false`. Gói Basic vẫn giữ đúng 3 chữ + 3 tiếng, không cảnh trám / hiệu ứng cảnh.

## BỘ KIỂU CHỮ + KHO MẪU CHỮ TIKTOK (19/11/2026)
- **Kho mẫu thật** `kho/mau-chu-tiktok.json`: **1.035 mẫu chữ** lọc từ ~1.950 ảnh bìa video TikTok Việt Nam (16 ngành, 5 loại
  video; 18–20/11/2026 — thêm 829 mẫu từ 23 hashtag ngành hàng), chia **23 nhóm kiểu chữ** (thêm 22 trang trí + sticker lấp lánh,
  24 neon phát sáng, 25 phụ đề tô màu từ khoá), mỗi nhóm có mô tả + **cách dựng lại trong CapCut**. Chỉ lưu nhóm / ngành / loại video, KHÔNG lưu ảnh
  của người khác (trang xem ảnh `KHO-MAU-CHU-TIKTOK.html` chỉ ở máy người dùng, không đưa vào repo).
- Tra cứu: `PY -I SK/scripts/mau_chu.py goi-y <ngành>` (vd `my-pham`, `"Ẩm thực"`) → nhóm hay dùng ở ngành + bộ nên dùng ·
  `mau_chu.py nhom <số>` → công thức 1 nhóm · `mau_chu.py bo` → các bộ skill dựng tự động.
- **Bộ kiểu chữ** (`chu.BO_CHU`) — vẫn CHỈ 2 KIỂU / video (`chinh` + `nen`), bộ chỉ đổi DÁNG; đều là chữ CapCut thật, font
  Be Vietnam Pro kèm skill (đủ dấu):
  `thuong_hieu` (mặc định — màu thương hiệu viền trắng + nhãn nền màu) · `tiktok` (phụ đề trắng bóng mờ + hộp trắng chữ đen) ·
  `hop_trang` (hộp trắng chữ đen + hộp vàng) · `vien_den` (in hoa trắng viền đen kiểu ảnh bìa + nhãn màu) · `ban_hang_nong`
  (vàng viền đen + nhãn đỏ — đồ ăn, khuyến mãi) · `toi_gian` (trắng không viền, sang — trang sức, spa, thời trang).
- Chọn: `"bo_chu": "<tên>"` trong cau-hinh.json (1 video) hoặc hồ sơ thương hiệu (mọi video); `"bo_chu": "tu_dong"` = chọn theo
  ngành (`"nganh"` của cau-hinh / hồ sơ). Không ghi = `thuong_hieu` (giữ đúng brief cũ — SANTAV không đổi).
  Người dùng nói "chữ kiểu TikTok / hộp trắng / viền đen / sang / bán hàng…" → đặt bộ tương ứng, không hỏi lại.
- Nhóm cần font/khung ngoài Be Vietnam Pro (viết tay, chữ phồng dễ thương, chữ có chân, chữ hoạt hình, bảng chữ dày): skill
  KHÔNG tự dựng; ghi công thức của nhóm (từ `mau_chu.py nhom <số>`) vào báo cáo cuối để nhân sự làm tay trong CapCut. Font
  CapCut đã kiểm đủ dấu: CapCut Sans, Montserrat Bold, Anton, Coiny, Sigmar One, Amatic SC, Source Serif 4; font CapCut họ
  "ZY…", Corben, DynaPuff, Bounce House **thiếu dấu tiếng Việt — cấm dùng**.

## ĐA DẠNG TIẾNG NHẤN · CHUYỂN CẢNH · MẶT NẠ (20/11/2026)
- **Mức đa dạng** `"da_dang": "thap" | "thuong" | "cao"` (ngành đặt nền; yêu cầu "nhiều hiệu ứng", "sôi động", "đa dạng",
  "nhiều tiếng", "nhiều chuyển cảnh" → cao; "tối giản", "gọn" → thap). Cao = xoay vòng cả kho tiếng / chuyển cảnh của phong
  cách, +1 chuyển cảnh, +1 mặt nạ. Ghi lại những gì đã dùng: `projects/<du-an>/da-dang.json` (tiếng theo vai, chuyển cảnh, hoạt
  ảnh cảnh trám, mặt nạ) — đọc file này khi báo người dùng.
- **Tiếng nhấn theo VAI** (`scripts/kho_tieng.py`, bảng `kho/cong-thuc.json` "tieng"): chu · tram · chuyen · san_pham · gia
  (chữ có giá / % / giảm…) · cta · hoi · cao_trao · ket. Mỗi vai có danh sách theo phong cách, xoay vòng, không lặp liền nhau;
  tiếng của chữ luôn cùng HỌ với kiểu chữ hiện (pop → pop / pop-2 / bubble…). 26 tiếng tự tạo (`tao_sfx.py`, không bản quyền).
  **THƯA tiếng chuyển cảnh** (góp ý O-5 20/11 "âm thanh chuyển cảnh lặp nhiều quá"): vào cảnh trám KHÔNG có chuyển cảnh thì im;
  chỉ chỗ có chuyển cảnh thật mới có tiếng, tối đa ~1 tiếng / 9s (`"sfx_chuyen_cach"`; bật lại tiếng mọi lần vào cảnh trám:
  `"sfx_vao_tram": true`). Mỗi lần chọn lấy tiếng DÙNG ÍT NHẤT trong video — chỉ lặp khi đã dùng hết tiếng cùng loại.
- **Tiếng THƯ VIỆN CAPCUT** (có mã, CapCut tự tải trên máy khác): skill KHÔNG bịa cấu trúc — học từ draft thật. Người dùng thả
  20–30 tiếng từ CapCut (Âm thanh › Hiệu ứng âm thanh) vào 1 project (tên gợi ý "-KHO TIENG"), lưu, ĐÓNG CapCut, rồi chạy
  `PY -I SK/scripts/kho_tieng.py thu` → `kho/tieng-capcut.json` (mẫu material chép nguyên, vai đoán theo tên — sửa khoá "vai"
  nếu cần; xem: `kho_tieng.py xem`). Khi dựng, tiếng của vai có trong kho được thay bằng tiếng thư viện ở bước CapCut (MP4 xem
  thử vẫn dùng tiếng tự tạo). Kho trống / thiếu vai → tiếng tự tạo. Tắt: `"sfx_thu_vien": false`.
- **Chuyển cảnh theo PHONG CÁCH** (`kho/cong-thuc.json` "chuyen"): sang_trong (dissolve, pull-in, mix, black-fade, light-sweep…),
  nang_dong (pull-in, slide, woosh, horizontal-blur; cao: radial-blur, stretch, squeeze, split), cong_nghe (horizontal-lines,
  vertical-blur; cao: rgb-glitch, glitch, color-glitch), de_thuong (wave, dots; cao: cloud, like), co_dien (vintage-screening…).
  Mỗi dự án bắt đầu xoay ở 1 kiểu khác, không lặp 2 kiểu vừa dùng. Giữ luật: chỉ ở chỗ đổi bối cảnh, tối đa `chuyen_toi_da`
  (≤ 5), cách nhau ≥ `chuyen_cach`, không đặt khi 1 phía < 1,5s. Giữa 2 cảnh trám liền nhau = chuyển cảnh CapCut thật; vào /
  ra cảnh trám từ người nói (khác track) = HOẠT ẢNH vào / ra CapCut cùng cảm giác (pull → zoom-in, slide → slide-left, dissolve
  → fade-in…). Ép danh sách: `"chuyen_vao" / "chuyen_doi" / "chuyen_san_pham" / "chuyen_ra": [slug…]`.
- **Mặt nạ CapCut cho cảnh trám** (`scripts/mat_na.py`, ghi bằng `capcut mask`, mã từ `capcut enums --masks`): bo_goc (thẻ bo
  góc, người nói lộ viền) · tron (khung tròn, cận sản phẩm) · chia_doi (cảnh trám nửa khung, người nói nửa kia) · tim (dễ
  thương). THƯA: `mat_na_toi_da` (mặc định 1, giáo dục / tài chính 0, tối đa 2), ưu tiên cảnh `san_pham`, cảnh ≥ 2,5s, không ở
  1s đầu, không 2 cảnh mặt nạ liền nhau; cảnh có mặt nạ tự thêm hoạt ảnh vào (lộ dần).
  **Thêm 03/12/2026 (đủ 9 loại mặt nạ của capcut-cli):** sao (ngôi sao) · dai_phim (dải ngang điện ảnh) · cheo (chia chéo 12°) ·
  the_doc (thẻ dọc bên phải) · doc_doi (chia đôi dọc, cảnh trám nửa phải) · net_co (vệt cọ — CHỈ khi ép tay, chưa kiểm hiển thị
  trong CapCut). Các kiểu mới này CHỈ dùng khi người dùng yêu cầu (`"mat_na_kieu"` / `broll[i].mat_na`); tự động chỉ dùng kiểu quen (bo_goc, tron,
  chia_doi, tim) — 03/12 người dùng chê tự gắn kiểu lạ. Đa dạng "cao" không tăng số mặt nạ nữa. Tắt: `"mat_na": false`; chọn kiểu:
  `"mat_na_kieu": ["tron"]`; 1 cảnh: `broll[i]["mat_na"]: "tron" | false`. Yêu cầu "chia đôi màn hình", "khung tròn", "không
  mặt nạ" tự đổi. CHƯA làm mặt nạ có keyframe: cấu trúc chưa ai bắt được từ draft thật (capcut-cli #44) — ghi sai thì CapCut im
  lặng bỏ qua.

## CÔNG THỨC DỰNG THEO NGÀNH × LOẠI VIDEO × SẢN PHẨM × YÊU CẦU (19/11/2026)
- `kho/cong-thuc.json` + `scripts/cong_thuc.py`: `dung.py` TỰ ÁP ngay khi đọc cau-hinh — điền các thông số còn trống
  (phong cách hiệu ứng, bộ kiểu chữ, nhịp cắt / khoảng chừa giữa câu, số & độ dài cảnh trám, chuyển cảnh, hiệu ứng cảnh,
  phóng khung, mức tiếng nhấn). KHÔNG ghi đè khoá đã có trong cau-hinh.json. Ưu tiên: cau-hinh > `yeu_cau` > hồ sơ thương
  hiệu (khoá ghi rõ trong file) > loại video > ngành. Giới hạn an toàn: tiếng nhấn −6…+4 dB, chuyển cảnh ≤ 5, hiệu ứng ≤ 3, mặt nạ ≤ 2.
- **16 ngành** (`nganh`): my-pham, spa-tham-my, trang-suc, thoi-trang, am-thuc, do-uong, gia-dung, cong-nghe, me-va-be,
  thuc-pham-chuc-nang, du-lich, bat-dong-san, xe, giao-duc, tai-chinh, dich-vu (không ghi → theo hồ sơ, rồi tự đoán theo lời nói).
- **10 loại video** (`loai_video`): review, mo_hop, so_sanh, huong_dan, top_n, khuyen_mai, ke_chuyen, hoi_thoai, phan_hoi,
  dia_diem (không ghi → tự đoán; mặc định review). Mỗi loại có KHUNG (hook → … → kêu gọi).
- **Yêu cầu bằng lời** (`"yeu_cau": "<lời người dùng>"`): ghi NGUYÊN câu người dùng nói về cách dựng ("sôi động hơn", "sang",
  "ít chữ", "nhiều hiệu ứng", "nhịp nhanh", "nhiều cảnh trám", "chốt đơn", "kiểu chữ team", "hộp trắng"…) — công thức tự đổi
  đúng thông số. Danh sách: `PY -I SK/scripts/cong_thuc.py ds`; xem trước 1 dự án: `cong_thuc.py xem projects/<du-an>`.
- **AI ĐỌC `projects/<du-an>/cong-thuc.md` TRƯỚC KHI VIẾT `nhan`**: mật độ chữ gợi ý (chữ / phút), khung video theo loại, lưu ý
  ngành, **gợi ý chữ theo sản phẩm** (giá → số to, ưu đãi → nhãn, thông số → chữ to / danh sách, thành phần → danh sách — rút
  từ lời nói + kịch bản). Chạy `cong_thuc.py xem` sau khi có transcript để có file này trước khi viết chữ.
- **MẶC ĐỊNH `"bo_chu": "kho_team"`** (người dùng 19/11: "edit chưa ra được các text như trong kho"): mỗi chữ nhấn tự gắn
  kiểu kho team theo VAI (hook · ý chính · từ khoá / thông số · danh sách · mô tả · tên SP · giá · ưu đãi · CTA; kiểu theo
  ngành trong cong-thuc.json) và **đổi màu nhấn của kiểu sang màu thương hiệu** đang dựng (trắng / đen giữ nguyên). Chữ đã
  ghi `"kho"` thì giữ. Bộ chữ gợi ý theo ngành / loại video KHÔNG còn thay kho; chỉ đổi khi cau-hinh ghi `bo_chu` khác,
  yêu cầu bằng lời ("hộp trắng", "chốt đơn"…) hoặc hồ sơ khoá (`_ro`). **MP4 xem thử cũng vẽ đúng kiểu kho**
  (`chu.html_kho`: font, màu, viền, bóng, nền; hiệu ứng chữ 3D / neon / phụ đề giải trí và hoạt ảnh chỉ thấy trong CapCut).
  Chữ dài hơn mẫu tự co nhưng không dưới 72%. Font kho không có trên máy → luôn thay bằng font kèm skill đủ dấu (xoá mã font
  thư viện của máy làm kho — trước đây máy khác bị lỗi font). Xem 82 kiểu: trang demo `KHO-TEXT-TEAM-DEMO.html` hoặc dự án
  CapCut "-KHO TEXT".
- **Không lặp 1 kiểu** (người dùng 19/11: "nhiều kiểu đẹp mà toàn dùng 1 kiểu rất xấu"): mỗi video tự chọn 1 BỘ KIỂU kho
  (`cong_thuc.BO_KHO`: dam_vien_den · hai_mau_nau · do_trang · neon_nghieng (chỉ ẩm thực / đồ uống / du lịch); ít dùng:
  trang_vien_mau · pastel_vien_kem) — các kiểu cùng 1 dự án team (đồng bộ font / viền / bóng), đổi bộ giữa các video theo
  tên dự án; trong video xoay vòng kiểu của từng vai, 2 chữ liền nhau không cùng kiểu. Chọn bộ: `"bo_kho": "<tên>"`.
- Hồ sơ SANTAV nay cũng `bo_chu: kho_team` (kiểu kho, màu xanh SANTAV). Muốn kiểu cũ: `"bo_chu": "thuong_hieu"` trong cau-hinh.

## CHẾ ĐỘ MIKE — GỌI /edit-video-mike-2, KHÔNG CHÉP MIKE (20/11/2026)
Người dùng muốn dùng hệ sinh thái Mike mà vẫn chỉ gọi `/edit-capcut-ai` và sửa trong CapCut. **Giấy phép Mike: 1 người dùng,
cấm chia sẻ / đăng tải file Mike và cấm dùng mã / thiết kế Mike làm skill khác** → repo này KHÔNG chứa file, mã hay hiệu ứng
nào của Mike, không viết lại hiệu ứng Mike; chỉ GỌI Mike đã cài trên máy (`~/.claude/skills/edit-video-mike-2`, có
`LICENSE-INFO.txt`) và ĐỌC kết quả Mike xuất ra. Máy chưa có Mike → bỏ qua mọi bước Mike, dựng CapCut như thường, báo 1 dòng.
Bộ cài (bước 6b) hỏi file ZIP Mike của CHÍNH người dùng máy đó; mỗi người dùng cần bản quyền Mike riêng.
**MẶC ĐỊNH TỰ GỌI MIKE (30/11/2026, người dùng: "tự gọi Mike, không cần chỉnh gì")**: máy CÓ Mike thì mọi video tự
làm chế độ **điểm nhấn**, Claude làm hết, KHÔNG hỏi người dùng:
1. Sau `cat_sach --chot` + `noi_dung.py`: `PY -I -X utf8 SK/scripts/mike_tu_dong.py chuan_bi projects/<du-an>` → tự chọn
   2–3 câu (mở đầu > thương hiệu > lợi ích, không câu chi tiết sản phẩm), ghi mike-edl.json, tạo dự án Mike nhỏ
   `projects/<du-an>/mike-tu-dong` (template của Mike ĐÃ CÀI), chạy takes.py, đặt edl.json. Máy không có Mike → in
   "MIKE: không có trên máy" và dựng CapCut như thường.
2. Làm các bước script in ra theo SKILL.md của Mike: run.py aroll (nền) → lines.json chỉ các câu đó → storyboard → build.py
   (luật điểm nhấn bên dưới) → run.py final (nền).
3. `mike_tu_dong.py ghep projects/<du-an>` → ghi `mike_diem_nhan` (sao lưu cau-hinh) → dựng lại `dung.py`.
Trong lúc Mike chạy nền (vài phút, nặng máy) vẫn dựng CapCut bản không Mike trước; ghép Mike vào khi xong.
Tắt cho 1 video: `"mike": false`. Các chế độ khác chỉ khi người dùng nói:
- **`"diem_nhan"` (khuyên dùng cho video chủ lực)**: dựng CapCut như thường, Mike chỉ làm 2–4 câu đắt giá (câu mở đầu với chữ
  sau đầu, 1–2 cảnh đồ hoạ, câu chốt). Quy trình:
  1. Sau `cat_sach --chot` + viết `nhan`: chọn câu (giây nguồn), `PY -I SK/scripts/dung.py projects/<du-an> --mike-edl
     "3.2-8.5,40-46"` → `projects/<du-an>/mike-edl.json` = đúng các đoạn giữ của video này trong những câu đó.
  2. Làm theo SKILL.md của Mike cho 1 dự án nhỏ `<projectsDir Mike>/<du-an>-diem-nhan`: `takes.py` với CHÍNH clip A-roll
     gốc (đổi `clip` trong mike-edl.json đúng mã clip takes.py đặt, thường `c1`), chép mike-edl.json thành `edl.json` (KHÔNG tự
     chọn lại đoạn — lệch là không ghép được), rồi các bước aroll → storyboard (chỉ các câu đó) → build → render → finish.
  3. cau-hinh `"mike_diem_nhan": ["<thư mục dự án Mike nhỏ>"]` → dựng lại: đoạn render Mike phủ đúng giây (lớp **"Mike"** trong
     CapCut, tắt tiếng; MP4 cũng phủ); chữ nhấn của skill trùng khung đó tự bỏ; đoạn nào không khớp vết cắt (> 0,15s) bị bỏ và in
     cảnh báo.
- **`"cat"` (mượn nhịp cắt)**: đã có dự án Mike của CÙNG clip A-roll → `"mike_cat": "<thư mục dự án Mike>"`: dùng edl.json của
  Mike làm `keeps` (lần nói sạch cuối, bỏ lặng > 0,45s, shot ≥ 1,5s). Không vẽ gì thêm, không nặng máy.
- **`"tron"` (Mike trọn video)**: dựng cả video bằng `/edit-video-mike-2` (đủ hiệu ứng, chữ sau đầu, editor Mike), rồi (CapCut đóng)
  `PY -I SK/scripts/mike_capcut.py "<dự án Mike>" [--chu-capcut]` → project CapCut `<tên>-capcut`: A-roll theo vết cắt Mike ·
  B-roll · "Hieu ung Mike" (đoạn đồ hoạ từ bản render, chỉ cắt / dời / xoá được) · phụ đề (ảnh đúng kiểu Mike, hoặc chữ CapCut
  Be Vietnam Pro với `--chu-capcut`) · nhạc nền · SFX. Không bao giờ ghi đè draft (tạo `-v2`, `-v3`…).
- **Luật dựng điểm nhấn Mike (góp ý người dùng 19/11 sau bản thử 1):** KHÔNG dùng khung vuông chụp vào mặt (`locked_on`);
  KHÔNG dùng cảnh phủ kín khung (canvas, old_to_new, two_cards…) ở câu nói về CHI TIẾT SẢN PHẨM — sản phẩm trên tay phải luôn
  thấy; chữ đặt TRÊN ĐẦU (`Reel(place='top')`) hoặc SAU ĐẦU ('back'), biển LED sau đầu cho tên thương hiệu. Dự án Mike nhỏ đặt
  trong `projects/<du-an>/mike-*` (không để ở thư mục dự án Mike chung); bản render tự chép vào `projects/<du-an>/mike/`.
  Câu mở đầu là điểm nhấn Mike → thumbnail chỉ còn ở khung đầu (ảnh bìa). Tạp âm nền: `"loc_tap_am": 2` cho MP4; trong CapCut
  bật "Giảm tiếng ồn" trên đoạn giọng (hoặc tạo project mẫu `-MAU` để skill tự bật).
- **Cảnh trám ƯU TIÊN hơn điểm nhấn Mike** (góp ý 19/11 "chưa lấy đủ cảnh trám phù hợp nội dung"): chỗ có cảnh trám khớp lời,
  đoạn Mike tự cắt ra cho cảnh trám hiện (Mike còn lại giữ đúng giây); chữ nhấn của skill chỉ bỏ ở phần Mike còn hiện. Vẫn phải
  xếp ĐỦ cảnh trám theo lời (mỗi ý có cảnh quay tương ứng → 1 cảnh; nâng `tram_toi_da` khi clip quay nhiều ý).
- Đã thử 20/11 (EYEMEDI Kb4): `mike_capcut.py --check` OK (A-roll 10 · B-roll 9 · hiệu ứng 8 · phụ đề 48); `mike_diem_nhan` với
  dự án Mike cũ của Kb4: 9/10 đoạn khớp vết cắt, 1 đoạn lệch 0,2s bị bỏ đúng như thiết kế.

## 25 KIỂU CHỮ TIKTOK DỰNG ĐƯỢC + CHỌN FONT THEO TÌNH HUỐNG (20/11/2026)
Người dùng: "sưu tầm nhiều kiểu đẹp mà lúc edit không dùng" + "có phân được khi nào dùng font nào không". `kho/kieu-tiktok.json`
= 25 kiểu chữ CapCut THẬT (mã `TT01`…`TT27`) dựng từ 23 nhóm kho 1.035 mẫu TikTok; `kho_text.py` sinh vật liệu chữ CapCut
(font, màu, viền, bóng, nền, giãn chữ, chữ 2 tầng, hoạt ảnh mượn từ kho team), `chu.html_kho` vẽ đúng kiểu cho MP4 xem thử.
- **MẶC ĐỊNH `bo_kho: "tiktok"`**: mỗi chữ nhấn gắn kiểu theo VAI (`cong_thuc.VAI_NHOM`: hook · ý chính · từ khoá · giá · ưu đãi ·
  tên SP · CTA · danh sách · mô tả); trong mỗi vai, nhóm nào **ngành đó dùng nhiều nhất trong kho mẫu thật** được chọn trước
  (`cong_thuc.bo_tiktok(ngành)`), mỗi vai 1 kiểu (ý chính 2 kiểu xoay vòng) → video gọn ~3–4 họ font. Các bộ kho team cũ vẫn chọn
  được bằng `"bo_kho": "dam_vien_den"|...`; ép từng chữ: `"kho": "TT09"`.
- **Font theo tình huống** (font kèm skill trong `fonts/`, OFL, đã kiểm đủ dấu tiếng Việt — máy khác cập nhật là có):
  Anton = giá / số to, câu hook in hoa viền đen · Playfair Display = sang trọng (mỹ phẩm cao cấp, trang sức, spa, BĐS hạng sang,
  nhà hàng) · Dancing Script = viết tay mềm (son phấn, cafe, quà, thời trang nữ) · Lobster = chữ "Review" ảnh bìa ·
  Coiny / Baloo 2 = dễ thương (mẹ bé, trà sữa, đồ ăn vặt, nail) · Sigmar One = trẻ em · Chakra Petch = công nghệ / xe / game ·
  Paytone One = neon / khai trương · Amatic SC = handmade, vintage · Montserrat Bold = tối giản giãn chữ, tiêu đề 2 tầng ·
  Be Vietnam Pro 600–900 = phụ đề, nhãn, hộp chữ, câu hỏi, bán hàng nóng. Viết tay / chữ có chân giữ chữ thường, còn lại in hoa.
- Màu nhấn của kiểu đổi sang màu chữ video (`kho_doi_mau`, kể cả viền / quầng neon); `TT17` bán hàng nóng giữ vàng viền đen.
- Bảng so 25 kiểu với mẫu thật: chạy lại `KIEU-CHU-TIKTOK-DUNG-*.jpg` (máy người dùng).

## MÀU CHỮ TỰ CHỌN THEO THƯƠNG HIỆU · SẢN PHẨM · VIDEO (20/11/2026)
Người dùng: "skill tự nhận diện màu sản phẩm, video, thương hiệu để chọn màu cho phù hợp". `scripts/mau_tu_dong.py`
(tự gọi khi nạp hồ sơ): gom màu có sắc rõ từ **logo** (x3), **màu bao bì** `mau_san_pham` + màu hồ sơ (x2–3), **cảnh trám /
cận sản phẩm** đang dùng trong `broll` (vùng giữa khung, x2); bỏ trắng / đen / xám / da người. **Nền video** (A-roll) là
đối trọng: sắc độ nào phủ nhiều trên nền bị trừ mạnh (chữ trùng nền sẽ chìm). Chọn sắc điểm cao nhất, GIỮ tính cách màu gốc
(hồng pastel vẫn hồng) nhưng kẹp độ đậm / sáng để đọc rõ → `mau_chinh`, `mau_dam`, `mau_vien`. Không có màu sản phẩm /
thương hiệu rõ (vd gọng kính trong) → màu TƯƠNG PHẢN nền (nền ấm → xanh dương, nền lạnh → vàng).
- Khi nào tự chọn: hồ sơ thương hiệu KHÔNG ghi `mau_chinh`; hoặc hồ sơ `"mau_tu_dong": true`; hoặc cau-hinh `"mau": "tu_dong"`.
  Hồ sơ đã ghi màu (vd SANTAV #6CBE45) → giữ đúng màu brief. Ép tay: cau-hinh `"mau": "#RRGGBB"`; giữ màu hồ sơ: `"mau": "thuong_hieu"`.
- Kết quả: `projects/<du-an>/mau.json` (lý do + nguồn; xoá để dò lại) + `mau.jpg` (dải sắc độ nguồn / nền + ô màu). XEM `mau.jpg`
  khi báo kết quả. Chữ kho team đổi màu nhấn sang màu này (`kho_doi_mau`).
- Thử 20/11: EYEMEDI Kb4 (gọng trong, kệ gỗ ấm) → xanh dương #2F7AEB; Kb5 (hộp kính hồng) → hồng #CC5B65.

## KHO CHỮ CAPCUT CỦA TEAM — 82 kiểu thật (19/11/2026)
- `kho/kho-text.md`: 82 kiểu chữ lấy từ 21 dự án team đã edit trong CapCut (job 11B14 → 11B18, có cả chỉnh tay), 6 nhóm:
  **H** Hook / tiêu đề mở đầu · **K** Từ khoá TO · **T** Ý chính / tính năng · **M** Mô tả / phụ đề · **N** Nhãn có nền / CTA ·
  **D** Chữ đặc biệt (ART vàng 3D, neon, bong bóng). Mỗi kiểu là chữ CapCut thật: font, màu, viền, bóng, hiệu ứng chữ, hoạt ảnh.
  CHỈ ĐỌC phần danh mục + "Quy tắc chọn chữ" ở đầu file (phần `<!--KHO ...-->` cuối file là dữ liệu cho công cụ).
- Tra nhanh: `PY -I SK/scripts/kho_text.py ds [H|K|T|M|N|D]` · `kho_text.py xem <mã>` · `kho_text.py cau <từ khoá>`.
- DÙNG: trong `nhan` của cau-hinh.json thêm `"kho": "<mã>"` (vd `{"khi": "...", "kieu": "chinh", "chu": [...], "kho": "H02"}`)
  → `dung.py` nhân bản ĐÚNG kiểu đó cho chữ (giữ nội dung, thời gian, vị trí do bố cục chọn; tự thu nhỏ khi chữ dài hơn mẫu;
  dùng hoạt ảnh của kiểu, không gắn hoạt ảnh xoay vòng). Chữ không ghi `kho` vẫn theo bộ kiểu chữ `bo_chu` như cũ.
- Chọn theo quy tắc của kho: 1 Hook (H) phủ câu mở đầu → 3–5 Ý chính (T) / Từ khoá (K) dồn vào 2/3 đầu → Nhãn/CTA (N);
  cả video giữ 1 họ font + 1 màu thương hiệu; nhóm D chỉ cho tên quán / khẩu hiệu, 1–2 lần / video. Màu của kiểu là màu
  thương hiệu của dự án gốc — chọn kiểu có màu hợp thương hiệu đang dựng (hoặc chỉ dùng kiểu trắng / đen).
- Font: font cài riêng trên máy người làm kho được thay bằng font kèm skill (đủ dấu tiếng Việt): Montserrat* → Montserrat
  Bold · Be Vietnam Pro / Lexend Deca / Phudu / Helvetica / SVN-Gilroy / UTM Flavour → Be Vietnam Pro cùng độ đậm (Black →
  900). Font / hiệu ứng / hoạt ảnh có mã thư viện CapCut thì CapCut tự tải trên máy khác.
- Bản MP4 xem thử vẫn vẽ chữ theo `bo_chu` (không có kiểu kho) — kiểu kho chỉ hiện đúng trong project CapCut.
- **Câu chữ mẫu** (gộp chung trong `kho/kho-text.md`, mục `## CÂU CHỮ MẪU` cuối file): 1.691 câu chữ trên màn hình của 81 dự
  án (hook, tên SP, CTA theo từng clip). Không đọc cả mục — tra `PY -I SK/scripts/kho_text.py cau <từ khoá>` (ngành / sản phẩm /
  "giỏ hàng"…) để viết chữ nhấn cùng giọng team. Nội dung của khách: chỉ học cách viết, KHÔNG chép nguyên văn cho thương hiệu khác.

## QUY CHUẨN DỰ ÁN V3 (18/11/2026 — áp dụng mặc định)
- **1 dự án = 1 project CapCut**, tên = `-` + tên folder dự án (vd folder `11B17.2 -STV T11_400K` → project `-11B17.2 -STV T11_400K`).
  Mọi video của dự án nối tiếp trên cùng timeline, **ngăn cách bằng điểm đánh dấu** (tên = mã video); nhân sự tự xuất từng
  đoạn theo điểm đánh dấu.
- Clip để chung trong folder dự án, **đặt tên theo mã ở đầu tên file** (vd `O5_thoai.mov`, `O5_tram1.mov`, `O5 kịch bản.txt`)
  → `ghep_du_an.py chia "<folder>"` nhóm theo mã vào `_lam/footage/<mã>/` (liên kết cứng). Clip thoại = clip dài nhất của mã
  (hoặc tên có "thoai"/"noi" → `--aroll`). Ảnh minh hoạ (jpg/png) trong nhóm = cảnh trám ảnh.
- **Phân lớp**: timeline CHÍNH = video thoại đã cắt vấp hoàn chỉnh (không sót vấp, không lặp nội dung), **GIỮ âm thanh trong
  video** (không tách giọng) · cảnh trám = **lớp phủ** "Canh tram" phía trên, tắt tiếng, khớp lời + kịch bản · chữ, tiếng nhấn ở trên.
- **Âm thanh**: KHÔNG lọc bằng ffmpeg; bật bằng chức năng CapCut **Chuẩn hoá âm lượng + Cải thiện giọng nói + Giảm tiếng ồn**
  cho mọi đoạn thoại (`cap_nhat_am.py` chép cấu trúc từ project MẪU `-MAU` người dùng tạo trên máy — thiếu mẫu thì báo để
  nhân sự bấm tay). **Chỉnh màu + làm đẹp: nhân sự tự chỉnh trong CapCut** (AI không đụng).
- **Nhịp thoại**: không cắt cụt — chừa ~0,2s giữa các câu / đoạn, cuối mỗi video dư ~0,4s (0,3–0,5s). Điểm cắt BÁM TIẾNG NÓI THẬT
  (đo độ lớn tiếng, ngưỡng riêng từng clip) chứ không bám mốc giây trong cấu hình; mọi quãng im >= 0,35s bên trong cũng rút còn
  ~0,2s (góp ý 17/11 "còn đoạn trống") — không cắt vào chữ bình thường (phụ âm đầu nhẹ "gh/th" vẫn giữ).
- **Ít hiệu ứng (góp ý 17/11 "quá nhiều chuyển cảnh -> rối")**: cảnh trám vào/ra bằng CẮT THẲNG (hoạt ảnh tắt mặc định,
  `"hoat_anh_tram": true` để bật); chuyển cảnh tối đa 2 / video, cách nhau >= 8s; hiệu ứng cảnh tối đa 2 / video.
- **Chữ trong vùng an toàn**: cỡ chữ CapCut nhỏ hơn ~23% bản cũ (`chu.PX_PER_SIZE` 5.2) và tự xuống dòng trong 78% chiều ngang
  (`chu.LINE_MAX`) -> không tràn mép, né cột nút TikTok bên phải.
- **Chữ + tiếng đa dạng**: mỗi chữ 1 kiểu hiện CapCut xoay vòng (`chu.ANIM_POOL`: pop-up, bounce-in, zoom-in, spring, flip-up,
  mini-zoom · slide-up, wipe-right, grow, slide-left, showing-up), tiếng nhấn đi theo đúng kiểu hiện.
- Quy trình: `chia` → mỗi mã: `chuan_bi.py footage` + `cat_sach.py` (kịch bản → `kich-ban.txt`) + viết cau-hinh (`"ma": "<mã>"`) + `dung.py projects/<mã>
  --pngs --capcut --chi-spec` → `ghep_du_an.py ghep "<folder>" <mã1> <mã2> …` (CapCut đóng hẳn; mặc định cập nhật tại chỗ).
- Hỏi hết thắc mắc 1 lần ngay đầu; quyền đã cấp thì tự làm; xong / rõ yêu cầu nào thì phản hồi rõ ngay.

## Câu hỏi đầu (1 lần duy nhất) và lệnh hàng loạt
Đọc yêu cầu → đối chiếu bảng dưới → gom MỌI mục còn thiếu vào **1 lượt hỏi** (AskUserQuestion / 1 tin nhắn). Mục có mặc
định thì KHÔNG hỏi, tự dùng mặc định và ghi vào báo cáo cuối. Sau lượt hỏi đó: **làm tới xong, không hỏi lại** — chỗ không
chắc thì tự quyết theo quy tắc của skill và liệt kê ở báo cáo cuối ("chỗ đã tự quyết"). Ngoại lệ duy nhất: CapCut đang mở
khi tới bước ghi project → nhờ đóng (không tự tắt).

| # | Thông tin | Bắt buộc? | Mặc định nếu không nói |
|---|---|---|---|
| 1 | Thư mục footage (mỗi video 1 thư mục) | bắt buộc | — |
| 2 | Thương hiệu (mã hồ sơ `thuong-hieu/<ma>.json`) | bắt buộc | chưa có hồ sơ → hỏi theo mẫu hồ sơ ở dưới |
| 3 | Kịch bản / thứ tự cảnh (để xếp cảnh trám đúng lời) | không | brief của hồ sơ, không có thì theo lời nói |
| 4 | Mã video / tên project | không | tên thư mục footage |
| 5 | Chữ thumbnail (dòng 1 dải màu / dòng 2 chữ to) | không | tự rút từ câu hook đầu hoặc brief, ≤ 14 ký tự/dòng |
| 6 | Kịch bản / brief | không | brief trong hồ sơ thương hiệu; không có thì theo lời nói |
| 7 | Clip người nói | không | clip dài nhất |
| 8 | Câu kêu gọi (nút giỏ hàng hiện từ đâu) | không | câu có "giỏ hàng / mua ngay / link" cuối video |
| 9 | MP4 xem thử | không | KHÔNG (nhân sự tự xuất trong CapCut) |
| 10 | Ghi chú riêng (clip không dùng, chữ bắt buộc…) | không | không có |
| 11 | Ngành / loại video / yêu cầu cách dựng ("sôi động", "sang", "ít chữ"…) | không | ngành theo hồ sơ, loại video tự đoán; ghi lời người dùng vào `yeu_cau` (xem CÔNG THỨC DỰNG) |

**Đọc file đi kèm trước khi hỏi:** thư mục footage có file tên chứa "kịch bản"/"kich-ban" (lời thoại) hoặc "ghi chú"/
"ghi-chu" (thumbnail, chữ bắt buộc, clip không dùng, thứ tự cảnh) → đọc và áp dụng, không hỏi lại những gì đã ghi (tên có dấu
hay không dấu đều nhận). Thư mục thương hiệu (vd `D:\Khách hàng\<TÊN>\`): "01 - Nhận diện thương hiệu" (Logo, Màu thương
hiệu), "02 - Brief và kịch bản" (Brief, Từ cấm riêng, Số liệu được phép) → dùng khi tạo hồ sơ; "03 - Mẫu tham khảo" chỉ để
tham khảo.

**Lệnh hàng loạt** (nhân sự dán mẫu "DỰNG HÀNG LOẠT" trong sổ tay — danh sách nhiều video, mỗi dòng: thư mục | mã |
thumbnail | ghi chú): kiểm đủ mục bắt buộc cho TẤT CẢ video ngay đầu, hỏi 1 lần nếu thiếu, nhờ đóng CapCut 1 lần,
rồi dựng LẦN LƯỢT từng video (mỗi video 1 dự án `projects/<ma>`, `--moi` lần đầu), không dừng giữa chừng; video nào lỗi thì
ghi lại và làm tiếp video sau. Cuối cùng báo 1 bảng: video · project CapCut · ảnh thumbnail · chỗ đã tự quyết · lỗi (nếu có).
Chạy các bước nặng (chuẩn bị footage, dựng) dưới nền; kiểm ổ đĩa ≥ 2 GB × số video trước khi bắt đầu.

**Gói dựng theo bảng giá TechPro 2026** (`"goi"` trong cau-hinh.json):
- `"basic"` (oneshot – 1 bối cảnh, 1 shot; hậu kỳ "3 text + 3 sound đầu video"): KHÔNG cảnh trám, KHÔNG hiệu ứng cảnh /
  chuyển cảnh; đúng **3 chữ = thumbnail (dải trên) + 2 chữ nhấn trong ~15–20s đầu**, mỗi chữ 1 tiếng (thumbnail whoosh, chữ
  pop/whip); không ding/cash. Không nút giỏ hàng nếu `"cta": false`. Vẫn cắt vấp, giữ nhãn "Hợp tác quảng cáo" + dòng
  pháp lý (bắt buộc, không tính vào 3 chữ). Nhiều cảnh cận tay thao tác → chữ được đè nhẹ lên tay/thân (`trong_so_nguoi`
  0,4, ngưỡng bỏ chữ 2,0) nhưng KHÔNG đè mặt.
- Gói khác (Standard / Delux / Premium…) = mặc định đầy đủ (cảnh trám, 7–20 chữ + tiếng theo kịch bản).
Khách chưa có logo → `"logo": ""` và `"logo_chu": ""` trong hồ sơ: không đặt logo.

**Nhiều thương hiệu trong 1 lệnh** (mẫu "DỰNG NHIỀU THƯƠNG HIỆU": mỗi dòng thêm cột thương hiệu): mỗi video dùng hồ sơ
của đúng thương hiệu dòng đó (`"thuong_hieu"` trong cau-hinh.json của từng dự án — dung.py nạp hồ sơ theo từng dự án). Kiểm
ngay đầu: thương hiệu nào chưa có hồ sơ → hỏi gộp 1 lần theo mẫu hồ sơ (có thể nhiều khối hồ sơ trong 1 tin nhắn).

**Từ cấm KHÔNG cần nhân sự điền**: `thuong-hieu/tu-cam-co-ban.json` = từ cấm cơ bản theo luật quảng cáo ("chung") + theo
ngành ("nganh": my-pham, thuc-pham-chuc-nang, me-va-be, thuc-pham, gia-dung) + câu bắt buộc của ngành; `thuong_hieu.py` tự
gộp với `tu_cam` RIÊNG của khách (chỉ ghi khi brief có thêm). `dung.py` quét chữ trên màn hình + lời nói giữ lại, in
"!! TỪ CẤM…": chữ trên màn hình có từ cấm → BẮT BUỘC sửa chữ; lời nói có từ cấm → cắt câu đó (nếu không làm gãy ý) hoặc
ghi vào báo cáo cuối. Sửa / thêm từ cấm cơ bản: chỉ sửa file json này.

**Hồ sơ thương hiệu chưa có** → nhân sự dán mẫu "HỒ SƠ THƯƠNG HIỆU" (mã · tên IN HOA · sản phẩm + đơn vị công bố · ngành ·
màu chính/màu đậm · logo · nút kêu gọi · màu bao bì · tên riêng hay nghe sai · (từ cấm RIÊNG nếu brief có) · số liệu được phép + nguồn · brief ·
hoạt chất in nghiêng) → tạo `thuong-hieu/<ma>.json` từ `_mau.json` rồi làm tiếp, không hỏi thêm.

## Chung
- `SK` = thư mục skill này. `PY` = Python có faster-whisper, numpy, pillow, onnxruntime (`SK/.venv/Scripts/python.exe` nếu cài theo README). Luôn chạy `PY -I`.
- **Mac (03/12/2026):** `bash SK/cai-dat/cai-dat-mac.sh` (cài/cập nhật qua Homebrew). PY trên Mac = `SK/.venv/bin/python`. Khác biệt máy gom ở `scripts/nen_tang.py`: thư mục CapCut Mac `~/Movies/CapCut/User Data` (bản App Store: `~/Library/Containers/com.lemon.lvoverseas/...`; ghi đè: biến `CAPCUT_USER_DATA` hoặc `capcut_drafts` trong may.json), CapCut đang mở = `pgrep -x CapCut`, Chrome trong /Applications, capcut-cli gọi không qua shell. CHƯA dựng thử trên Mac thật.
- Cài máy mới: bấm đúp `SK/cai-dat/CAI-DAT.cmd` (tự cài + tải mọi thứ theo `cai-dat/lien-ket.json`). Kiểm: `PY -I SK/scripts/kiem_may.py` phải in SẴN SÀNG. Tiếng nhấn: `PY -I SK/scripts/tao_sfx.py` (tự tổng hợp, không bản quyền).
- Mỗi video = 1 thư mục dự án `<nơi làm việc>/projects/<du-an>/` (raw/, transcript.json, cau-hinh.json, du-an.json…).

## Hồ sơ thương hiệu (`SK/thuong-hieu/<ma>.json`) — làm 1 lần cho mỗi khách
Chép `_mau.json` → `<ma>.json`, điền: `mau_chinh` / `mau_dam` / `mau_vien` (màu chữ, viền thumbnail), `logo` (đường dẫn PNG; hoặc ghi `"logo"` trong cau-hinh.json của dự án), `cta` ("GIỎ HÀNG"…), `nhan_qc.tag` + `nhan_qc.phaply` (tên sản phẩm + đơn vị công bố — luật quảng cáo), `tu_cam` (từ cấm của brief + luật), `mau_san_pham` (MÀU BAO BÌ để máy dò sản phẩm, vd xanh lá nhãn chai), `tu_vung` (tên riêng cho Whisper nghe đúng), `nganh` + `nganh_tra_loi` + `facts` (số liệu được phép lên video kèm nguồn), `brief` (file text brief). Ví dụ đầy đủ: `thuong-hieu/santav.json`. Dự án chọn bằng `"thuong_hieu": "<ma>"` trong cau-hinh.json.
**Không đưa brief/logo/footage của khách vào repo skill** — để trên máy, trỏ đường dẫn.

## Style cố định (đã có trong `scripts/dung.py`)
- **KHÔNG chạy phụ đề suốt video** — chỉ **chữ nhấn nhá** (`nhan`) đúng lúc nói. `"phu_de": true` mới bật phụ đề.
- **CHỈ 2 KIỂU CHỮ** (nhiều kiểu thì rối): `chinh` = chữ MÀU CHÍNH IN HOA, viền trắng + bóng (câu nhấn, câu hỏi, câu chốt) · `nen` = chữ trắng trên nền màu chính bo góc (tên sản phẩm, lợi ích, liệt kê). Dáng của 2 kiểu đổi theo **bộ kiểu chữ** (`bo_chu`, xem mục BỘ KIỂU CHỮ ở trên). Không emoji, không tô màu từ khoá, không đổi font. Font Be Vietnam Pro (kèm trong `fonts/`, OFL).
- **CHỮ LÀ CHỮ CAPCUT THẬT** (sửa được): chữ nhấn, thumbnail, nút kêu gọi, nhãn QC, dòng pháp lý; chỉ logo là ảnh. Máy CapCut vẽ chữ lỗi ("Input text") thì đặt `"chu_capcut": false` trong `SK/may.json` → chữ thành ảnh PNG.
- Thumbnail ở khung đầu (`thumb`, `thumb_dur` 2s, `thumb_size`): dòng 1 = chữ trắng trên dải màu thương hiệu bo góc, các dòng sau = chữ TO màu thương hiệu ExtraBold viền trắng dày + bóng (2 chữ CapCut thật: track Thumbnail + Thumbnail 2). Mỗi dòng ≤ ~14 ký tự; câu dài thì `thumb_size` 48–56. Không chạy MP4 vẫn có ảnh `out_thumb` (khung đầu + logo + chữ). Logo góc trái trên, nhãn "Hợp tác quảng cáo" góc phải trên.
- Track CapCut: Hinh chinh (A-roll tắt tiếng xen cảnh trám) · Giong (giọng GỐC, không lọc) · Logo · Thumbnail · Nhan nha 1..n · Gio hang · Nhan quang cao · Dong phap ly · SFX (+ SFX 2… khi chồng) · (Nhac nen nếu bật).

## Quy tắc bắt buộc (rút ra từ góp ý thật của người dùng — làm đúng từng điểm)
1. **Chữ TUYỆT ĐỐI không che sản phẩm và nhân vật.** Bố cục tự động (`bo_cuc.py`): bản nháp không chữ → u2net tách người → vùng mặt/người; màu bao bì → vùng sản phẩm; trọng số cấm 40/20/30. Chữ không còn chỗ trống thì BỎ (in "Bỏ chữ nhấn vì không còn chỗ trống"), không ép. Cảnh cận sản phẩm: KHÔNG đặt chữ. Nút kêu gọi + dòng pháp lý cũng đi qua bố cục.
2. **Vị trí: luôn CĂN GIỮA ngang, dọc chỉ ở 2 dải cố định** (`chu.ROWS`: dải trên y 260/340/430 — trên đầu người, dưới logo; dải dưới 1120/1240). Thử cỡ 100/85/72/62%. `vi_tri: tren|duoi` ép dải. **Luôn XEM `bang-bo-cuc.jpg`** (đỏ = mặt, vàng = sản phẩm, `c=` điểm đè).
3. **Chữ ĐỒNG BỘ GIỌNG:** mốc chữ = lúc tiếng nói bắt đầu THẬT (đo độ lớn tiếng quanh mốc Whisper, `onset()`), hiện sớm `chu_som` 0,08s; hiệu ứng vào CapCut 0,25s. Không đẩy chữ lùi quá 0,25s (lệch giọng) — chữ quá ngắn thì bỏ. `khi` phải là đúng cụm lời đầu tiên của ý đó (không phải từ giữa câu).
3b. **Nhịp "chữ trước – cảnh sản phẩm sau":** cảnh cận sản phẩm chiếm cả khung → mỗi ý chính: chữ hiện trên hình NGƯỜI NÓI ~1,5–2s (`"den"` = giây cảnh trám bắt đầu) RỒI cảnh trám vào. Câu mà hình đã tự nói rõ thì không cần chữ. Mọi chữ tự tắt khi chữ sau hiện; mỗi chữ ≥ 1,2s; không đặt chữ khi thumbnail còn hiện.
4. **Cảnh trám ÍT mà CHẤT, XẾP THEO KỊCH BẢN (V2):** mỗi cảnh ≥ 4s (`tram_min`), có nội dung rõ (điểm `tram.py` < 0,4 → BỎ, giữ hình người nói — `tram_diem_min`), tối đa ~1 cảnh / 9s video (`tram_toi_da`, giữ cảnh điểm cao + dài nhất). Không rải nhiều cảnh ngắn vô nghĩa. **Mỗi cảnh trám phải minh hoạ ĐÚNG câu đang nói / đúng đoạn kịch bản**: xem bảng ảnh mỗi 2s của clip, ghi `"tim_trong": [a,b]` cho TỪNG cảnh (thiếu là dung.py cảnh báo); không có `tim_trong` thì lần dùng sau của cùng clip lấy đoạn SAU lần trước (theo thứ tự quay = thứ tự kịch bản). `"tranh"` loại vùng xấu (chai nghiêng/lộn ngược, mờ, bẩn, móp), `"san_pham": true` = cận sản phẩm. Bỏ 0,5s đầu/cuối clip, ưu tiên máy ổn định; khe người nói < 1s giữa 2 cảnh trám tự lấp. **XEM `bang-tram.jpg` TỪNG DÒNG** (đầu | giữa | cuối + LỜI ĐANG NÓI): hình phải khớp lời và theo đúng trình tự kịch bản — sai thì sửa `tim_trong` rồi dựng lại.
5. **Cắt vấp: NÓI SAI RỒI NÓI LẠI → BỎ TRỌN ĐOẠN NÓI SAI** (góp ý 18/11: "nói sai và nói lại đoạn nào thì cắt bỏ cả đoạn nói sai, chỉ lấy từ đoạn nói đúng"): bỏ từ ĐẦU câu/cụm bị nói hỏng tới ngay trước chỗ bắt đầu nói lại, giữ LẦN NÓI ĐÚNG CUỐI; KHÔNG ghép nửa câu sai với nửa câu đúng, KHÔNG cắt lắt nhắt giữa câu (tiếng đệm lướt nhanh giữa câu giữ lại; mảnh lời < 0,8s kẹp giữa 2 chỗ cắt thì bỏ; chỉ cắt khoảng lặng >= 0,6s). **Phiên âm NGUYÊN VĂN** (`chuan_bi.py` dùng câu mồi kiểu nói vấp + không nối ngữ cảnh, để Whisper KHÔNG "dọn sạch" chữ nói lặp / nói dở — trước đây vì Whisper dọn sạch nên sót đoạn nói hỏng, vd "Hệt như một chiếc giường" + "Hệt như một chiếc giường di động mini"; dự án cũ: `chuan_bi.py nghe-lai <du-an>`). `cat_vap.py` tự tìm (chỉ tính là nói lại khi có ngập ngừng trước lần nói lại, bỏ qua lặp từ phổ biến) — vẫn ĐỌC LẠI từng chỗ. `dung.py` đặt mọi điểm cắt ở chỗ im giữa 2 từ, cuối đoạn kéo tới khi đuôi từ tắt hẳn nhưng KHÔNG BAO GIỜ lấn vào từ đầu tiên của đoạn đã bỏ (lỗi cũ: dính "Vừa…" của lần nói hỏng); mỗi vết cắt giọng làm mờ 15–20 ms. Không chia 2 `keeps` giữa 1 câu. **AI phải ĐỌC LẠI từng câu của bản nguyên văn**: câu bỏ dở không lặp lại chữ nào (vd "Đấy em này nhớ…" rồi im) cũng là đoạn hỏng → bỏ.
6. **Không có đoạn chớp:** đoạn người nói < 0,6s kẹp giữa/ngay trước cảnh trám tự được lấp. In track chính (spec.json) kiểm lại.
7. **Chuyển cảnh CapCut ĐA DẠNG theo ngữ cảnh + phong cách** (`bo_chuyen` trong dung.py, danh sách ở `kho/cong-thuc.json` "chuyen" — xem mục ĐA DẠNG): người nói → trám · → cận sản phẩm (ánh sáng, không chớp trắng) · trám → trám khác cảnh · trám → người nói. Không lặp kiểu vừa dùng, 2 phía ≥ 1,5s, cách nhau ≥ `chuyen_cach`, tối đa `chuyen_toi_da`. **Hiệu ứng cảnh** `hieu_ung_capcut` ≤ `hieu_ung_toi_da` (không chớp / lắc, không ngay mở đầu). **Hiệu ứng chữ** vào/ra CapCut cho mọi chữ (pop-up/slide-up, fade-out).
8. **Tiếng nhấn NHIỀU, NGHE RÕ, KHỚP HÌNH, ĐA DẠNG** (-6…-12 dB so với file, dưới giọng -14 LUFS): mỗi điểm nhấn 1 tiếng theo VAI (kho_tieng.py) — chữ có tiếng ĐÚNG LÚC CHỮ BẬT LÊN, cùng họ với kiểu hiện; vào cảnh trám, chuyển cảnh, tên sản phẩm (lấp lánh), giá / ưu đãi (coin), câu hỏi, cao trào 1s trước tên sản phẩm, câu chốt, nút kêu gọi; tiếng của chữ luôn thắng tiếng chuyển cảnh khi trùng giờ; chữ bị bỏ thì không còn tiếng; xoay vòng không lặp liền nhau; tiếng thư viện CapCut thay vào khi kho có. `"sfx_db": ±3` chỉnh chung.
9. **KHÔNG lọc âm, KHÔNG chỉnh màu (V2):** giọng giữ GỐC — không khử nhiễu / cắt tần số (làm méo giọng), không nén; chỉ tăng/giảm âm lượng tới gần -14 LUFS nhưng KHÔNG để đỉnh vượt -1 dB (giọng có đỉnh cao thì giữ nhỏ hơn và tiếng nhấn tự hạ theo). Hình giữ GỐC — không chỉnh màu, không mịn da / làm đẹp (khoá `grade` cũ bị bỏ qua); người dựng chỉnh màu và "Giảm tiếng ồn" trực tiếp trong CapCut nếu cần. Chỉ bật lọc âm khi người dùng yêu cầu rõ (`"loc_tap_am": 1–3`). Cảnh trám luôn tắt tiếng.
10. **Nhạc nền: KHÔNG tự chèn** — người dùng chọn nhạc có quyền thương mại trong thư viện CapCut (TikTok yêu cầu với video quảng cáo).
11. **Nguyên tắc TikTok:** chữ trong vùng an toàn (y 220–1520, không sát mép phải); hook 3s đầu; nhãn "Hợp tác quảng cáo"; không từ cấm/claim y tế; số liệu chỉ từ `facts`; 9:16 1080×1920; -14 LUFS.
12. **Sửa TẠI CHỖ project đang góp ý, không tạo v2/v3:** `--capcut` mặc định cập nhật project ghi trong `du-an.json` (`cap_nhat.py`: dựng vào `<tên>__moi`, chuyển bản cũ — không xoá — sang `projects/<du-an>/_draft-cu/`, giữ draft_id, sửa danh sách CapCut). Chỉ giữ 1 bản sao lưu gần nhất. `--moi` = tạo project mới (lần đầu). CapCut phải ĐÓNG HẲN (kể cả khay) — nhờ người dùng, không tự tắt. Ổ đĩa phải còn ≥ 2 GB; thiếu thì báo, không tự xoá project khác.

## FONT KÈM SKILL — 1.200 FONT, KHÔNG CẦN CÀI FONT VÀO CAPCUT (03/12/2026)
Mọi font nằm trong `fonts/`: 34 font OFL gốc + **972 font Google Fonts** (OFL, 507 họ có tiếng Việt, mỗi họ tối đa 3 độ đậm, bỏ font
Trung/Nhật/Hàn nặng) xếp nhóm `fonts/google/{khong-chan,co-chan,viet-tay,trang-tri,go-may}/` + **195 font UTM** (`fonts/utm/`).
Danh sách + tên gọi: `fonts/DANH-SACH-FONT.md`; bảng mẫu mỗi nhóm `fonts/<nhóm>/bang-font*.jpg` — XEM bảng khi chọn font.
Khi dựng, font được chép vào `projects/<dự án>/font/` và draft trỏ thẳng tới file đó -> máy nào có skill mở project là đúng font.
- Đổi font 1 chữ nhấn (kiểu kho TTxx / kho team): `"font": "<tên>"` trong mục `nhan`; cả video: `"font_chu": "<tên>"` trong `cau-hinh.json`.
  Tên: "Dancing Script", "Phudu 900" (số = độ đậm; không ghi lấy 700 hoặc đậm nhất), "UTM Avo"; không phân biệt hoa thường
  (`kho_text.tim_font`). Sai tên -> in "! Không có font" và giữ font của kiểu.
- Kiểu kho team dùng font không kèm skill (Phudu-Black, LexendDeca-SemiBold, Inter, Montserrat-ExtraBold, UTM Flavour…) nay tự lấy đúng họ
  + độ đậm gần nhất trong kho, chỉ đổi sang Be Vietnam Pro khi không có họ đó (vd SVN-Gilroy).
- Thêm font: chép .ttf vào `fonts/<nhóm>/` rồi chạy `PY -X utf8 scripts/font_kho.py` (kiểm đủ dấu — thiếu thì chuyển sang
  `fonts/_thieu-dau/`, viết lại fonts.css, bảng mẫu, danh sách).
- Font UTM THIẾU vài dấu câu (– — “ ” ‘ ’ •): ký tự thiếu hiện thành dòng quảng cáo "Font chữ UTM sử dụng bảng mã Unicode…". Skill tự đổi
  sang dấu thường (`kho_text.UTM_DAU`) cả trong CapCut lẫn bản xem thử. Không dùng "…" với font UTM — viết "...".
- Bản quyền: font Google là OFL (dùng thương mại được). Font UTM KHÔNG phải OFL — người dùng chọn đưa vào repo riêng tư 03/12/2026, tự chịu
  rủi ro; KHÔNG dùng font UTM trong bản thương mại TechPro Edit AI khi chưa có giấy phép.

## CHỮ TẦNG — chữ nhấn có thiết kế, không còn "cơ bản" (02/12/2026, mặc định bật)
Người dùng: "text edit cho video vẫn cơ bản lắm". Mỗi chữ nhấn kiểu kho (TTxx / kho team) giờ là 1 thiết kế nhiều tầng, VẪN là
1 chữ CapCut thật sửa được (nhiều khoảng kiểu trong cùng chữ) — `scripts/chu_tang.py`, dùng chung cho CapCut (`kho_text.ap_kho`) và
bản MP4 xem thử (`chu.html_kho`):
- **Từ khoá nổi**: cụm đắt nhất (số, giá, %, "siêu / cực …", tặng / giảm / miễn phí / hời / chính hãng…) đổi màu nhấn + to hơn.
  AI viết `nhan` nên ĐÁNH DẤU từ khoá bằng sao: `"chu": ["Đổi sang", "GỌNG *SIÊU NHẸ*"]` (tối đa 2 cụm / chữ). Không đánh dấu thì tự tìm.
- **Phân tầng**: chữ 2 dòng -> dòng có từ khoá TO (x1,1), dòng kia nhỏ (x0,72) làm nhãn dẫn. Viết chữ nhấn thành 2 dòng: 1 dòng
  ngắn dẫn + 1 dòng ý chính.
- **Chiều sâu**: chữ không hộp -> bóng khối sắc + viền tối mảnh; từ khoá màu tối -> viền trắng. Chữ có hộp: từ khoá màu nhấn /
  vàng / đen tuỳ tương phản với hộp. Từ khoá không bao giờ trùng màu viền.
- Tắt: `"chu_tang": false`. Ảnh so sánh: `demo-chu-2026/CHU-TANG-TRUOC-SAU.jpg`, 45 kiểu: `demo-chu-2026/chu-tang/KHO-TEXT-*.jpg`.

## QUY CHUẨN THIẾT KẾ CHỮ 2026 (30/11/2026)
Trước khi viết `nhan` của mỗi video: ĐỌC `SK/skill-chu-2026/SKILL.md` (cũng là skill riêng `/video-text-design-2026`,
bộ cài tự liên kết). Tóm tắt luật: tối đa 2 font + 3 màu chữ / video; chỉ font trong `SK/fonts/` (đã kiểm đủ dấu tiếng
Việt); 30 kiểu chữ quy chuẩn TS01–TS30 ánh xạ sang TT dựng được (kiểu chưa dựng được ghi rõ — không giả); hiệu ứng
vào 0,15–0,4s cho hook / từ khoá, 0,4–1s cho chữ sang; giá / ưu đãi chỉ từ brief; chấm điểm 100 (≥ 80 mới giao, sai
chính tả / sai thông tin / mất dấu / che nội dung thì KHÔNG giao dù điểm cao) — ghi điểm vào `nhat-ky.md`.

**Hệ chữ đã GỘP vào skill này (30/11/2026) — tự chạy khi dựng, không cần gọi skill khác:**
1. `noi_dung.py` nhận loại từng câu → vai chữ (hook, ý, từ khoá, giá, ưu đãi, tên SP, CTA, danh sách, mô tả).
2. `cong_thuc.phong_cach_chu`: ngành → 1 trong 3 phong cách (`kho/bo-chu-nganh.json`, 16 ngành × 3), chọn theo nội dung
   video, đổi giữa các video; ép bằng `"phong_cach_chu"` (cau-hinh hoặc hồ sơ thương hiệu). Phong cách → kiểu TT cho
   từng vai (45 kiểu `kho/kieu-tiktok.json`, 31 font OFL đủ dấu trong `fonts/`).
3. **Chuyển động chữ** (`kho/chuyen-dong-chu.json`, gói TechPro Text & Motion): nhóm phong cách (bán hàng / review /
   chuyên gia / sang / vui) + vai → họ chuyển động (bật, nảy, hiện dần, trượt, giãn, phóng, xoay, mờ → rõ, gõ chữ) →
   hiệu ứng vào CÓ THẬT của CapCut + thời lượng + tiếng nhấn. `dung.py` bỏ hoạt ảnh mẫu của kiểu kho và gắn hiệu ứng
   này cho từng chữ (in dòng "Chuyển động chữ theo phong cách: …"). Tắt: `"chuyen_dong_chu": false`.
4. Demo cho khách / team: `PY -X utf8 SK/skill-chu-2026/demo_motion.py <ra.html> <thư mục khung .jpg> [dự án…]`.
Đã thử 30/11 Kb4: phong cách Tối giản thanh lịch → hook `blur`, tên SP `mini-zoom` / `zoom-in`, ý `fade-in`, ưu đãi
`showing-up`, từ khoá `concentrate`; CapCut gắn 6/6 chữ.

## KHO THƯ VIỆN CAPCUT: NHÃN DÁN + CHUYỂN CẢNH (03/12/2026, mặc định bật)
`scripts/tai_nguyen_capcut.py` — nguồn THẬT: project người dùng thả sẵn tài nguyên trong CapCut ("-KHO TAI NGUYEN") + bộ nhớ đệm
danh mục của CapCut (`Cache/ressdk_db/*/rp.db`, các mục người dùng đã cuộn qua). Kho: `kho/nhan-dan.json` (357 nhãn dán, nhóm gia ·
cta · moi · hoi · dung · tim · lap_lanh · wow · vui · qua; bỏ lễ hội / bạo lực / chữ Nhật-Trung) và `kho/chuyen-canh-capcut.json`
(69 chuyển cảnh thư viện chia 5 phong cách). capcut-cli `add-sticker` ghi thiếu ~40 trường -> KHÔNG dùng; module chép KHUÔN material
+ segment thật, chỉ đổi mã / tên / đường dẫn, ghi vào MỌI bản nội dung (draft_content.json + template-2.tmp — ghi 1 bản thì bước
sau chép đè mất).
- Nhãn dán theo câu (`ke_hoach_nhan_dan`) — **ÍT, chỉ câu mạnh** (03/12 người dùng: "chưa phù hợp, hơi nhiều"): giá / ưu đãi ->
  SALE, tiền · kêu gọi -> mũi tên, bấm · câu hỏi -> suy nghĩ. KHÔNG dán câu kể, chi tiết, lợi ích, cảm nhận, mở đầu. Tối đa: bán hàng 2,
  vui 3, review 1, chuyên gia 0, sang 0. Bỏ nhãn chữ Nhật/Hàn, kawaii, subscribe/follow/youtube (lọc cả lúc dùng). Cách nhau ≥ 8s,
  không trong 1s đầu / lúc thumbnail, KHÔNG lúc cảnh trám (cận SP) đang phủ, đặt 2 bên vai (x ±0,58), cỡ 0,32 (`"nhan_dan_co"`), 2,2s.
  Track "Nhan dan". Tắt: `"nhan_dan": false`; số lượng: `"nhan_dan_toi_da"`.
- Chuyển cảnh thư viện (`doi_chuyen_canh`): TỐI ĐA 1 / video (`"chuyen_canh_thu_vien_toi_da"`) — chuyển cảnh đầu tiên đổi sang chuyển cảnh thư viện CÙNG phong cách
  (sang_trong: Light Pass, Soft Focus, Gold Frame Wipe… · nang_dong: Slam Merge, Panel Scale, Line Swipe… · cong_nghe: Rgb Shift,
  Pixel Flick… · de_thuong: Bubble Diffusion, Flower Portal… · co_dien: Torn Paper Up, Polaroid Fold…). Tắt:
  `"chuyen_canh_thu_vien": false`. Lint báo INFO "unknown-effect-slug" cho các mã này là BÌNH THƯỜNG (mã thư viện).
- Thêm tài nguyên: người dùng mở CapCut, thả thêm nhãn dán / chuyển cảnh vào project "-KHO TAI NGUYEN" (hoặc cuộn qua các danh
  mục), lưu, ĐÓNG CapCut -> `PY -X utf8 SK/scripts/tai_nguyen_capcut.py thu` rồi commit 2 file kho. Xem: `… xem`.
- Đã dựng thử 03/12 Kb4 (project mới "EYEMEDI KB4 (MIKE V2) v7"): 1 nhãn dán (nhóm sang) + 1 chuyển cảnh Line Swipe có trong cả 2
  bản nội dung, lint 0 lỗi. CHƯA kiểm: mở trong CapCut xem hiển thị; máy khác CapCut tự tải theo mã (giả định như tiếng thư viện).

## ĐA DẠNG BẰNG TÀI NGUYÊN CAPCUT (30/11/2026)
Người dùng: "chưa thấy khác biệt, dùng nguồn tài nguyên của CapCut để đẩy đa dạng". Trước đó skill khoá 9 hiệu ứng cảnh
"mượt", tối đa 2, cảnh trám không chuyển động. `scripts/da_dang_capcut.py` lập kế hoạch từ kho CapCut thật
(`kho/capcut.json`: 311 hiệu ứng cảnh, 59 hiệu ứng người, 93 hoạt ảnh kết hợp video), `dung.py --capcut` gắn vào draft:
- **Hiệu ứng cảnh theo câu** (`CANH_NOI_DUNG`): giá / ưu đãi → kim tuyến, sparkle, confetti · thương hiệu → leak, gleam,
  halo · mở đầu / câu hỏi → zoom-lens, camera-focus · so sánh → dual-screens, blinds · kêu gọi → tim, sao · lợi ích /
  cảm nhận → nắng, sương, bướm · chi tiết SP → gleam, mini-stars, halo. Số lượng theo nhóm: bán hàng / vui 5, review 4,
  chuyên gia / sang 3; cách nhau ≥ 3s; không trong 1s đầu; LUÔN loại chớp / rung / nhấp nháy / nhiễu / glitch (`CAM`);
  sang / chuyên gia không dùng tim, bướm, confetti.
- **Cảnh trám chuyển động suốt cảnh** (`CAM_TRAM`, image-anim --combo): zoom-1/2, pan trái/phải, sway, bounce theo nhóm —
  chỉ cảnh không có hoạt ảnh vào / ra riêng.
- **Hiệu ứng người** (nhóm vui / bán hàng, 1 lần ở câu cảm nhận / kêu gọi / lợi ích, không trùng cảnh trám).
- Chữ hiệu ứng lặp (`capcut_chu_lap`): TẮT — capcut-cli 0.33.1 bỏ qua `--combo` của text-anim (đã thử).
- Chuyển cảnh theo nội dung không còn chớp trắng (giá / ưu đãi / CTA dùng pull-in, twinkle-zoom, light-sweep).
In dòng "Tài nguyên CapCut theo nội dung: …". Tắt từng phần: `capcut_hieu_ung_canh`, `capcut_cam_tram`,
`capcut_hieu_ung_nguoi` = false. Đã gắn thật Kb4 30/11: 3 hiệu ứng cảnh (halo-2, sunset-4, gleam-1), 8/8 cảnh trám có
hoạt ảnh (4 chuyển động suốt cảnh), 6/6 chữ, 1 chuyển cảnh ở vết cắt. Ảnh tổng hợp: `demo-chu-2026/TAI-NGUYEN-CAPCUT.jpg`.

## MÀU CHỮ NỔI TRÊN VIDEO (30/11/2026)
Người dùng: "màu text phụ thuộc màu sản phẩm, màu video, màu nhãn hiệu, đảm bảo nổi bật". Hai lớp:
1. `mau_tu_dong.py` chọn màu nhấn từ logo / màu bao bì / cảnh cận sản phẩm, trừ điểm màu trùng nền (như cũ).
2. **Mới — `dung.py` đo nền từng chữ**: lúc dò bố cục, lấy màu nền ở dải chữ sẽ nằm (trên đầu / ngực) trong đúng thời
   gian chữ hiện; so với THỨ NẰM SÁT màu nhấn (hộp màu nhấn → chữ trắng trên hộp; viền đậm → viền; không có → cảnh quay).
   Tương phản < 3 → `mau_tu_dong.noi_bat` GIỮ SẮC (tông thương hiệu), làm đậm hơn trên nền sáng / sáng hơn trên nền
   tối, vẽ lại ảnh chữ; CapCut nhận màu riêng từng chữ (`kho_text.ap_kho` muc "mau"). Kiểu không có màu nhấn (chữ
   trắng / đen) không đổi. In dòng "Màu chữ chỉnh cho nổi trên nền …". Tắt: `"mau_noi_bat": false`.
Giới hạn đã thấy 30/11: dòng chữ nhỏ (TT25, dòng 1 của TT38) trên nền rối vẫn chỉ đạt tương phản ~2,5–3,4 — nên dùng kiểu
có viền / hộp cho chữ quan trọng.

## GÓI TechPro Text & Motion V2 (30/11/2026)
Dữ liệu ở `SK/skill-chu-2026/tham-khao-v2/` (500 biến thể kiểu, 200 chuyển động, 150 bảng màu, 100 bố cục, 40 ngành,
100 font ứng viên) + `CHI-MUC-100-SKILL.md` (100 skill con, mỗi skill 1 dòng việc). Đã dùng thật: 40 ngành của gói ánh
xạ về 16 ngành có bộ chữ (`cong_thuc.BIDANH`: nước hoa, chăm sóc cá nhân → mỹ phẩm; thú cưng → mẹ và bé; bảo hiểm →
tài chính; khách sạn → du lịch; B2B SaaS, gaming → công nghệ; sự kiện, vệ sinh nhà → dịch vụ…); background-aware-color /
brand-aware / product-aware = phần màu chữ nổi + bố cục né người & sản phẩm đã có. Chưa làm (gói tự ghi chỉ là đặc tả,
dự phòng hiện dần): chữ 3D, chrome, kính, lông, chất lỏng, hạt, chữ bám vật, AR, theo nhạc, theo giọng.

## CHUYỂN CẢNH + CẮT GHÉP THEO NỘI DUNG (30/11/2026)
Người dùng: "chuyển cảnh, cắt ghép đa dạng hơn, hợp sản phẩm và video". Tự chạy trong `dung.py` khi có `noi-dung.json`:
- **Chuyển cảnh theo câu đang nói** (`CHUYEN_NOI_DUNG`): so sánh → then-and-now / split / wipe · giá, ưu đãi → white-flash /
  pull-in / flash · thương hiệu → light-beam / blurred-highlight · danh sách, hướng dẫn → page-turning / slide / wipe-up ·
  mở đầu, câu hỏi → inhale / woosh · vấn đề → horizontal-blur / shake · lợi ích → mix / twinkle-zoom · cận sản phẩm vẫn
  vệt sáng. Nhóm "sang" tự đổi kiểu chớp / rung sang kiểu êm (`CHUYEN_EM`).
- **Nhịp theo nhóm phong cách chữ** (`NHIP_NHOM`): bán hàng 4 chuyển cảnh / cách 5s · vui 4 / 5,5s · review 3 / 6s ·
  chuyên gia 3 / 6,5s · sang 2 / 8s (tối đa 1 + thời lượng/10s). Giữ số trong cau-hinh: `"chuyen_co_dinh": true`.
- **Chuyển cảnh ở vết cắt người nói khi ĐỔI PHẦN** (sang giá / ưu đãi / kêu gọi / so sánh / thương hiệu): chuyển cảnh
  thật trên track chính, 0,35s, chỗ không bị cảnh trám che, cách chuyển cảnh khác ≥ 4s (bán hàng / vui 3, review /
  chuyên gia 2, sang 1). Cắt trong 1 câu vẫn CẮT THẲNG. Tắt: `"chuyen_cat": false`.
- **Cắt ghép đổi khung theo câu**: đoạn người nói > 6s tách tại đầu câu (không bỏ khung nào); độ phóng theo nội dung —
  chi tiết / thông số / hướng dẫn = khung rộng 1.0 (thấy sản phẩm), mở đầu / hỏi / giá / ưu đãi / CTA = phóng 1.12
  (sang / chuyên gia 1.10), còn lại xen kẽ 1.0 / punch; 2 đoạn liền nhau không cùng khung. Tắt: `"cat_da_dang": false`.
- Bản MP4 xem thử có đổi khung; chuyển cảnh ở vết cắt người nói chỉ có trong CapCut.
Đã thử 30/11: Kb4 (sang) 14 đoạn đổi khung + light-beam ở chỗ sang ưu đãi, CapCut gắn đủ; T-5 (review) 13 đoạn, 3 chuyển
cảnh mix / dissolve-ii / light-sweep-ii; Kb5 không có cảnh trám nên chỉ đổi khung.

## NHẬN DIỆN NỘI DUNG TỪNG CÂU → CHỌN HIỆU ỨNG (20/11/2026)
Người dùng: "nhận diện nội dung video để chọn hiệu ứng cho phù hợp". `scripts/noi_dung.py` đọc lời nói (chỉ phần giữ lại,
tách câu theo dấu câu / khoảng lặng > 0,6s) và gắn LOẠI cho từng câu, khớp NGUYÊN TỪ ("đêm" không phải "êm", "như" không
phải "hư"), bỏ phủ định ("không sợ bị biến dạng" không phải vấn đề), nhận tên thương hiệu cả khi Whisper nghe thiếu chữ đầu.
`PY -I SK/scripts/noi_dung.py projects/<du-an>` → `noi-dung.md` (+ `.json`). `dung.py` tự chạy nó (qua `cong_thuc.ap`);
tắt bằng `"nhan_dien": false`.

| Loại câu | Chữ (vai → kiểu TT theo ngành) | Vị trí chữ | Cảnh trám nên dùng | Tiếng | Mike (nếu bật) |
|---|---|---|---|---|---|
| mở đầu / câu hỏi | hook | theo bố cục | giữ người nói (hook 3s) | hỏi | chữ to trên / sau đầu |
| vấn đề | hook | theo bố cục | người đang gặp vấn đề | chữ | — |
| so sánh / đổi sang | ý | theo bố cục | trước / sau | chuyển | cảnh cũ → mới (không khi đang cầm SP) |
| CHI TIẾT SẢN PHẨM | tên SP | **TRÊN ĐẦU** | **cận sản phẩm** | lấp lánh | KHÔNG phủ kín |
| thông số / hướng dẫn | từ khoá / danh sách | **TRÊN ĐẦU** | cận SP / thao tác tay | chữ | — |
| lợi ích | ý | theo bố cục | đang dùng SP | chữ | 1 từ khoá sau đầu |
| dịch vụ | ý | theo bố cục | nhân viên / cửa hàng | chữ | — |
| giá / ưu đãi | giá / ưu đãi | theo bố cục | quà / SP | tiền | — |
| thương hiệu / slogan | tên SP | theo bố cục | logo / cửa hàng | lấp lánh | biển LED sau đầu |
| kêu gọi | cta | theo bố cục | cửa hàng / giỏ hàng | cta | — |
| câu nối / cảm nhận | không đặt chữ | — | — | — | — |

Cách dùng khi dựng (AI làm, không hỏi người dùng):
1. Sau `cat_sach --chot`: chạy `noi_dung.py`, **ĐỌC `noi-dung.md`** trước khi viết `nhan`, `broll`, Mike.
2. `nhan`: chỉ đặt chữ cho câu có loại (không đặt cho câu nối / cảm nhận); `dung.py` tự gắn `loai` cho từng chữ, đổi vai chữ
   chung chung (ý / mô tả) theo loại câu, đặt `vi_tri: "tren"` cho câu chi tiết / thông số / hướng dẫn (không ghi đè `vi_tri`
   đã viết), tiếng nhấn theo loại. Xem dòng "câu …" trong `cong-thuc.md`.
3. `broll`: mỗi câu có cột "cảnh trám nên dùng" → chọn clip trám khớp (`tim_trong` khoanh đúng đoạn quay việc đó).
4. Mike điểm nhấn: cuối `noi-dung.md` có lệnh `--mike-edl "…"` (tối đa 3 câu: mở đầu > thương hiệu > lợi ích, KHÔNG chọn câu
   chi tiết sản phẩm) — dùng thẳng cho bước 1 của chế độ `diem_nhan`.
Đã thử 20/11: EYEMEDI Kb4 (22 câu), Kb5 (13), SANTAV T-5 (17) — đúng loại ở các câu chính (chi tiết gọng / tư vấn / ưu đãi /
slogan / kêu gọi); câu Whisper nghe sai nặng có thể ra "câu nối" → AI sửa tay trong `nhan` nếu cần.

## TÓM TẮT: KHI NÀO GỌI MIKE, KHI NÀO KHÔNG (20/11/2026)
- Video thường / hàng loạt: KHÔNG Mike — kho chữ TikTok + nhận diện nội dung + hiệu ứng CapCut là đủ, nhẹ máy, sửa được hết.
- Video chủ lực cần chữ sau đầu / đồ hoạ: `"mike": "diem_nhan"` với 2–3 câu từ `noi-dung.md`.
- Đã có dự án Mike cùng clip: `"mike_cat"` (mượn nhịp cắt, không nặng máy).
- Muốn đủ look Mike: `/edit-video-mike-2` trọn video rồi `mike_capcut.py`.
- Luôn: không khung vuông vào mặt, không phủ kín khi nói chi tiết sản phẩm, cảnh trám thắng Mike, giấy phép Mike = gọi, không chép.

## Quy trình
1. **Footage + kịch bản:** tìm thư mục footage (trống thì tìm .MOV mới ở Downloads/Desktop rồi chép — không di chuyển). Brief: `PY -I SK/scripts/chuan_bi.py brief "<mã>" --th <ma>`.
2. **Chuẩn bị:** `PY -I SK/scripts/chuan_bi.py footage "<thư mục>" <du-an> --th <ma> [--aroll IMG_x]` (chạy nền) → raw/ 1080×1920 30fps, transcript.json (in số đoạn), khoảng lặng, bảng ảnh `xem/`. XEM bảng ảnh từng clip; ghi chú giây nào đẹp/khớp lời.
3. **Cắt vấp — CẮT SẠCH (19/11/2026, thay bước cat_vap):**
   a. Ghi **lời thoại kịch bản** vào `projects/<du-an>/kich-ban.txt` (mỗi câu 1 dòng, lấy từ brief — cột lời thoại; hoặc
      `"kich_ban"` trong cau-hinh). Không có kịch bản vẫn chạy được, chỉ thiếu phần khớp kịch bản.
   b. `PY -I SK/scripts/cat_sach.py projects/<du-an> [--tu <giây>] [--hoi-thoai]` → (1) nghe lại riêng các câu có từ dài bất
      thường (Whisper nuốt chỗ vấp) và siết mốc từng từ theo tiếng thật; (2) mọi luật của `cat_vap.py`; (3) **khớp kịch bản**:
      mỗi câu kịch bản giữ LẦN NÓI ĐẦY ĐỦ CUỐI CÙNG, bỏ các lần khác (kể cả nói lại bằng câu chữ khác) + lời ngoài lề ngắn,
      kéo lại chữ đầu câu bị gán lệch; (3b) **NÓI LẠI kiểu biên tập viên** (`noi_lai.py`, 10/12/2026 — người dùng "còn
      vấp, nói lại"): ở mỗi chỗ bắt đầu cụm lời, tìm lùi 20s lần nói trước mở đầu gần như cùng câu (đúng thứ tự ≥ 75% từ,
      ≥ 3 từ, có từ nội dung; bỏ dấu + gộp lỗi nghe x/s, tr/ch, gi/d/r) → bỏ TRỌN lần hỏng, giữ lần sau; chạy cả khi không
      có kịch bản; luật cũ "câu trùng ý" bám vào lần nói đã bỏ thì được gỡ. Đo bằng `danh_gia_cat.py` trên 5 video đã duyệt tay (ĐỦ / SẠCH, trước → sau): Túi 84,9/89,1 → 100/96,3 · KB4 87,8/83,8 → 100/100 · KB5, T5 giữ 100/100 · O5 giữ 99,2/96,4; (4) **dò bằng tiếng thật**: vùng có tiếng mà không thành chữ, 1 từ bị lắp ("sả… sản"),
      từ kéo dài / ậm ừ ("em… ờờ") → cắt cứng (`cat_tieng`). Ra `cat/bang-cat.md` + `cat/de-xuat.json`.
   c. **AI ĐỌC `cat/bang-cat.md`** như người dựng: câu kịch bản THIẾU, câu bỏ dở, lời ngoài lề có đáng giữ (dòng ⚠xem),
      chỗ cắt làm mất nghĩa → sửa `don_vi[].giu` (`giu` / `bo` / `mot_phan`) trong `cat/de-xuat.json`.
   d. (tuỳ chọn, khi người dùng muốn tự nghe) `cat_sach.py projects/<du-an> --duyet` → `cat/duyet.html`: từng chỗ cắt có nút
      nghe TRƯỚC / SAU, bấm Cắt / Giữ lại, tải `duyet.json` vào thư mục `cat/` (hoặc dán kết quả cho AI).
   e. `cat_sach.py projects/<du-an> --chot` → ghi `keeps` + `cat_tieng` vào cau-hinh.json (sao lưu `cau-hinh.truoc-cat.json`).
   f. `cat_sach.py projects/<du-an> --kiem` → dựng tiếng bản đã cắt (đúng điểm cắt thật của dung.py), NGHE LẠI, tự bỏ chỗ
      còn lặp / tiếng đệm, báo khoảng lặng > 0,45s → `cat/kiem.md` (≈30s / video 1 phút).
   **f2. SOÁT CẮT — BẮT BUỘC, không bỏ qua (30/11/2026, người dùng: "diễn viên nói sai, nói lại rồi mà vẫn để"):**
      `PY -I -X utf8 SK/scripts/soat_cat.py projects/<du-an> --tu-sua` → nghe lại ĐÚNG bản đã cắt, tự cắt chỗ chắc chắn,
      nghe lại tối đa 3 vòng → `cat/soat.md`. Bộ dò: nói lại cả đoạn (cụm ≥ 4 từ lặp trong 25s — kể cả khi Whisper gộp
      câu), bắt đầu lại câu, nói lại câu (trùng ≥ 60%), nói sai rồi sửa ("à không", "nhầm", "lộn", "xin lỗi"), lặp
      từ / cụm ngay sát, tiếng đệm, có tiếng mà không thành chữ (vấp bị Whisper giấu), từ kéo dài, chỗ Whisper không chắc,
      câu ngoài kịch bản. Sau đó **AI ĐỌC TỪNG CÂU trong soat.md như người dựng** — câu nói sai, bỏ dở, lời thừa, chữ vô
      nghĩa, lặp ý mà máy chưa cắt → `soat_cat.py projects/<du-an> --bo "a-b,…"` (giây NGUỒN in trong [ ]) → soát lại tới
      khi đọc trơn tru như kịch bản. Chỉ dựng (`dung.py`) khi soát xong. Ghi số chỗ đã cắt vào `nhat-ky.md`.
      Đã thử 30/11 trên bản CHƯA cắt của Kb4: bắt được câu ưu đãi nói dở rồi nói lại (39,7–43,1s) và slogan + địa chỉ
      nói 2 lần (47,8–61,3s) — bộ cũ (--kiem) bỏ sót cả hai.
      **Tự đánh giá 30/11** (`SK/scripts/danh_gia_cat.py <gốc> <bản tay đã duyệt> <tên>`: chạy TRỌN bộ cắt từ bản gốc, so
      TỪNG TỪ với bản cắt tay): T-5 ĐỦ 100% · SẠCH 99,6%; O-5 ĐỦ 99,2% · SẠCH 97,9% → sửa thêm luật "bắt đầu lại câu 2
      từ" ("Chất gel của em này nhá… Chất gel thì…"). Giới hạn còn lại (AI phải tự đọc soat.md để bù): nói sai chữ mà
      không có từ sửa / không nói lại; video không có kịch bản; hội thoại 2 người; ngập ngừng đúng chữ (Whisper không thấy).
      Có bản cắt tay mới được duyệt → chạy lại danh_gia_cat.py để đo.
   g. `noi_dung.py projects/<du-an>` rồi (máy có Mike, mặc định) `mike_tu_dong.py chuan_bi projects/<du-an>` — chạy nền,
      làm tiếp các bước dưới trong lúc chờ; xem mục CHẾ ĐỘ MIKE.
   Đo 19/11 so với bản cắt tay đã duyệt: O-5 đúng 86% → **100%** (đủ 99%), T-5 98% → **99%** (đủ 100%), C-6 hội thoại giữ 100%.
   `dung.py`: khoảng chừa ở vết cắt tự theo nhịp người nói (0,14–0,24s), cắt cứng `cat_tieng`, mỗi đoạn thoại trên track
   chính CapCut được làm mờ tiếng vào 15 ms / ra 20 ms (không nghe "tách").
   Cách cũ (chỉ dò theo chữ): `PY -I SK/scripts/cat_vap.py projects/<du-an> [--tu <giây bắt đầu nói>]` → liệt kê nói lại / bắt đầu lại câu / nói lại cả đoạn (giữ lần cuối) / tiếng đệm / câu lẻ ngoài kịch bản / lời chen giữa các lần nói lại / Whisper bịa ("subscribe…") / từ kéo dài, và ĐỀ XUẤT `keeps`. Đối chiếu kịch bản, đọc lại từng chỗ rồi chốt `keeps` (chạy được trên mọi máy, không cần bo-skill-video). Có bo-skill-video thì thêm `plan_cuts.py` + `do_am.py` để soát.
   - **Video HỘI THOẠI (2 người nói qua lại):** `cat_vap.py ... --hoi-thoai` (hoặc `"hoi_thoai": true` trong cấu hình) — tắt dò bắt đầu lại câu / tiếng đệm (người kia đáp "ừ", "dạ" là lời thật), chỉ bỏ câu lặp gần y hệt.
   - Phiên âm tự chạy nhiều lượt (giữ nguyên tiếng vấp → thêm lọc lặng → thường) và chọn lượt phủ đủ cả clip; vẫn thấy hở thì `chuan_bi.py nghe-lai <du-an>`.
4. **Viết `cau-hinh.json`** (mẫu: `SK/vi-du/cau-hinh-mau.json`): `thuong_hieu`, `draft`, `aroll`, `out_mp4`, `out_thumb`, `keeps`, `skip_segments`, `fix` (sửa chữ Whisper nghe sai), `thumb`, `broll` (auto + tim_trong/tranh/san_pham), `nhan` (`{"khi": "<cụm lời như transcript thô>", "sau": <giây>, "kieu": "chinh|nen", "chu": [...], "den": ..., "vi_tri": ...}` — rút ý, ≤ 18 ký tự/dòng, 1 chữ / ~3–4s), `hieu_ung_capcut`, `cta_src`.
5. **Dựng — MẶC ĐỊNH CHỈ LÀM PROJECT CAPCUT** (nhân sự tự xuất trong CapCut, góp ý 16/11): (CapCut đóng hẳn) `PY -I SK/scripts/dung.py projects/<du-an>` (= `--pngs --capcut`; lần đầu thêm `--moi`) → lint phải "no issues", có ảnh thumbnail `out_thumb`. XEM `bang-tram.jpg` (từng dòng: đẹp + khớp lời), `bang-bo-cuc.jpg`, ảnh thumbnail. Bố cục dò mặt của MỌI người trong khung (cảnh 2 người); giữa khung bị đè thì chữ tự lệch trái/phải vào chỗ trống. Chữ nhấn rơi vào cảnh cận sản phẩm bị bỏ → lùi đầu cảnh trám (`broll.src`) ra sau câu đó và đặt `den` cho chữ, để chữ hiện lúc người đang nói (≥ 1,8s). Sửa cấu hình → chạy lại (cập nhật tại chỗ). ĐỌC các dòng log của bảng "TOÀN BỘ NÂNG CẤP" (phong cách chữ, chuyển động chữ, màu chữ, cắt ghép, chuyển cảnh, tài nguyên CapCut) và báo người dùng 1–2 dòng skill đã chọn gì cho video này.
6. **MP4 xem thử + kiểm bản ra (chỉ khi được yêu cầu, hoặc `"xuat_mp4": true`):** `... dung.py projects/<du-an> --pngs --mp4 --qa` (chạy nền) → trích khung ở từng chữ + thumbnail + CTA; đọc `kiem-tra.md`.
7. **Báo kết quả:** tên project, ảnh thumbnail (+ MP4 nếu có), chỗ đoán (nghe không rõ), việc người dùng tự làm (chọn nhạc thương mại trong CapCut, xuất bản cuối từ CapCut).

## Phụ thuộc
Bắt buộc: Python + `requirements.txt`, ffmpeg, Node.js + `capcut-cli` (npm), Chrome/Edge, CapCut desktop.
Tuỳ chọn (tự bỏ qua nếu thiếu): mô hình `u2net_human_seg.onnx` (né người), bộ dùng chung bo-skill-video (`plan_cuts`, `do_am`, `kiem_ban_ra`, `an_toan`, `nganh`). Không dùng Remotion (cần giấy phép công ty cho video khách) và không chép mã skill khác.
