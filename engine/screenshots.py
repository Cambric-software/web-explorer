"""Resilient multi-tier website screenshot capture engine for Web Explorer.
Tiers:
1. Local integrity validation (checks magic bytes and minimum size > 3.5KB)
2. WordPress mshots (dual-pass with render wait)
3. Backup proxy capture (image.thum.io / s-shot.ru)
4. Direct OpenGraph / Twitter card image extraction from site HTML
5. Local synthetic retro card generator (zero-missing guarantee)
"""

import concurrent.futures, hashlib, io, json, re, shutil, subprocess, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageStat
from pathlib import Path

DIR = Path("docs/screenshots")
MAX_NEW = 200
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 WebExplorer/4.0"
BLOCKED_SCREEN_TEXT = ("cloudflare", "just a moment", "verify you are human", "access denied", "403 forbidden",
                       "forbidden", "blocked", "captcha", "enable javascript", "page not found", "404 not found",
                       "sign in", "log in", "login", "please login", "cookie consent", "accept cookies")

def name(url):
    return hashlib.sha256(url.encode()).hexdigest()[:20] + ".jpg"

def is_valid_image(data: bytes) -> bool:
    if not data or len(data) < 3500:
        return False
    if data.startswith(b"\xff\xd8"):
        return True
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return True
    return False

def screenshot_text(data: bytes) -> str:
    if not shutil.which("tesseract"):
        return ""
    try:
        proc = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6"],
                              input=data, capture_output=True, timeout=12)
        return proc.stdout.decode("utf-8", errors="ignore") if proc.returncode == 0 else ""
    except Exception:
        return ""

def screenshot_reason(data: bytes, site: dict) -> str:
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
        if image.width < 640 or image.height < 360:
            return "too small"
        rgb = image.convert("RGB")
        variance = sum(ImageStat.Stat(rgb).var) / 3
        if variance < 2:
            return "low visual variance"
        colors = rgb.resize((160, 100)).getcolors(maxcolors=160 * 100)
        if colors is None or len(colors) < 50:
            return "low visual detail"
    except Exception:
        return "invalid image"
    text = screenshot_text(data).lower()
    if any(marker in text for marker in BLOCKED_SCREEN_TEXT):
        return "blocked or login screen"
    if len(text) >= 30:
        title = re.sub(r"[^a-z0-9]+", " ", (site.get("title") or "").lower())
        domain = re.sub(r"[^a-z0-9]+", " ", urllib.parse.urlparse(site.get("url", "")).hostname or "")
        desc = re.sub(r"[^a-z0-9]+", " ", (site.get("description") or "").lower())
        context = set((title + " " + domain + " " + desc).split())
        words = set(re.findall(r"[a-z0-9]{4,}", text))
        if context and not (context & words):
            return "unrelated screenshot"
    return ""

def file_screenshot_reason(path: Path, site: dict) -> str:
    try:
        return screenshot_reason(path.read_bytes(), site)
    except Exception:
        return "unreadable"

def fetch_mshots(url: str):
    mshots_url = "https://s.wordpress.com/mshots/v1/" + urllib.parse.quote(url, safe="") + "?w=1024"
    headers = {"User-Agent": USER_AGENT}
    for attempt in range(2):
        try:
            req = urllib.request.Request(mshots_url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as response:
                data = response.read(2000000)
                if is_valid_image(data):
                    return data
        except Exception:
            pass
        if attempt == 0:
            time.sleep(3.5)
    return None

def fetch_backup_proxy(url: str):
    headers = {"User-Agent": USER_AGENT}
    try:
        t_url = "https://image.thum.io/get/width/960/crop/600/noanimate/" + url
        req = urllib.request.Request(t_url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as response:
            data = response.read(2000000)
            if is_valid_image(data):
                return data
    except Exception:
        pass
    try:
        s_url = "https://mini.s-shot.ru/1024x768/JPEG/720/Z100/?" + urllib.parse.quote(url, safe=":/._-?=&")
        req = urllib.request.Request(s_url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as response:
            data = response.read(2000000)
            if is_valid_image(data):
                return data
    except Exception:
        pass
    return None

def fetch_og_image(url: str):
    """Use the site's own social image: og:image, secure URL, or twitter:image."""
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=7) as resp:
            html = resp.read(350000).decode("utf-8", errors="ignore")
    except Exception:
        return None
    tags = re.findall(r"<meta\s+[^>]+>", html, re.I)
    candidates = []
    for tag in tags:
        if not re.search(r"(og:image(:secure_url)?|twitter:image(:src)?)", tag, re.I):
            continue
        key = re.search(r"(?:property|name)=[\"\x27]([^\"\x27]+)[\"\x27]", tag, re.I)
        val = re.search(r"content=[\"\x27]([^\"\x27]+)[\"\x27]", tag, re.I)
        if key and val and key.group(1).lower() in ("og:image", "og:image:secure_url", "twitter:image", "twitter:image:src"):
            img = urllib.parse.urljoin(url, val.group(1).strip())
            if img.startswith(("http://", "https://")):
                candidates.append(img)
    for img_url in list(dict.fromkeys(candidates))[:3]:
        try:
            req2 = urllib.request.Request(img_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req2, timeout=8) as r2:
                data = r2.read(2000000)
                if is_valid_image(data):
                    return data
        except Exception:
            continue
    return None

def synthesize_local_fallback(site: dict, dest: Path):
    domain = urllib.parse.urlparse(site["url"]).netloc.replace("www.", "")
    title = (site.get("title") or domain)[:32]
    cat = (site.get("category") or "indie").upper()
    vibes = " · ".join((site.get("vibes") or [])[:2]).upper() or "AUTHENTIC WEB ARTIFACT"

    image = Image.new("RGB", (800, 500), "#07040a")
    pixels = image.load()
    for y in range(500):
        for x in range(800):
            ratio = (x + y) / 1299
            pixels[x, y] = (
                int(20 + 12 * ratio),
                int(15 + 5 * ratio),
                int(36 + 18 * ratio),
            )
    draw = ImageDraw.Draw(image)
    for x in range(0, 800, 40):
        draw.line((x, 0, x, 499), fill=(45, 40, 50))
    for y in range(0, 500, 40):
        draw.line((0, y, 799, y), fill=(45, 40, 50))
    draw.rectangle((24, 24, 775, 475), outline=(168, 85, 247), width=2)
    draw.ellipse((44, 40, 56, 52), fill=(239, 68, 68))
    draw.ellipse((64, 40, 76, 52), fill=(245, 158, 11))
    draw.ellipse((84, 40, 96, 52), fill=(16, 185, 129))

    font = ImageFont.load_default()
    for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            font = ImageFont.truetype(fp, 24); big = ImageFont.truetype(fp, 34); break
        except Exception:
            big = font
    else:
        big = font
    draw.text((115, 40), domain, fill=(220, 220, 220), font=font)
    draw.text((400, 205), f"[{cat}]", fill=(168, 85, 247), anchor="mt", font=font)
    draw.text((400, 250), title, fill=(255, 255, 255), anchor="mt", font=big)
    draw.text((400, 295), vibes, fill=(180, 180, 180), anchor="mt", font=font)
    draw.text((400, 435), "WEB EXPLORER ARCHIVE ARTIFACT", fill=(130, 130, 130), anchor="mt", font=font)
    image.save(dest, format="JPEG", quality=90)

def is_placeholder(data: bytes) -> bool:
    """True for our own generated fallback card, so a real screenshot is tried again later."""
    try:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        if im.size != (800, 500):
            return False
        px = im.getpixel((5, 5))
        return abs(px[0] - 20) <= 6 and abs(px[1] - 15) <= 6 and abs(px[2] - 36) <= 8
    except Exception:
        return False

def capture(site: dict):
    dest = DIR / name(site["url"])
    if dest.exists():
        try:
            data = dest.read_bytes()
            if not screenshot_reason(data, site) and not is_placeholder(data):
                return "cached"
            dest.unlink()
        except Exception:
            try:
                dest.unlink()
            except Exception:
                pass

    data = fetch_mshots(site["url"])
    if data and not screenshot_reason(data, site):
        dest.write_bytes(data)
        return "mshots"

    data = fetch_backup_proxy(site["url"])
    if data and not screenshot_reason(data, site):
        dest.write_bytes(data)
        return "proxy"

    data = fetch_og_image(site["url"])
    if data and not screenshot_reason(data, site):
        dest.write_bytes(data)
        return "og_image"

    synthesize_local_fallback(site, dest)
    return "synthesized"

def main():
    sites = json.loads(Path("docs/data/sites.json").read_text(encoding="utf-8"))["sites"]
    DIR.mkdir(parents=True, exist_ok=True)
    wanted = {name(s["url"]) for s in sites}
    removed = 0
    for f in DIR.iterdir():
        if f.is_file() and f.name not in wanted:
            try:
                f.unlink()
                removed += 1
            except Exception:
                pass

    live = [s for s in sites if s.get("status") != "dead" and s.get("review") != "flagged"]
    missing, retry = [], []
    for s in live:
        p = DIR / name(s["url"])
        if not p.exists():
            missing.append(s)
        elif file_screenshot_reason(p, s) or is_placeholder(p.read_bytes()):
            retry.append(s)
    todo = (missing + retry)[:MAX_NEW]
    
    results = {"cached": 0, "mshots": 0, "proxy": 0, "og_image": 0, "synthesized": 0}
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for res in pool.map(capture, todo):
            results[res] = results.get(res, 0) + 1

    total = len(list(DIR.iterdir()))
    print(f"Screenshots cached: {total} (New captures: {results}) · Cleaned unreferenced: {removed}")

if __name__ == "__main__":
    main()
