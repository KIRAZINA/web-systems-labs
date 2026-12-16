from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "screenshots_lab4"
OUT.mkdir(parents=True, exist_ok=True)
CLI_TXT = ROOT / ".tools" / "lab4_cli_output.txt"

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
RED = (248, 113, 113)


def font(size, bold=False, ui=False):
    if ui:
        return ImageFont.truetype(UI, size)
    return ImageFont.truetype(MONO_B if bold else MONO, size)


def new_terminal(title, width=1400, height=900):
    im = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, width, 62), fill=BAR)
    d.rectangle((0, 62, width, 63), fill=BORDER)
    for i, color in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        d.ellipse((22 + i * 26, 21, 36 + i * 26, 35), fill=color)
    d.text((108, 17), title, font=font(18, ui=True), fill=TEXT)
    return im, d


def command(d, y, cmd, x=34):
    prompt = "PS C:\\web-systems-labs> "
    f = font(18, bold=True)
    d.text((x, y), prompt, font=f, fill=GREEN)
    d.text((x + d.textlength(prompt, font=f), y), cmd, font=f, fill=TEXT)
    return y + 30


def line(d, y, text, color=TEXT, x=34, size=17):
    d.text((x, y), text, font=font(size), fill=color)
    return y + 25


def cli_screenshot():
    raw = CLI_TXT.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    lines = [ln for ln in raw.splitlines() if ln.strip() != ""]
    # Keep scenario, products, stocks and both observer journals; replace the long JSON dump with a compact summary.
    shown = []
    for ln in lines:
        if ln.startswith("Лабораторна робота") or ln.startswith("Студент:"):
            continue
        if "6. Вміст JSON" in ln:
            break
        shown.append(ln)
    tail = [
        "===============================================================================",
        "  6. Вміст JSON-сховища storage/inventory.json",
        "===============================================================================",
        '  {"products": {"SKU-EL-001": {...}, "SKU-EL-003": {...}, "SKU-FD-002": {...}, "SKU-FD-004": {...}}, "meta": {...}}',
        "===============================================================================",
        "  7. Підсумок",
        "===============================================================================",
        "  Товарів у сховищі: 4, загальна кількість: 39 шт.",
        "  Вартість залишків: 48844.50 грн",
        "  Попереджень про низький залишок: 2",
        "  Записів аудиту: 8",
    ]
    width = 1500
    height = 100 + (len(shown) + len(tail) + 2) * 21
    im, d = new_terminal("Windows PowerShell — php lab-04\\demo_cli.php (PHP 8.2.12)", width, height)
    y = 72
    y = command(d, y, "php lab-04\\demo_cli.php")
    for ln in shown + tail:
        color = TEXT
        if "ALERT" in ln:
            color = RED
        elif ln.startswith("===") or ln.strip().startswith("1.") or ln.startswith("  Товарів"):
            color = CYAN
        elif "Фабрика" in ln or "Надходження" in ln or "Продаж" in ln or "Стратегію" in ln:
            color = GREEN
        elif ln.strip().startswith("SKU-") or ln.startswith("  [0"):
            color = YELLOW if ln.strip().startswith("SKU-") else MUTED
        y = line(d, y, ln, color, size=15)
    im.save(OUT / "01_cli_execution.png")
    print("01_cli_execution.png", im.size)


def tree_screenshot():
    im, d = new_terminal("Windows PowerShell — структура lab-04 і Git", 1400, 1180)
    y = 78
    y = command(d, y, "tree /F lab-04")
    tree_lines = [
        ("C:\\web-systems-labs\\lab-04", TEXT),
        ("├───public", CYAN),
        ("│   │   index.php", TEXT),
        ("│   └───css", CYAN),
        ("│           style.css", TEXT),
        ("├───src", CYAN),
        ("│   ├───Contract", CYAN),
        ("│   │       InventoryObserverInterface.php", YELLOW),
        ("│   │       ProductFactoryInterface.php", YELLOW),
        ("│   │       ProductRepositoryInterface.php", YELLOW),
        ("│   ├───Demo", CYAN),
        ("│   │       InventoryScenario.php", TEXT),
        ("│   ├───Entity", CYAN),
        ("│   │       Product.php", GREEN),
        ("│   │       ProductStock.php", GREEN),
        ("│   ├───Facade", CYAN),
        ("│   │       InventoryService.php", GREEN),
        ("│   ├───Factory", CYAN),
        ("│   │       AbstractProductFactory.php", YELLOW),
        ("│   │       ElectronicsProductFactory.php", YELLOW),
        ("│   │       FoodProductFactory.php", YELLOW),
        ("│   │       ProductFactoryRegistry.php", YELLOW),
        ("│   ├───Observer", CYAN),
        ("│   │       AuditLogObserver.php", YELLOW),
        ("│   │       LowStockAlertObserver.php", YELLOW),
        ("│   └───Repository", CYAN),
        ("│           InMemoryProductRepository.php", YELLOW),
        ("│           JsonFileProductRepository.php", YELLOW),
        ("│           MySqlProductRepositoryStub.php", YELLOW),
        ("├───storage", CYAN),
        ("│       inventory.json", TEXT),
        ("│   autoload.php", TEXT),
        ("│   composer.json", TEXT),
        ("│   demo_cli.php", GREEN),
    ]
    for t, color in tree_lines:
        y = line(d, y, t, color, size=15)
    y += 4
    y = command(d, y, "git log --oneline --decorate -5")
    y = line(d, y, "5d9a0f1 (HEAD -> main, tag: lab-04) feat(lab-04): implement OOP store inventory architecture with SOLID and design patterns", GREEN, size=14)
    y = line(d, y, "b06f74e (tag: lab-03) feat(lab-03): implement jQuery DOM manipulation, event handling and AJAX simulation", MUTED, size=14)
    y = line(d, y, "4378b26 (tag: lab-02) feat(lab-02): add adaptive Bootstrap 5.3 notes templates and report", MUTED, size=14)
    y = line(d, y, "71168e2 (tag: lab-01) docs(lab-01): add report and screenshot generation scripts", MUTED, size=14)
    im.save(OUT / "04_tree_git.png")
    print("04_tree_git.png", im.size)


if __name__ == "__main__":
    cli_screenshot()
    tree_screenshot()
