"""Khác biệt Windows / Mac ở một chỗ (03/12/2026): thư mục CapCut, CapCut đang mở, Chrome, Python của .venv.

Mac: CapCut bản tải từ web lưu ở ~/Movies/CapCut/User Data; bản App Store (sandbox) ở
~/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data. Ghi đè bằng biến môi trường CAPCUT_USER_DATA
hoặc "capcut_drafts" trong may.json.
"""
import os, shutil, subprocess, sys
from pathlib import Path

WIN = os.name == "nt"
MAC = sys.platform == "darwin"
SH = WIN            # capcut-cli là capcut.cmd trên Windows (cần shell); Mac/Linux gọi thẳng danh sách lệnh


def capcut_user_data():
    if os.environ.get("CAPCUT_USER_DATA"):
        return Path(os.environ["CAPCUT_USER_DATA"])
    if WIN:
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local"))) / "CapCut" / "User Data"
    ung = [Path.home() / "Movies/CapCut/User Data",
           Path.home() / "Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data"]
    return next((p for p in ung if p.exists()), ung[0])


def capcut_drafts():
    return capcut_user_data() / "Projects" / "com.lveditor.draft"


def capcut_cache():
    return capcut_user_data() / "Cache"


def capcut_dang_mo():
    try:
        if WIN:
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True).stdout
            return "CapCut.exe" in out
        return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0
    except Exception:
        return False


def tim_chrome():
    if WIN:
        for b in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")):
            for c in (Path(b, "Google/Chrome/Application/chrome.exe"), Path(b, "Microsoft/Edge/Application/msedge.exe")):
                if b and c.is_file():
                    return str(c)
        return None
    for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome")):
        if os.path.isfile(c):
            return c
    return next((shutil.which(x) for x in ("google-chrome", "chromium", "chromium-browser") if shutil.which(x)), None)


def venv_py(thu_muc):
    """Python trong <thu_muc>/.venv của máy này."""
    d = Path(thu_muc) / ".venv"
    return d / "Scripts" / "python.exe" if WIN else d / "bin" / "python"
