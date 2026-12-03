#!/bin/bash
# Bộ cài / CẬP NHẬT skill edit-capcut-AI cho máy Mac (macOS 12+, Intel hoặc Apple Silicon). 03/12/2026.
# Chạy lại bất cứ lúc nào để cập nhật (git pull) — không mất cấu hình máy (may.json).
# Cần Homebrew (https://brew.sh). Thiếu Git / Python / Node.js / ffmpeg thì tự cài qua brew.
# Dùng:  bash cai-dat-mac.sh            (cài hoặc cập nhật)
#        bash cai-dat-mac.sh --kiem-tra (chỉ kiểm, không cài)
set -u
KIEM=0; [ "${1:-}" = "--kiem-tra" ] && KIEM=1
REPO="https://github.com/phamthilyntnd-sketch/edit-capcut-AI.git"
U2NET_URL="https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx"
SK="${THU_MUC:-$HOME/.claude/skills/edit-capcut-ai}"
buoc() { printf "\n\033[36m== %s\033[0m\n" "$1"; }
ok()   { printf "   \033[32m[OK]\033[0m %s\n" "$1"; }
canh() { printf "   \033[33m[!]\033[0m %s\n" "$1"; }
co()   { command -v "$1" >/dev/null 2>&1; }

buoc "1. Phần mềm nền"
if ! co brew; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [ -x "$b" ] && eval "$("$b" shellenv)"; done
fi
cai() {  # cai <lệnh> <gói brew>
  if co "$1"; then ok "$1"; elif [ $KIEM = 1 ]; then canh "Thiếu $1"; elif co brew; then
    echo "   Đang cài $2..."; brew install "$2" >/dev/null && ok "Đã cài $2" || canh "Không cài được $2"
  else canh "Thiếu $1 và chưa có Homebrew: cài Homebrew ở https://brew.sh rồi chạy lại"; fi
}
cai git git; cai python3 python; cai node node; cai ffmpeg ffmpeg
if [ -d "/Applications/Google Chrome.app" ] || [ -d "/Applications/Microsoft Edge.app" ] || [ -d "$HOME/Applications/Google Chrome.app" ]; then
  ok "Chrome/Edge"
else canh "Chưa có Google Chrome (cần để vẽ chữ PNG xem thử): tải ở https://www.google.com/chrome"; fi
CC1="$HOME/Movies/CapCut/User Data/Projects/com.lveditor.draft"
CC2="$HOME/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Projects/com.lveditor.draft"
if [ -d "$CC1" ] || [ -d "$CC2" ]; then ok "CapCut desktop"
else canh "Chưa thấy thư mục project CapCut: cài CapCut (capcut.com/download), mở 1 lần, tạo 1 project trống, đóng, rồi chạy lại"; fi

buoc "2. Skill từ GitHub -> $SK"
if [ $KIEM = 1 ]; then [ -f "$SK/SKILL.md" ] && ok "Đã có skill" || canh "Chưa có skill"
elif [ -d "$SK/.git" ]; then git -C "$SK" pull --ff-only && ok "Đã cập nhật bản mới nhất"
else
  mkdir -p "$(dirname "$SK")"
  echo "   (repo riêng tư: nếu máy hỏi đăng nhập GitHub, đăng nhập bằng tài khoản đã được mời vào repo)"
  git clone "$REPO" "$SK" && ok "Đã tải skill"
fi
[ -f "$SK/SKILL.md" ] || { echo "Không tải được skill"; exit 1; }

buoc "3. Thư viện Python (.venv)"
PY="$SK/.venv/bin/python"
if [ $KIEM = 0 ]; then
  [ -x "$PY" ] || python3 -m venv "$SK/.venv"
  "$PY" -m pip install --upgrade pip -q
  "$PY" -m pip install -r "$SK/requirements.txt" -q
fi
[ -x "$PY" ] && ok "Python của skill: $PY" || canh "Chưa có .venv"

buoc "4. capcut-cli"
if co capcut; then ok "capcut-cli"; elif [ $KIEM = 0 ]; then npm i -g capcut-cli >/dev/null && ok "Đã cài capcut-cli" || canh "npm i -g capcut-cli lỗi (thử: sudo npm i -g capcut-cli)"; else canh "Thiếu capcut-cli"; fi

buoc "5. Mô hình (tải sẵn)"
U2="$SK/models/u2net_human_seg.onnx"
if [ -f "$U2" ]; then ok "u2net_human_seg.onnx"; elif [ $KIEM = 0 ]; then
  mkdir -p "$SK/models"; echo "   Đang tải mô hình tách người (~170 MB)..."
  curl -fL -o "$U2" "$U2NET_URL" && ok "Đã tải u2net_human_seg.onnx"
fi
if [ $KIEM = 0 ] && [ -x "$PY" ]; then
  "$PY" -I - "$SK/may.json" "$U2" <<'EOF'
import json, sys, os
f, u2 = sys.argv[1], sys.argv[2]
m = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
if os.path.exists(u2) and not m.get("u2net"):
    m["u2net"] = u2
json.dump(m, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
EOF
  echo "   Đang tải mô hình nghe tiếng Việt Whisper large-v3-turbo (~1,6 GB, chỉ lần đầu)..."
  "$PY" -c "from faster_whisper import WhisperModel; WhisperModel('large-v3-turbo', device='cpu', compute_type='int8'); print('   [OK] Whisper large-v3-turbo')"
fi

buoc "6. Bộ tiếng nhấn + kiểm máy"
KQ=1
if [ -x "$PY" ]; then
  [ $KIEM = 0 ] && "$PY" -I "$SK/scripts/tao_sfx.py"
  "$PY" -I "$SK/scripts/kiem_may.py"; KQ=$?
fi
MIKE="$HOME/.claude/skills/edit-video-mike-2"
if [ -f "$MIKE/SKILL.md" ]; then ok "Có Mike (tuỳ chọn)"; [ $KIEM = 0 ] && python3 "$MIKE/scripts/setup.py"
else canh "Chưa có Mike (tuỳ chọn: skill vẫn chạy, chỉ không có chế độ Mike; Mike cài từ file ZIP bản quyền của bạn)"; fi

buoc "7. Thư mục làm việc + skill phụ"
LAM="$HOME/Documents/Edit-CapCut-AI"; THU="$LAM/footage/video-thu"
if [ $KIEM = 0 ]; then
  mkdir -p "$THU" "$LAM/.claude/skills"
  [ -e "$LAM/.claude/skills/edit-capcut-ai" ] || ln -s "$SK" "$LAM/.claude/skills/edit-capcut-ai"
  CHU="$HOME/.claude/skills/video-text-design-2026"
  [ -f "$SK/skill-chu-2026/SKILL.md" ] && [ ! -e "$CHU" ] && ln -s "$SK/skill-chu-2026" "$CHU"
  ok "Thư mục làm việc: $LAM (bỏ footage vào footage/video-thu)"
fi
head -3 "$SK/SKILL.md" | grep -q "name: *edit-capcut-ai" && ok "SKILL.md đúng chuẩn" || { canh "Hỏng SKILL.md"; KQ=1; }

echo
if [ $KQ = 0 ]; then
  printf "\033[32mXONG. Thoát hẳn app Claude (Cmd+Q) rồi mở lại -> tab Code -> chọn thư mục %s -> gõ /edit-capcut-ai\033[0m\n" "$LAM"
else
  printf "\033[33mCòn thiếu mục bắt buộc ở trên — sửa theo gợi ý rồi chạy lại.\033[0m\n"
fi
exit $KQ
