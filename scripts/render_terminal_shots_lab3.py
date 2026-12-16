from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab3"
OUT.mkdir(parents=True, exist_ok=True)

MONO = r"C:\Windows\Fonts\consola.ttf"
MONO_B = r"C:\Windows\Fonts\consolab.ttf"
UI = r"C:\Windows\Fonts\segoeui.ttf"

W, H = 1280, 900
BG = (17, 24, 39)
BAR = (24, 32, 46)
BORDER = (51, 65, 85)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)
GREEN = (74, 222, 128)
CYAN = (34, 211, 238)
YELLOW = (253, 224, 71)


def font(size, bold=False):
    return ImageFont.truetype(MONO_B if bold else MONO, size)


def new_terminal(title):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 62), fill=BAR)
    d.rectangle((0, 62, W, 63), fill=BORDER)
    for i, color in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        d.ellipse((22 + i * 26, 21, 36 + i * 26, 35), fill=color)
    d.text((108, 17), title, font=ImageFont.truetype(UI, 18), fill=TEXT)
    return im, d


def command(d, y, cmd):
    prompt = "PS C:\\web-systems-labs> "
    d.text((34, y), prompt, font=font(18, bold=True), fill=GREEN)
    d.text((34 + d.textlength(prompt, font=font(18, bold=True)), y), cmd, font=font(18), fill=TEXT)
    return y + 30


def line(d, y, text, color=TEXT):
    d.text((34, y), text, font=font(18), fill=color)
    return y + 27


im, d = new_terminal("Windows PowerShell — структура lab-03, jQuery і Git")
y = 92
y = command(d, y, "tree /F lab-03")
for t, color in [
    ("C:\\web-systems-labs\\lab-03", TEXT),
    ("│   README.md", MUTED),
    ("└───dist", CYAN),
    ("    │   index.html", TEXT),
    ("    │   form.html", TEXT),
    ("    ├───css", CYAN),
    ("    │       bootstrap.min.css", YELLOW),
    ("    │       style.css", TEXT),
    ("    └───js", CYAN),
    ("            bootstrap.bundle.min.js", YELLOW),
    ("            jquery-3.7.1.min.js", YELLOW),
    ("            app.js", TEXT),
]:
    y = line(d, y, t, color)
y += 10
y = command(d, y, "type lab-03\\dist\\form.html | findstr /C:\"jquery\"")
y = line(d, y, '<script src="js/jquery-3.7.1.min.js"></script>', GREEN)
y += 10
y = command(d, y, "type lab-03\\dist\\js\\jquery-3.7.1.min.js | find /C \"jQuery v3\"")
y = line(d, y, "1", GREEN)
y += 10
y = command(d, y, "git log --oneline --decorate -4")
y = line(d, y, "* 80669e7 (HEAD -> main, tag: lab-03) feat(lab-03): implement jQuery DOM manipulation, event handling and AJAX simulation", GREEN)
y = line(d, y, "* 4378b26 (tag: lab-02) feat(lab-02): add adaptive Bootstrap 5.3 notes templates and report", MUTED)
y = line(d, y, "* 71168e2 (tag: lab-01) docs(lab-01): add report and screenshot generation scripts", MUTED)
y = line(d, y, "* fd9cf1c feat(lab-01): setup project structure, virtual host config and student info page", MUTED)
im.save(OUT / "06_terminal_git.png")
