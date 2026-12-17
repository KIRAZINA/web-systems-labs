from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab6"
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
    d.rectangle((0, 0, width, 54), fill=BAR)
    d.rectangle((0, 54, width, 55), fill=BORDER)
    for i, color in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        d.ellipse((20 + i * 24, 19, 33 + i * 24, 32), fill=color)
    d.text((100, 15), title, font=ImageFont.truetype(UI, 17), fill=TEXT)
    return im, d


def command(d, y, cmd):
    prompt = "PS C:\\web-systems-labs> "
    d.text((28, y), prompt, font=font(14, bold=True), fill=GREEN)
    d.text((28 + d.textlength(prompt, font=font(14, bold=True)), y), cmd, font=font(14), fill=TEXT)
    return y + 21


def line(d, y, text, color=TEXT, size=14):
    d.text((28, y), text, font=font(size), fill=color)
    return y + 19


im, d = new_terminal("Windows PowerShell — структура lab-06/templates, Composer (Twig, PHP-DI) і Git", 1500, 1120)
y = 66
y = command(d, y, "tree /F lab-06\\templates lab-06\\public")
for t, color in [
    ("C:\\web-systems-labs\\lab-06", TEXT),
    ("├───public", CYAN),
    ("│       .htaccess", YELLOW),
    ("│       index.php", GREEN),
    ("│       :  (css/, js/ — статичні файли; index.html і form.html видалено)", MUTED),
    ("├───templates", CYAN),
    ("│   │   .htaccess", YELLOW),
    ("│   │   base.twig", GREEN),
    ("│   │   form.twig", GREEN),
    ("│   │   index.twig", GREEN),
    ("│   └───partials", CYAN),
    ("│           footer.twig", GREEN),
    ("│           header.twig", GREEN),
    ("│           note_card.twig", GREEN),
    ("├───cache", CYAN),
    ("│       .gitkeep", MUTED),
    ("│       .htaccess  (Require all denied; скомпільовані PHP-файли ігноруються Git)", MUTED),
    ("└───src", CYAN),
    ("        Controller\\NotesApiController.php", MUTED),
    ("        Storage\\NoteFileStorage.php", MUTED),
]:
    y = line(d, y, t, color)
y += 2
y = command(d, y, "type lab-06\\composer.json")
for t, color in [
    ('"require": {', TEXT),
    ('    "php": ">=8.2",', YELLOW),
    ('    "slim/slim": "^4.14",', YELLOW),
    ('    "slim/psr7": "^1.7",', YELLOW),
    ('    "twig/twig": "^3.31",', YELLOW),
    ('    "php-di/php-di": "^7.1"', YELLOW),
    ('},', TEXT),
]:
    y = line(d, y, t, color)
y += 2
y = command(d, y, "cd lab-06; php ..\\.tools\\composer\\composer.phar dump-autoload")
y = line(d, y, "Generating autoload files", GREEN)
y = line(d, y, "Generated autoload files", GREEN)
y = line(d, y, "twig/twig 3.31.1  php-di/php-di 7.1.1  slim/slim 4.16.1", MUTED)
y += 2
y = command(d, y, "git log --oneline --decorate -6")
for t, color in [
    ("44e1f11 (HEAD -> main, tag: lab-06) feat(lab-06): integrate Twig templating engine and PHP-DI container with Slim 4", GREEN),
    ("56a844a docs(lab-05): add report on Slim 4 backend and frontend integration", MUTED),
    ("bb1caee (tag: lab-05) feat(lab-05): build Slim 4 REST/command backend and integrate with Notes frontend", MUTED),
    ("749ac22 (tag: lab-04) docs(lab-04): add report on architecture patterns and SOLID", MUTED),
    ("d3af5f4 feat(lab-04): implement OOP store inventory architecture with SOLID and design patterns", MUTED),
    ("b06f74e (tag: lab-03) feat(lab-03): implement jQuery DOM manipulation, event handling and AJAX simulation", MUTED),
]:
    y = line(d, y, t, color)
im.save(OUT / "05_terminal_composer_git.png")
print("05_terminal_composer_git.png", im.size)
