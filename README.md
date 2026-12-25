# CODYGUYIND YT DOWNLOADER 8K

Windows YouTube downloader, dark navy cyan+red neon HUD, powered by yt-dlp.
Frameless window — custom UI minimise/maximise/close buttons in header, no Windows title bar. Drag header to move, double-click header to maximise.

> **Only download videos you own or have rights to.** Respect copyright and YouTube's Terms of Service.

## Install
1. Install Python from python.org (tick **Add to PATH**).
2. Download ZIP, extract.
3. Double-click `YouTubeDownloader.bat`.
4. yt-dlp auto-installs via pip on first run if missing.
5. For merging 1080p+ video+audio and MP3 conversion, install **ffmpeg** (ffmpeg.org) and add to PATH.
6. Optional thumbnail preview: `pip install pillow`.

## Use
1. Paste URL (or **PASTE** button), press **RESOLVE LINK** — thumbnail, duration, codec load hote hain.
2. **FORMAT: MP4 VIDEO** (red panel): 8K / 4K / 1440p / 1080p / 720p select karo.
3. **FORMAT: MP3 AUDIO** (cyan panel): 320 / 256 / 128 kbps select karo.
4. **DOWNLOAD MP4** ya **DOWNLOAD MP3** dabao. Circular ring %, speed, ETA, thread matrix live dikhta hai.
5. **PAUSE** toggle, **OPEN FOLDER** se save folder choose/open karo.
6. Voice + popup: start par "Downloading started", complete par "Completed" / "Downloading completed".

## yt-dlp install fix / troubleshooting
Agar `yt-dlp install failed` aaye to ab app khud ye sab try karta hai, isi order me:
1. Python module `yt_dlp` already installed hai to wahi use hota hai.
2. App folder me `yt-dlp.exe` hai to wahi use hota hai.
3. pip ke kai tareeke: `python -m pip install --user -U yt-dlp`, bina `--user`, `ensurepip` se pip bootstrap karke retry, PATH wala `pip`.
4. Sab fail ho to official standalone **yt-dlp.exe** (github.com/yt-dlp/yt-dlp/releases) app folder me download karke usi se download hota hai — pip ki zaroorat hi nahi.

Har attempt ka asli error popup me dikhta hai aur poora output **`yt-dlp-install.log`** (app folder) me save hota hai.
Manual fix: Command Prompt me `python -m pip install --user -U yt-dlp`, ya yt-dlp.exe download karke app folder me rakh do.
Check karne ke liye: `python YouTubeDownloader.py --check-ytdlp`

**ffmpeg:** 1080p+ video+audio merge aur MP3 conversion ke liye ffmpeg chahiye.
Install: `winget install Gyan.FFmpeg` (phir app restart), ya ffmpeg.org se download karke PATH me add karo. `.bat` launcher ffmpeg na mile to ye note dikhata hai.
