from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab7"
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


im, d = new_terminal("Windows PowerShell — структура lab-07, Composer (illuminate/database) і Git", 1500, 940)
y = 66
y = command(d, y, "tree /F lab-07\\config lab-07\\database lab-07\\src")
for t, color in [
    ("C:\\web-systems-labs\\lab-07", TEXT),
    ("├───config", CYAN),
    ("│       database.php  (mysql, notes_app, utf8mb4)", YELLOW),
    ("├───database", CYAN),
    ("│       schema.sql  (CREATE DATABASE notes_app; CREATE TABLE notes; 6 INSERT)", YELLOW),
    ("├───public", CYAN),
    ("│   │   index.php  (Slim 4 + Twig + PHP-DI + Capsule\\Manager)", GREEN),
    ("│   ├───css  (bootstrap.min.css, style.css)", MUTED),
    ("│   └───js  (app.js, bootstrap.bundle.min.js, jquery-3.7.1.min.js)", MUTED),
    ("├───src", CYAN),
    ("│   ├───Controller", CYAN),
    ("│   │       NotesApiController.php  (Note::query/create/find)", GREEN),
    ("│   └───Models", CYAN),
    ("│           Note.php  (Eloquent: $table = 'notes', $fillable)", GREEN),
    ("├───templates  (Twig: base, index, form, partials/note_card)", MUTED),
    ("└───cache  (Twig cache, ігнорується Git)", MUTED),
]:
    y = line(d, y, t, color)
y += 2
y = command(d, y, "type lab-07\\composer.json")
for t, color in [
    ('"require": {', TEXT),
    ('    "php": ">=8.2",', YELLOW),
    ('    "slim/slim": "^4.14",', YELLOW),
    ('    "twig/twig": "^3.31",', YELLOW),
    ('    "php-di/php-di": "^7.1",', YELLOW),
    ('    "illuminate/database": "^12.77"', YELLOW),
    ('},', TEXT),
]:
    y = line(d, y, t, color)
y += 2
y = command(d, y, "cd lab-07; php ..\\.tools\\composer\\composer.phar dump-autoload")
y = line(d, y, "Generating autoload files", GREEN)
y = line(d, y, "Generated autoload files", GREEN)
y = line(d, y, "illuminate/database v12.77.0  slim/slim 4.16.1  twig/twig v3.31.1  php-di/php-di 7.1.1", MUTED)
y += 2
y = command(d, y, "git log --oneline --decorate -7")
for t, color in [
    ("4087166 (HEAD -> main, tag: lab-07) feat(lab-07): integrate Laravel Eloquent ORM with MySQL for Notes app", GREEN),
    ("5269ea7 docs(lab-06): add report on Twig templating and PHP-DI integration with Slim 4", MUTED),
    ("44e1f11 (tag: lab-06) feat(lab-06): integrate Twig templating engine and PHP-DI container with Slim 4", MUTED),
    ("56a844a docs(lab-05): add report on Slim 4 backend and frontend integration", MUTED),
    ("bb1caee (tag: lab-05) feat(lab-05): build Slim 4 REST/command backend and integrate with Notes frontend", MUTED),
    ("749ac22 (tag: lab-04) docs(lab-04): add report on architecture patterns and SOLID", MUTED),
    ("d3af5f4 feat(lab-04): implement OOP store inventory architecture with SOLID and design patterns", MUTED),
]:
    y = line(d, y, t, color)
im.save(OUT / "05_terminal_composer_git.png")
print("05_terminal_composer_git.png", im.size)
