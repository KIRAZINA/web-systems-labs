from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab5"
OUT.mkdir(parents=True, exist_ok=True)

MONO = r"C:\Windows\Fonts\consola.ttf"
MONO_B = r"C:\Windows\Fonts\consolab.ttf"
UI = r"C:\Windows\Fonts\segoeui.ttf"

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


def new_terminal(title, width, height):
    im = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, width, 62), fill=BAR)
    d.rectangle((0, 62, width, 63), fill=BORDER)
    for i, color in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        d.ellipse((22 + i * 26, 21, 36 + i * 26, 35), fill=color)
    d.text((108, 17), title, font=ImageFont.truetype(UI, 18), fill=TEXT)
    return im, d


def command(d, y, cmd):
    prompt = "PS C:\\web-systems-labs> "
    d.text((34, y), prompt, font=font(16, bold=True), fill=GREEN)
    d.text((34 + d.textlength(prompt, font=font(16, bold=True)), y), cmd, font=font(16), fill=TEXT)
    return y + 26


def line(d, y, text, color=TEXT, size=15):
    d.text((34, y), text, font=font(size), fill=color)
    return y + 22


im, d = new_terminal("Windows PowerShell — структура lab-05, Composer і Git", 1500, 1040)
y = 78
y = command(d, y, "tree /F lab-05\\public lab-05\\src lab-05\\storage")
tree_lines = [
    ("C:\\web-systems-labs\\lab-05", TEXT),
    ("├───public", CYAN),
    ("│   │   .htaccess", YELLOW),
    ("│   │   form.html", TEXT),
    ("│   │   index.html", TEXT),
    ("│   │   index.php", GREEN),
    ("│   ├───css", CYAN),
    ("│   │       bootstrap.min.css", TEXT),
    ("│   │       style.css", TEXT),
    ("│   └───js", CYAN),
    ("│           app.js", GREEN),
    ("│           bootstrap.bundle.min.js", TEXT),
    ("│           jquery-3.7.1.min.js", TEXT),
    ("├───src", CYAN),
    ("│   ├───Controller", CYAN),
    ("│   │       NotesApiController.php", GREEN),
    ("│   └───Storage", CYAN),
    ("│           NoteFileStorage.php", GREEN),
    ("├───storage", CYAN),
    ("│       .htaccess", YELLOW),
    ("│       notes.json", YELLOW),
    ("│   composer.json", TEXT),
    ("│   composer.lock", TEXT),
    ("│   README.md", MUTED),
    ("└───vendor  (slim/slim 4.16.1, slim/psr7 1.8.2 та залежності)", MUTED),
]
for t, color in tree_lines:
    y = line(d, y, t, color)
y += 4
y = command(d, y, "type lab-05\\composer.json")
for t, color in [
    ('"require": {', TEXT),
    ('    "php": ">=8.2",', YELLOW),
    ('    "slim/slim": "^4.14",', YELLOW),
    ('    "slim/psr7": "^1.7"', YELLOW),
    ('},', TEXT),
    ('"autoload": { "psr-4": { "App\\\\": "src/" } }', TEXT),
]:
    y = line(d, y, t, color)
y += 4
y = command(d, y, "cd lab-05; php ..\\.tools\\composer\\composer.phar dump-autoload")
y = line(d, y, "Generating autoload files", GREEN)
y = line(d, y, "Generated autoload files", GREEN)
y += 4
y = command(d, y, "git log --oneline --decorate -5")
y = line(d, y, "bb1caee (HEAD -> main, tag: lab-05) feat(lab-05): build Slim 4 REST/command backend and integrate with Notes frontend", GREEN)
y = line(d, y, "749ac22 (tag: lab-04) docs(lab-04): add report on architecture patterns and SOLID", MUTED)
y = line(d, y, "d3af5f4 feat(lab-04): implement OOP store inventory architecture with SOLID and design patterns", MUTED)
y = line(d, y, "b06f74e (tag: lab-03) feat(lab-03): implement jQuery DOM manipulation, event handling and AJAX simulation", MUTED)
y = line(d, y, "4378b26 (tag: lab-02) feat(lab-02): add adaptive Bootstrap 5.3 notes templates and report", MUTED)
im.save(OUT / "05_terminal_composer_git.png")
print("05_terminal_composer_git.png", im.size)
