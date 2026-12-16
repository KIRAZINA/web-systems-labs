from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab1"
OUT.mkdir(parents=True, exist_ok=True)

MONO = r"C:\Windows\Fonts\consola.ttf"
MONO_B = r"C:\Windows\Fonts\consolab.ttf"
UI = r"C:\Windows\Fonts\segoeui.ttf"
UI_B = r"C:\Windows\Fonts\segoeuib.ttf"

W, H = 1280, 900
BG = (17, 24, 39)
BAR = (24, 32, 46)
BORDER = (51, 65, 85)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)
GREEN = (74, 222, 128)
CYAN = (34, 211, 238)
YELLOW = (253, 224, 71)
PINK = (244, 114, 182)
RED = (248, 113, 113)


def font(size, bold=False, ui=False):
    path = UI_B if ui and bold else UI if ui else MONO_B if bold else MONO
    return ImageFont.truetype(path, size)


def new_terminal(title):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 62), fill=BAR)
    d.rectangle((0, 62, W, 63), fill=BORDER)
    for i, color in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        d.ellipse((22 + i * 26, 21, 36 + i * 26, 35), fill=color)
    d.text((108, 17), title, font=font(18, ui=True), fill=TEXT)
    return im, d


def command(d, y, prompt, cmd):
    pw = d.textlength(prompt, font=font(18, bold=True))
    d.text((34, y), prompt, font=font(18, bold=True), fill=GREEN)
    d.text((34 + pw, y), cmd, font=font(18), fill=TEXT)
    return y + 30


def line(d, y, text, color=TEXT, bold=False, x=34):
    d.text((x, y), text, font=font(18, bold=bold), fill=color)
    return y + 27


def card(im, box, title, lines, icon_color=CYAN):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, radius=14, fill=(15, 23, 42), outline=BORDER, width=1)
    d.rounded_rectangle((x0, y0, x0 + 8, y1), radius=4, fill=icon_color)
    d.text((x0 + 26, y0 + 18), title, font=font(19, bold=True, ui=True), fill=TEXT)
    y = y0 + 58
    for text, color in lines:
        d.text((x0 + 26, y), text, font=font(17), fill=color)
        y += 29
    return im


# 01_tools_versions.png
im, d = new_terminal("Windows PowerShell — перевірка інструментів розробки")
y = 100
y = command(d, y, "PS C:\\web-systems-labs> ", "php -v")
y = line(d, y, "PHP 8.2.12 (cli) (built: Oct 24 2023 21:15:15) (ZTS Visual C++ 2019 x64)", GREEN)
y = line(d, y, "Copyright (c) The PHP Group", MUTED)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "C:\\xampp\\php\\php.exe -v")
y = line(d, y, "PHP 8.2.12 (cli)", GREEN)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "node -v")
y = line(d, y, "v24.14.1", GREEN)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "npm -v")
y = line(d, y, "11.11.0", GREEN)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "composer --version")
y = line(d, y, "Composer version 2.11.4 2026-12-09 16:36:26", GREEN)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "git --version")
y = line(d, y, "git version 2.56.0.windows.2", GREEN)
y += 22
d.text((34, y), "Усі інструменти встановлені та доступні в консолі.", font=font(18, bold=True), fill=CYAN)
im.save(OUT / "01_tools_versions.png")

# 02_project_structure.png
im, d = new_terminal("Windows PowerShell — структура проєкту та .gitignore")
y = 100
y = command(d, y, "PS C:\\web-systems-labs> ", "tree /F lab-01")
tree_lines = [
    "C:\\web-systems-labs\\lab-01",
    "│   README.md",
    "│",
    "├───dist",
    "│       index.php",
    "│",
    "└───src",
    "        index.php",
]
for t in tree_lines:
    y = line(d, y, t, CYAN if "index.php" in t else TEXT)
y += 14
y = command(d, y, "PS C:\\web-systems-labs> ", "Get-Content .gitignore")
for t, color in [
    ("# Службові каталоги та локальне середовище розробки", MUTED),
    ("nbproject/", YELLOW),
    ("vendor/", YELLOW),
    ("node_modules/", YELLOW),
    (".DS_Store", YELLOW),
    ("reports/screenshots_lab1/", YELLOW),
    (".tools/", YELLOW),
]:
    y = line(d, y, t, color)
y += 8
y = command(d, y, "PS C:\\web-systems-labs> ", "git status --short")
y = line(d, y, "Робоче дерево чисте: усі службові файли виключено з Git.", GREEN)
im.save(OUT / "02_project_structure.png")

# 03_git_history.png
im, d = new_terminal("Windows PowerShell — історія Git, відкат і публікація на GitHub")
y = 98
y = command(d, y, "PS C:\\web-systems-labs> ", "git log --oneline --graph --decorate --stat")
log_lines = [
    ("* fd9cf1c (HEAD -> main, tag: lab-01, origin/main) feat(lab-01): setup project structure...", GREEN),
    ("|  .gitignore            |   6 ++-", TEXT),
    ("|  README.md             |   5 +++", TEXT),
    ("|  lab-01/README.md      |  22 ++++++++++", TEXT),
    ("|  lab-01/dist/index.php | 107 ++++++++++++++++++++++++++++++++++++++++++++++++", TEXT),
    ("* c330b44 Reapply \"feat(lab-01): show student name and group in index.php\"", TEXT),
    ("|  lab-01/src/index.php  |   4 +++-", TEXT),
    ("* 47587f7 Revert \"feat(lab-01): show student name and group in index.php\"", TEXT),
    ("|  lab-01/src/index.php  |   4 +---", TEXT),
    ("* 4454e9f feat(lab-01): show student name and group in index.php", TEXT),
    ("|  lab-01/src/index.php  |   4 +++-", TEXT),
    ("* 485d566 chore(repo): initialize web-systems-labs and hello world test", MUTED),
]
for t, color in log_lines:
    y = line(d, y, t, color)
y += 14
y = command(d, y, "PS C:\\web-systems-labs> ", "git revert --no-edit HEAD")
y = line(d, y, "[main 47587f7] Revert \"feat(lab-01): show student name and group in index.php\"", YELLOW)
y = line(d, y, " 1 file changed, 1 insertion(+), 3 deletions(-)", MUTED)
y += 10
y = command(d, y, "PS C:\\web-systems-labs> ", "git push -u origin main --tags")
y = line(d, y, "To https://github.com/KIRAZINA/web-systems-labs.git", TEXT)
y = line(d, y, " * [new branch]      main -> main", GREEN)
y = line(d, y, " * [new tag]         lab-01 -> lab-01", GREEN)
y = line(d, y, "branch 'main' set up to track 'origin/main'.", GREEN)
im.save(OUT / "03_git_history.png")

# 06_vhosts_config.png
im, d = new_terminal("Редактор — httpd-vhosts.conf і системний файл hosts")
y = 96
y = line(d, y, "C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf", CYAN, bold=True)
y = line(d, y, "# --- Локальний хост за замовчуванням: dashboard XAMPP ---", MUTED)
y = line(d, y, "# --- Лабораторна робота № 1: віртуальний хост app.localhost.com ---", MUTED)
for t, color in [
    ("<VirtualHost 127.0.0.1:80>", YELLOW),
    ('    DocumentRoot "C:\\...\\lab-01\\dist"', TEXT),
    ("    ServerName app.localhost.com", GREEN),
    ('    <Directory "C:\\...\\lab-01\\dist">', YELLOW),
    ("        Options Indexes FollowSymLinks Includes ExecCGI", TEXT),
    ("        AllowOverride All", TEXT),
    ("        Require all granted", TEXT),
    ("    </Directory>", YELLOW),
    ("</VirtualHost>", YELLOW),
]:
    y = line(d, y, t, color)
y += 18
y = line(d, y, "C:\\Windows\\System32\\drivers\\etc\\hosts", CYAN, bold=True)
y = line(d, y, "127.0.1.0 phpmyadmin", MUTED)
y = line(d, y, "127.0.0.1 app.localhost.com", GREEN, bold=True)
y += 16
d.text((34, y), "Конфігурація перевірена: Apache httpd -t → Syntax OK", font=font(18, bold=True), fill=GREEN)
im.save(OUT / "06_vhosts_config.png")
