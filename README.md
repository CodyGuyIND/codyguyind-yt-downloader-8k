# RAW 8K YOUTUBE DOWNLOADER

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

## RESOLVE LINK fix (no action / failed)
- Click karte hi button **[ RESOLVING... ]** ho jata hai, neeche spinner + status line chalti hai. Pehli baar yt-dlp/deno download ho sakta hai (1-2 min) — wait karo.
- Playlist/radio link (`list=RD...&index=6`) auto single-video URL me badal jata hai, sirf wahi video resolve hota hai.
- Fail ho to popup me **asli yt-dlp error** + fix hint dikhta hai; poora log **[ OPEN LOG ]** button se khulta hai (`yt-dlp-install.log`).
- **"Sign in to confirm you're not a bot"** aaye to neeche **[ COOKIES: OFF ]** button dabakar CHROME / EDGE / FIREFOX select karo (us browser me YouTube login rakho, browser band karke phir RESOLVE karo).
- yt-dlp 2026 ko YouTube ke liye JS runtime (deno) chahiye — app khud deno download karke app folder me rakh deta hai agar system me deno/node na ho.
- Default client block ho to app khud fallback clients (tv/web_safari, android_vr) try karta hai.

## Codec / Windows player (AV1 fix)
Pehle "best" format AV1 aa jata tha aur Windows player "you need a new codec /
AV1 Video Extension" bolta tha. Ab app codec-aware hai:
- **1080p aur neeche (default 1080p): H.264 (avc1) + AAC audio, MP4 container** —
  Windows ke built-in player me bina koi extension ke chalta hai.
- **1440p / 4K / 8K:** YouTube par ye quality sirf VP9/AV1 me hoti hai, H.264
  nahi milta. App VP9 (AV1 se pehle) ko **MKV** me download karta hai aur
  download se pehle warning popup dikhata hai — ye file VLC me chalegi,
  Windows player me nahi. Windows player chahiye to 1080p select karo.
- RESOLVE ke baad thumbnail par **CODEC badge** aur red panel ke neeche
  container line (jaise `CONTAINER: MP4 // H.264+AAC MP4 (WINDOWS OK)`)
  selected quality ka codec dikhati hai; quality badalte hi update hoti hai.
- Purani AV1 file chalani ho to Microsoft Store se free "AV1 Video Extension"
  install karo, ya file VLC me kholo.

## Android APK
Page: `docs/apk.html` — **YOUTUBE 4K MP4 MP3 DOWNLOADER**.
APK: `RAW-8K-YouTube-Downloader.apk` (debug-signed, personal use).
Pure-Java InnerTube engine (yt-dlp ka Linux binary Android par nahi chalta — glibc vs bionic; Gradle/Chaquopy build is VM par daemon-kill ki wajah se nahi ho paya, manual aapt2 pipeline use hua); share-intent receiver
(YouTube Share → app), thumbnail/title resolve, progress/speed/ETA,
saves to `Downloads/RAW8K`.
Android has no ffmpeg, so no merging: sound ke saath best combined MP4
(usually 360p, sometimes 720p) or best Audio M4A; 1080p/4K/8K is
video-only (labelled in UI). MP3 conversion needs ffmpeg, so Android
audio is M4A. Full merge + MP3 = Windows version.
Source: `android-apk/` (rebuild: `android-apk/build.sh`). Kuch videos par bot-check/signature ki wajah se formats nahi mil sakte — Windows yt-dlp version zyada reliable hai.

## iOS
Page: `docs/ios.html`. No IPA possible without Mac + Apple Developer
account, and App Store does not approve YouTube downloaders — iOS
version is a PWA (Safari → Share → Add to Home Screen). yt-dlp cannot
run in a browser, so direct download on iPhone is not possible from
the page; use Windows/Android version.
