---
name: video-text-design-2026
description: Thiết kế chữ cho video ngắn dọc 9:16 (TikTok, Reels, Shorts, UGC, quảng cáo) theo phong cách 2026 của TechPro Studio. Chọn kiểu chữ, font, màu, cỡ, vị trí, hiệu ứng vào/ra cho từng loại chữ (hook, phụ đề, từ khoá, tên sản phẩm, lợi ích, thông số, giá, ưu đãi, CTA), dùng font đã kiểm đủ dấu tiếng Việt và kiểu chữ dựng được thật trong CapCut, rồi chấm điểm trước khi giao. Dùng khi nói "thiết kế chữ cho video", "chọn font", "kiểu chữ nào hợp", "làm hook / phụ đề đẹp", "chấm điểm chữ trong video", hoặc /video-text-design-2026. Khi dựng bằng /edit-capcut-ai, skill đó đọc file này trước khi viết chữ nhấn.
---

# THIẾT KẾ CHỮ VIDEO 2026 (TechPro Studio)

Tổng hợp từ bản quy chuẩn "Video Text Design & Typography 2026" của TechPro, đã đối chiếu với những gì
`edit-capcut-ai` dựng được thật (25 kiểu TT, 15 file font kèm skill, chữ CapCut thật sửa được). Chỗ nào bản gốc
đòi mà máy chưa làm được thì ghi rõ "chưa dựng được", không giả vờ.

`SK` = thư mục skill edit-capcut-ai (`~/.claude/skills/edit-capcut-ai`). Kiểu chữ: `SK/kho/kieu-tiktok.json`.
Font: `SK/fonts/`. Kho 1.035 mẫu chữ TikTok: `SK/kho/mau-chu-tiktok.json`.

## 1. Vai trò

Chữ là công cụ, không phải đồ trang trí. Mỗi dòng chữ trên màn phải làm ít nhất một việc: giữ người xem (hook),
truyền thông tin, nhấn lợi ích sản phẩm, dẫn ánh mắt, tạo cảm xúc, hoặc kéo chuyển đổi (CTA). Chữ không làm việc
nào trong số đó thì bỏ.

## 2. Luật bắt buộc

1. **Font phải có thật và đủ dấu tiếng Việt.** Chỉ dùng font trong bảng mục 4 (đã kiểm từng file đủ 134 ký tự có
   dấu, kể cả ơ / ư / đ và dấu chồng như ặ ệ ộ ự). Font CapCut thiếu trên máy thì skill gắn file font kèm theo vào
   project, nhân sự không phải tải gì.
2. **Tối đa 2 font chính / video, tối đa 3 màu chữ chính** (trừ khi bộ nhận diện thương hiệu quy định khác).
3. **Không che** mặt, người, sản phẩm, logo, chi tiết đang được nói tới. Bố cục tự dò mặt / người / sản phẩm; chữ
   nào không còn chỗ trống thì bỏ, không ép.
4. **Vùng an toàn** (khung 1080×1920): chữ trong y 220–1520, cách trái ≥ 70 px, chừa phải ≥ 180 px (cột nút TikTok),
   không đặt sát đáy (thanh mô tả). Kiểm lại trên giao diện thật trước khi đăng.
5. **Không đổi nội dung**: giá, thông số, công dụng, ưu đãi chỉ lấy từ brief / lời nói đã xác nhận. Không tự thêm
   giá gạch, không tự bịa mức giảm.
6. **Không dùng một kiểu cho mọi video**: skill tự xoay kiểu theo vai, 2 chữ liền nhau không cùng 1 kiểu.
7. **Không lạm dụng chuyển động**: không nhấp nháy mạnh / liên tục, hiệu ứng phải theo nhịp lời.
8. **Đọc được trên điện thoại** quan trọng hơn hiệu ứng.
9. **Bản quyền**: font kèm skill đều là OFL (dùng thương mại được); không dùng tài nguyên Pro của CapCut khi dự án
   yêu cầu miễn phí; nhạc tự chọn trong thư viện thương mại của CapCut.

## 3. Phân tích video trước khi đặt chữ

Xác định: ngành hàng · khách hàng · mục tiêu video · phong cách thương hiệu · lời thoại · màu footage · vị trí người
và sản phẩm · nhịp dựng · yêu cầu riêng của khách.

Trong `edit-capcut-ai` phần lớn đã tự động:
- Ngành, loại video: `cong_thuc.py` → `cong-thuc.md`.
- Loại từng câu nói: `noi_dung.py` → `noi-dung.md` (mở đầu, câu hỏi, vấn đề, so sánh, chi tiết SP, thông số,
  hướng dẫn, lợi ích, dịch vụ, giá, ưu đãi, thương hiệu, kêu gọi, câu nối).
- Màu: hồ sơ thương hiệu, thiếu thì `mau_tu_dong.py` lấy từ sản phẩm / video.
- Vị trí người / sản phẩm: bố cục tự dò.

**Phân loại chữ và cấp bậc:**

| Cấp | Loại chữ | Vai trong skill |
|---|---|---|
| Chính | Hook mở đầu | `hook` |
| Chính | USP / lợi ích chính | `y` |
| Chính | Giá | `gia` |
| Chính | Ưu đãi | `uu_dai` |
| Chính | CTA | `cta` |
| Phụ | Tên sản phẩm / thương hiệu | `ten_sp` |
| Phụ | Từ khoá nhấn | `tu_khoa` |
| Phụ | Lợi ích phụ, danh sách | `danh_sach` |
| Hỗ trợ | Thông số, chú thích, câu kể | `mo_ta` |

Không dùng cùng cỡ / font / hiệu ứng cho mọi loại. Cấp chính to và đậm nhất, cấp hỗ trợ nhỏ và tĩnh.

## 4. Font dùng được (đã kiểm đủ dấu tiếng Việt)

| File trong `SK/fonts/` | Phong cách | Dùng cho | Thay cho font trong bản gốc |
|---|---|---|---|
| `be-vietnam-pro-600/700/800/900` | Hiện đại, rõ, tiếng Việt chuẩn | Phụ đề, nhãn, câu hỏi, giáo dục, review | Roboto, Inter, Lato, Poppins, Arial |
| `montserrat-bold` | Hiện đại, mạnh | Danh sách, tối giản giãn chữ, tiêu đề nhiều tầng | Montserrat |
| `anton` | Đậm, cao, hẹp | Hook, giá, chữ to, ảnh bìa | Anton, Bebas Neue, Oswald |
| `playfair-display` | Có chân, sang | Mỹ phẩm cao cấp, branding, editorial | Playfair Display, Georgia |
| `lobster` | Viết tay đậm | Chữ cảm xúc, dòng nhấn mềm | Dancing Script (bản to), Caveat |
| `dancing-script` | Viết tay mảnh | Dòng phụ thanh lịch (chỉ cỡ lớn, có viền) | Dancing Script |
| `amatic-sc-bold` | Thủ công, vintage | Đồ handmade, quán, du lịch | Patrick Hand, Permanent Marker |
| `coiny` | Phồng, dễ thương | Mẹ và bé, Gen Z, đồ ăn vặt | Bangers |
| `sigmar-one` | Hoạt hình | Đồ chơi, trẻ em | Bangers |
| `baloo2-extrabold` | Tròn, lấp lánh | Chữ trang trí | — |
| `paytone-one` | Đậm tròn, hợp neon | Neon / Y2K | Poppins Black |
| `chakra-petch` | Chữ vuông kỹ thuật | Công nghệ, xe, AI | Roboto Mono, Orbitron |

**16 font thêm 30/11/2026** (Google Fonts, OFL, đã kiểm đủ dấu) và 20 kiểu mới dùng chúng:

| Kiểu | Font | Dùng cho |
|---|---|---|
| TT28 Tiêu đề cao hẹp · TT44 Giá cao hẹp | `oswald-bold` | thể thao, street, xe, giá |
| TT29 Băng rôn hẹp (chữ vàng nền đen) | `barlow-condensed-extrabold` | tin nhanh, bán hàng |
| TT30 Hiện đại tròn đậm · TT46 Thẻ hiện đại | `lexend-extrabold` | công nghệ, giáo dục, tài chính |
| TT31 Viên thuốc mềm · TT45 Tem giá tròn | `nunito-black` | mẹ và bé, TPCN, giá / combo |
| TT32 Mềm nhẹ chữ thường | `quicksand-bold` | spa, lifestyle, vlog |
| TT33 Tròn dễ thương | `comfortaa-bold` | đồ uống, mẹ và bé, Gen Z |
| TT34 Chữ ký Pacifico | `pacifico` + Nunito | quán, đồ ngọt, tên món |
| TT35 Ghi chú viết tay | `patrick-hand` | review, mẹo |
| TT36 Serif đọc truyện | `lora-bold` | kể chuyện, trải nghiệm |
| TT37 Luxury giãn chữ · TT47 Serif + sans | `cormorant-garamond-bold` (+ Josefin) | trang sức, BĐS, mỹ phẩm sang |
| TT38 Tạp chí Prata | `prata` (+ Josefin) | thời trang, nội thất |
| TT39 Biển hiệu Bungee | `bungee` | ẩm thực, xe, đồ chơi |
| TT40 Tốc độ Exo | `exo2-extrabold` | xe, công nghệ, thể thao |
| TT41 Hình học tối giản | `josefin-sans-bold` | thời trang, kính mắt, nội thất |
| TT42 Serif béo vui | `fraunces-extrabold` | ẩm thực, Gen Z |
| TT43 Viết tay tròn | `pangolin` | mẹ và bé, đồ chơi, vlog |

48 phong cách ngành (mục 6b) đã xếp lại để 3 phong cách của cùng 1 ngành dùng font chính KHÁC NHAU (không chỉ khác màu).

Không dùng: Bebas Neue, Permanent Marker, Orbitron, Poppins, Lato (bản Google Fonts) vì thiếu hoặc không chắc đủ
dấu tiếng Việt. Muốn thêm font mới: chỉ font OFL, chép vào `SK/fonts/`, chạy lệnh kiểm ở mục 12 trước khi dùng.

## 5. 30 kiểu chữ của bản quy chuẩn → kiểu dựng được trong CapCut

| ID | Kiểu | Dựng bằng | Ghi chú |
|---|---|---|---|
| TS01 | Kinetic typography | TT01 + hiệu ứng bật theo cụm | Một phần: bật theo cụm lời, không theo từng từ |
| TS02 | Hiện từng từ | — | Chưa dựng được tự động (mỗi từ 1 lớp chữ quá dày); dùng Mike `words` nếu máy có Mike |
| TS03 | Tô màu từ khoá | **TT25** | Đủ |
| TS04 | Luxury editorial | **TT04** | Đủ |
| TS05 | Korean daily vlog | TT12, TT04 | Đủ (hiện dần nhẹ) |
| TS06 | Chữ cực to | **TT07**, TT16 | Đủ |
| TS07 | Apple tối giản | **TT12** | Đủ |
| TS08 | Y2K phát sáng | **TT24** | Đủ |
| TS09 | Vàng bơ điện ảnh | TT04 + màu #F3D98B | Đổi màu bằng `"mau"` của chữ |
| TS10 | Viết tay doodle | **TT05** | Không có mũi tên vẽ tay |
| TS11 | Pill caption | **TT02**, TT10 | Đủ |
| TS12 | Tạp chí | TT21, TT04 | Đủ |
| TS13 | HUD công nghệ | **TT26** | Đủ |
| TS14 | Flash sale | **TT09**, TT17 | Đủ |
| TS15 | Xếp tầng | **TT21** | Đủ |
| TS16 | Chữ rỗng viền | — | Chưa có kiểu (CapCut làm tay được: tô chữ trong suốt + viền) |
| TS17 | Cắt dán scrapbook | TT27, TT08 | Một phần |
| TS18 | Bút dạ nền | TT10, TT25 | Đủ |
| TS19 | Fisheye | — | Không dựng được bằng chữ CapCut |
| TS20 | Kính mờ | — | Chưa dựng được |
| TS21 | Máy đánh chữ | TT01 + hiệu ứng chữ CapCut gõ chữ | Cần thử trên máy (tên hiệu ứng theo `capcut enums`) |
| TS22 | Chữ thường cảm xúc | TT01 (giữ chữ thường) | Một phần: TT12 / TT04 tự IN HOA nên không dùng cho kiểu này |
| TS23 | Chữ sau người | — | Chỉ qua Mike (chế độ điểm nhấn, chữ "back") |
| TS24 | Chữ bám sản phẩm | — | Chưa dựng được |
| TS25 | Tách cụm | **TT06** | Đủ |
| TS26 | Chữ dọc | — | Chưa dựng được |
| TS27 | Số động | TT09 | Số to, không chạy đếm |
| TS28 | Chữ trôi nhẹ | — | Chưa dựng được |
| TS29 | Brutalist | TT07, TT16 | Đủ |
| TS30 | Trộn font | **TT06**, TT05 | Đủ |

## 6. Chọn kiểu theo loại video

| Loại video | Kiểu ưu tiên (TT) |
|---|---|
| UGC review | TT01, TT25, TT02, TT14 |
| TikTok Shop / bán hàng | TT25, TT09, TT17, TT10 |
| Vlog đời thường | TT12, TT04, TT05 |
| Mỹ phẩm cao cấp | TT04, TT21, TT06 |
| Công nghệ | TT12, TT26 |
| Thời trang | TT07, TT16, TT06 |
| Giáo dục | TT18, TT25, TT11, TT10 |
| Nội thất | TT04, TT12, TT21 |
| Du lịch | TT12, TT05, TT27 |
| Kể chuyện | TT04, TT12, TT01 |
| Gen Z | TT24, TT08, TT22 |
| Thương hiệu | TT04, TT21, TT06 |

Không chọn chỉ theo ngành: kết hợp mục tiêu video, người xem, yêu cầu thương hiệu. Trong `edit-capcut-ai`, ngành chọn
bộ kiểu (`cong_thuc.bo_tiktok`), loại câu nói chọn vai, vai chọn kiểu.

### 6b. Phong cách chữ theo ngành — 16 ngành × 3 phong cách (30/11/2026)
`SK/kho/bo-chu-nganh.json`: mỗi ngành (mỹ phẩm, spa, trang sức, thời trang, ẩm thực, đồ uống, gia dụng, công nghệ,
mẹ và bé, TP chức năng, du lịch, bất động sản, xe, giáo dục, tài chính, dịch vụ) có 3 phong cách, mỗi phong cách định
kiểu TT cho từng vai (hook, ý, từ khoá, giá, ưu đãi, tên SP, CTA, danh sách, mô tả) + bảng màu gợi ý. Ví dụ mỹ phẩm:
"Sang tinh tế" (TT04 / TT12) · "Gen Z ngọt ngào" (TT05 / TT08 / TT22) · "Review thật" (TT14 / TT03 / TT25).
Cách chọn cho mỗi video (tự động trong `cong_thuc.ap`):
1. `cau-hinh` `"phong_cach_chu": "<khoá>"` (ép), hoặc `false` để tắt.
2. Hồ sơ thương hiệu `"phong_cach_chu"` — giữ 1 giọng chữ cho 1 khách.
3. Chấm theo NỘI DUNG video (`noi-dung.md`): nhiều giá / ưu đãi → phong cách bán hàng; nhiều câu hỏi / vấn đề / hướng dẫn
   → review / hỏi đáp; nhiều chi tiết / thông số / dịch vụ → chuyên gia; slogan / lợi ích → sang; rồi đổi giữa các phong
   cách hợp gần bằng nhau theo tên dự án (video sau khác video trước).
Phong cách đã chọn ghi trong `cong-thuc.md`. Demo: `demo-chu-2026/DEMO-CHU-NGANH-1/2.jpg` (máy dựng).

## 7. Hiệu ứng vào / ra

| Loại chữ | Hiệu ứng | Thời gian vào |
|---|---|---|
| Hook | Bật lên (cỡ 70% → 110% → 100%) | 0,15–0,4s |
| Phụ đề | Hiện dần / trượt lên ngắn | 0,1–0,25s |
| Từ khoá | Bật lên, nảy | 0,15–0,35s |
| Chữ sang (luxury) | Hiện dần + mờ → rõ | 0,4–0,8s |
| Chữ điện ảnh | Hiện dần chậm | 0,5–1s |
| CTA | Trượt lên + bật | 0,2–0,5s |

**Gói TechPro Text & Motion 2026 (30/11/2026)** đã gộp vào: dữ liệu gốc ở `tham-khao/` (100 biến thể kiểu, 50
chuyển động = 10 họ × 5 thời lượng, 50 bảng màu, 30 bố cục, 20 ngành, 30 font ứng viên). Bảng dùng thật:
`SK/kho/chuyen-dong-chu.json` — 10 họ chuyển động (bật lên, nảy, hiện dần, trượt lên, giãn ngang, phóng nhẹ, xoay nhẹ,
mờ → rõ, trôi nhẹ, tắt dần) kèm keyframe, hiệu ứng CapCut gần nhất và tiếng đi kèm; và chuyển động theo VAI cho từng
nhóm phong cách (bán hàng: bật / nảy nhanh 0,25s · review: bật + trượt · chuyên gia: trượt / giãn 0,4s · sang: mờ → rõ,
hiện dần 0,6–0,8s · vui: nảy, xoay nhẹ). Demo chữ động: `PY -X utf8 SK/skill-chu-2026/demo_motion.py <ra.html> <ảnh nền>`
→ trang HTML 57 khung (10 chuyển động + 16 ngành × 3 phong cách), lọc theo ngành, chữ lặp mỗi 5s.
Giới hạn: CHƯA nối chuyển động này vào project CapCut (CapCut vẫn dùng hiệu ứng chữ có sẵn theo kiểu); hiện từng từ,
quét, gõ chữ, bám vật, chữ sau người của gói cần bộ dựng riêng — chưa có.

Vào: chậm dần (ease out). Ra: nhanh dần (ease in). Nhiều dòng một nhóm: lệch nhau 0,1–0,2s. Trong skill, hiệu ứng là
hiệu ứng chữ có sẵn của CapCut (`chu.py` / `ANIM_CAPCUT`), tiếng nhấn đặt đúng lúc chữ bật.

## 8. Màu

Thứ tự ưu tiên: **bộ nhận diện thương hiệu** → màu tự chọn từ sản phẩm / video (`mau_tu_dong.py`) → bảng mặc định:

| Ngành | Bảng màu |
|---|---|
| Mỹ phẩm cao cấp | #F6F0E6 · #C9AE83 · #6E4C3B |
| Mỹ phẩm Gen Z | #FF66B3 · #B29BFF · #FFFFFF |
| TikTok Shop | #FFFFFF · #FFD600 · #FF3030 |
| Lifestyle | #FFF8E7 · #F4DDE0 · #D8CEB9 |
| Công nghệ | #FFFFFF · #00D9FF · #111827 |
| Thực phẩm | #FFF3CF · #F2A541 · #47714A |
| Nội thất | #FFFFFF · #C4B6A5 · #333333 |
| Du lịch | #F5E6A8 · #FFFAF0 · #777B5C |
| Giáo dục | #FFFFFF · #FFD84D · #171717 |
| Mẹ và bé | #FFF4E8 · #F4B8C5 · #A8D8C8 |
| Thời trang | #FFFFFF · #171717 · #862C39 |
| Thể thao | #FFFFFF · #C6FF41 · #171717 |

Chữ khó đọc trên nền: thêm bóng nhẹ, viền, hoặc nền chữ. Không dùng 2 màu nhấn cạnh tranh trong một dòng.

## 9. Cỡ chữ và bố cục (khung 1080×1920)

| Loại | Cỡ tham khảo | Luật |
|---|---|---|
| Hook | rộng 55–85% khung | 3–8 từ, tối đa 1–2 từ nhấn, xuất hiện trong 3s đầu |
| Phụ đề | 42–65 px | Tối đa 2 dòng, chia theo cụm nghĩa, khớp lời |
| Tiêu đề | 65–120 px | Có chính / phụ, có thể trộn chữ có chân + không chân |
| Giá | 90–160 px | Giá hiện tại nổi hơn giá cũ; chỉ gạch giá cũ khi đã xác nhận |
| Chữ nhấn | ≤ ~18 ký tự / dòng | 1–2 dòng, ≥ 1,2s trên màn, ~1 chữ / 3–4s |

Câu nói về chi tiết sản phẩm / thông số / hướng dẫn: chữ đặt **trên đầu**, không che sản phẩm trên tay
(`noi_dung.py` tự gắn `vi_tri: "tren"`).

## 10. Quy trình

1. **Phân tích**: lời thoại, từ khoá, USP, cảm xúc, chủ thể, màu nền, chuyển động, nhịp âm thanh (mục 3).
2. **Phân cấp**: chính / phụ / hỗ trợ.
3. **Thiết kế**: kiểu (mục 5–6) → font có thật (mục 4) → độ đậm → màu (mục 8) → cỡ, vị trí (mục 9) → hiệu ứng
   (mục 7) → thời điểm hiện / tắt.
4. **Kiểm**: chính tả, dấu tiếng Việt, tương phản, chữ đè chữ, che chủ thể, khớp lời, đúng thương hiệu, vùng an toàn.
   Trong `edit-capcut-ai`: xem `bang-bo-cuc.jpg`, `cong-thuc.md`, `kiem-tra.md`.
5. **Xuất**: cấu hình chữ từng đoạn (mục 11).

## 11. Dữ liệu chữ

Trong `edit-capcut-ai`, mỗi chữ là một mục `nhan` trong `cau-hinh.json`; các trường của bản quy chuẩn ánh xạ như sau:

| Trường bản quy chuẩn | Trong `nhan` |
|---|---|
| text_content | `chu` (mỗi dòng 1 phần tử) |
| text_type | vai (tự gắn) + `loai` (loại câu, tự gắn) |
| style_id | `kho` (TT01…TT27) |
| start_time / end_time | `khi` / `sau` (giây nguồn), `den` |
| font_family, weight, size, color, stroke, shadow, background | theo kiểu `kho`, màu đổi theo thương hiệu |
| highlight_words | dòng thứ hai / kiểu TT25 |
| position_y | `vi_tri` (`tren` / `duoi`), còn lại bố cục tự đặt |
| animation_in / out | hiệu ứng chữ CapCut theo kiểu |
| sfx | `sfx` (tuỳ chọn) |

Làm thiết kế chữ cho video không dựng bằng skill (giao cho người dựng tay): xuất bảng có đủ các trường text_id,
text_content, text_type, style_id, start_time, end_time, font_family, fallback_font, font_weight, font_size,
text_color, highlight_words, highlight_color, stroke, shadow, background, position_x / position_y (0–1),
alignment, animation_in, animation_out, animation_duration, easing.

## 12. Kiểm font đủ dấu tiếng Việt

```
PY -I -X utf8 -c "from PIL import ImageFont;import sys;VI='ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵĂÂĐÊÔƠƯẶỆỘỰ';F=ImageFont.truetype(sys.argv[1],40);t=bytes(F.getmask(chr(0x10FFFD)));m=[c for c in VI if bytes(F.getmask(c))==t];print('ĐỦ' if not m else 'THIẾU '+''.join(m))" <file font>
```
(`PY` = `SK/.venv/Scripts/python.exe`.) Kết quả 30/11/2026: cả 15 file trong `SK/fonts/` đều ĐỦ.

## 13. Chấm điểm trước khi giao

| Tiêu chí | Điểm |
|---|---:|
| Thẩm mỹ | 20 |
| Dễ đọc | 20 |
| Đúng thương hiệu | 15 |
| Bố cục | 15 |
| Chuyển động | 10 |
| Khớp lời | 10 |
| Truyền đạt thông tin | 10 |
| **Tổng** | **100** |

90–100 xuất sắc · 80–89 giao được · 70–79 cần sửa · dưới 70 làm lại.
**Điểm cao vẫn KHÔNG giao** nếu còn: sai chính tả, sai thông tin sản phẩm, lỗi font / mất dấu, chữ che nội dung
quan trọng.

## 14. Sáng tạo nâng cao

- Phối chữ to + chữ nhỏ để có thứ bậc; để khoảng trống có chủ đích.
- Chỉ nhấn từ thật sự quan trọng; số liệu thì dùng số to.
- Trộn chữ tĩnh và chữ động; hiệu ứng theo hành động người nói / hướng máy quay.
- Mượt hơn phức tạp; nhất quán trong 1 video, khác nhau giữa các video mà vẫn giữ nhận diện thương hiệu.
- Chữ không tranh chú ý với sản phẩm.

**Đúng nội dung – Đẹp – Dễ đọc – Đúng thương hiệu – Ra đơn.**
