from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image
import copy

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "Тітульний аркуш_2023.docx"
OUT = ROOT / "reports" / "Лабораторна_робота_6_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab6"


def set_run_font(run, name="Times New Roman", size=None, bold=None, italic=None, color=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_para(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=0.0, before=0, after=0, line=1.5, keep=False):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Pt(first_line)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep


def clear_para(p):
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def border(cell, color="C9D3DF", sz="5"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)


def table_width(table, cm=16.5):
    tbl_pr = table._tbl.tblPr
    w = tbl_pr.find(qn("w:tblW"))
    if w is None:
        w = OxmlElement("w:tblW")
        tbl_pr.append(w)
    w.set(qn("w:w"), str(int(cm / 2.54 * 1440)))
    w.set(qn("w:type"), "dxa")


def title_page(doc):
    dst = doc.paragraphs
    mapping = {
        8: "Лабораторна робота № 6",
        9: "Використання шаблонізатору Twig в кооперації з Slim Framework",
        10: "з дисципліни: «Програмування та підтримка web-систем»",
        11: "",
        12: "",
        13: "",
        19: "студент гр. КН01-25-М",
        20: "Зінченко Кирило Русланович",
        21: " «___»   _________2026",
        26: "2026 р.",
    }
    for idx in (16, 21):
        p = dst[idx]
        clear_para(p)
        r = p.add_run(" «___»   __________2026" if idx == 16 else " «___»   _________2026")
        set_run_font(r, "Times New Roman", 14)
    for idx, text in mapping.items():
        p = dst[idx]
        rpr = None
        for r in p.runs:
            if r._r.rPr is not None:
                rpr = copy.deepcopy(r._r.rPr)
                break
        clear_para(p)
        r = p.add_run(text)
        if rpr is not None:
            r._r.insert(0, rpr)
        set_run_font(r, "Times New Roman", 14)
        if idx == 8:
            r.font.size = Pt(30)
        elif idx == 9:
            r.font.size = Pt(17)
            p.paragraph_format.line_spacing = 1.15
        elif idx == 10:
            r.font.size = Pt(15)
            p.paragraph_format.line_spacing = 1.15
        elif idx in (11, 12, 13):
            p.paragraph_format.line_spacing = 1.0
        elif idx in (19, 20, 21):
            r.font.size = Pt(14)
        elif idx == 26:
            r.font.size = Pt(22)
    for idx in (3, 4, 5, 6, 10, 11, 12, 13, 17, 22, 23, 24, 25):
        pf = dst[idx].paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
    for idx in (0, 1, 2, 8, 14, 15, 16, 18, 19, 20, 21, 26):
        dst[idx].paragraph_format.line_spacing = 1.0
    for idx in (8, 9):
        dst[idx].paragraph_format.space_before = Pt(8)
        dst[idx].paragraph_format.space_after = Pt(2)


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    set_para(p, WD_ALIGN_PARAGRAPH.LEFT, before=12 if level == 1 else 8, after=6 if level == 1 else 4, line=1.5, keep=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14, bold=True)
    return p


def para(doc, text, first_line=18):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=first_line, line=1.5)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14)
    return p


def code(doc, text, caption=None):
    if caption:
        p = doc.add_paragraph()
        set_para(p, WD_ALIGN_PARAGRAPH.LEFT, line=1.0, keep=True)
        r = p.add_run(caption)
        set_run_font(r, "Times New Roman", 11, bold=True, italic=True, color=RGBColor(71, 85, 105))
    table = doc.add_table(rows=1, cols=1)
    table.alignment = 1
    table_width(table)
    cell = table.cell(0, 0)
    shade(cell, "F7F9FC")
    border(cell)
    lines = text.rstrip("\n").splitlines()
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        set_para(p, WD_ALIGN_PARAGRAPH.LEFT, line=1.0, before=0, after=0)
        r = p.add_run(line if line else " ")
        set_run_font(r, "Consolas", 8.5 if len(line) > 105 else 10)
    sp = doc.add_paragraph()
    set_para(sp, line=1.0)
    return table


def figure(doc, filename, caption, width_cm=13.0):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, line=1.0, keep=True)
    with Image.open(SHOTS / filename) as im:
        px_w, px_h = im.size
    max_h_cm = 12.0
    width_cm = min(width_cm, max_h_cm * px_w / px_h)
    run = p.add_run()
    run.add_picture(str(SHOTS / filename), width=Cm(width_cm))
    c = doc.add_paragraph()
    set_para(c, WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.15)
    r = c.add_run(caption)
    set_run_font(r, "Times New Roman", 12)


def page_number_footer(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    ins = OxmlElement("w:instrText")
    ins.set(qn("xml:space"), "preserve")
    ins.text = " PAGE "
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "end")
    run._r.extend([f1, ins, f2])
    set_run_font(run, "Times New Roman", 12)


def toc(doc):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.5)
    r = p.add_run("ЗМІСТ")
    set_run_font(r, "Times New Roman", 14, bold=True)
    for entry in [
        "МЕТА РОБОТИ",
        "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ",
        "ХІД РОБОТИ",
        "1. Встановлення Twig і PHP-DI та підготовка проєкту lab-06",
        "2. Декомпозиція інтерфейсу на Twig-шаблони",
        "3. Контейнер DI\\Container і кешування шаблонів у public/index.php",
        "4. Інтеграція Twig зі Slim 4 і jQuery front-end",
        "5. Тестування SSR-рендерингу, кешу та API",
        "ВИСНОВОК",
    ]:
        q = doc.add_paragraph()
        set_para(q, WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
        rr = q.add_run(entry)
        set_run_font(rr, "Times New Roman", 13)


def extract(rel_path, ranges):
    lines = (ROOT / rel_path).read_text(encoding="utf-8").splitlines()
    chunks = []
    for a, b in ranges:
        chunks.append("\n".join(lines[a - 1:b]))
    return "\n// ...\n".join(chunks)


def main():
    doc = Document(TEMPLATE)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.footer_distance = Cm(1.0)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)
    title_page(doc)

    new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    new_sec.page_width = Cm(21.0)
    new_sec.page_height = Cm(29.7)
    new_sec.left_margin = Cm(3.0)
    new_sec.right_margin = Cm(1.5)
    new_sec.top_margin = Cm(1.8)
    new_sec.bottom_margin = Cm(1.8)
    new_sec.footer_distance = Cm(1.0)
    toc(doc)

    heading(doc, "МЕТА РОБОТИ")
    para(doc, "Розробити шаблон на основі шаблонізатора Symfony Twig та використати його сумісно зі Slim Framework 4: навчитися встановлювати Twig і контейнер PHP-DI через Composer, розбивати HTML-сторінку додатку «Записник» на функціональні частини (header, content, footer, note_card), реєструвати Twig у контейнері залежностей та керувати кешуванням скомпільованих шаблонів.")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "Скопіювати проєкт lab-05 у новий каталог lab-06, видалити статичні public/index.html і public/form.html та встановити через Composer пакети twig/twig і php-di/php-di. Створити каталоги templates/ (з підкаталогом partials/) і cache/ із захистом .htaccess Require all denied та правилами .gitignore для згенерованих файлів кешу. Розбити сторінки на шаблони base.twig, partials/header.twig, partials/footer.twig, partials/note_card.twig, index.twig і form.twig із наслідуванням ({% extends %}), підключенням частин ({% include %}), циклом {% for %} і розгалуженнями {% if %}. У public/index.php ініціалізувати DI\\Container, зареєструвати сервіси 'twig' (FilesystemLoader, Environment із cache => ROOT_DIR . '/cache/' та auto_reload), NoteFileStorage і NotesApiController, підключити контейнер до Slim через AppFactory::setContainer() і налаштувати маршрути GET / (з фільтром ?filter=all|important|ordinary), GET /form та наявні API-маршрути GET /api/notes, POST /api/add, POST /api/remove. Оновити jQuery-взаємодію для вже відрендерених сервером карток, перевірити SSR-рендеринг, появу скомпільованих шаблонів у cache/ та динамічне видалення і додавання заміток, оформити звіт.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "У репозиторії web-systems-labs створено каталог lab-06 шляхом копіювання lab-05 без каталогу vendor. З lab-06/public видалено статичні файли index.html і form.html, оскільки тепер HTML-сторінки генеруються виключно шаблонізатором Twig. У C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf для віртуального хосту app.localhost.com змінено DocumentRoot і <Directory> на lab-06\\public; після перевірки httpd.exe -t (Syntax OK) Apache перезапущено.")

    heading(doc, "1. Встановлення Twig і PHP-DI та підготовка проєкту lab-06", level=2)
    para(doc, "Залежності встановлено командою composer require twig/twig php-di/php-di (із локальним Composer 2.11.4, запущеним через C:\\xampp\\php\\php.exe): twig/twig v3.31.1, php-di/php-di 7.1.1, php-di/invoker 2.3.7, laravel/serializable-closure v2.2.0, symfony/polyfill-ctype v1.37.0, symfony/polyfill-mbstring v1.44.1, symfony/deprecation-contracts v3.8.1 та наявні раніше slim/slim 4.16.1 і slim/psr7 1.8.2. Після цього виконано composer dump-autoload і оновлено lab-06/composer.json (лістинг 6.1). Створено каталоги lab-06/templates/ (із підкаталогом partials/), lab-06/cache/ із файлами .gitkeep і .htaccess (Require all denied), а також lab-06/templates/.htaccess для заборони прямого доступу до вихідних шаблонів; у .gitignore додано правила lab-06/cache/* з винятками для .gitkeep і .htaccess, тому скомпільовані файли Twig не потрапляють у репозиторій.")
    code(doc, extract("lab-06/composer.json", [(1, 19)]), caption="Лістинг 6.1 – Файл composer.json із залежностями twig/twig і php-di/php-di")

    heading(doc, "2. Декомпозиція інтерфейсу на Twig-шаблони", level=2)
    para(doc, "Згідно з методичкою сторінку розбито на три головні блоки header, content, footer, які в свою чергу розділено на функціональні частини-шаблони: base.twig — базовий каркас HTML5 (head, підключення Bootstrap 5.3 і style.css, блоки title, content, scripts, контейнер toastContainer, {% include 'partials/header.twig' %}, {% include 'partials/footer.twig' %}); partials/header.twig — адаптивний navbar із підсвічуванням активного пункту меню за змінними page і filter (Головна, Додати, випадаюче меню «Показати» зі значеннями Усі, Важливі, Звичайні, посилання /?filter=...); partials/footer.twig — підвал із написом «© Зінченко Кирило Русланович, група КН01-25-М»; partials/note_card.twig — компонент окремої картки замітки, який приймає змінну note (note.id, note.title, note.text, note.category_label, note.importance_label, note.date, кнопки «Видалити» з app-act=\"remove-element\" і app-rel та «Редагувати»). Шаблони base.twig і note_card.twig наведено в лістингу 6.2.")
    code(doc, extract("lab-06/templates/base.twig", [(1, 29)]) + "\n{# partials/note_card.twig #}\n" + extract("lab-06/templates/partials/note_card.twig", [(1, 18)]), caption="Лістинг 6.2 – Базовий каркас base.twig і компонент картки partials/note_card.twig")

    para(doc, "Шаблон index.twig наслідує base.twig, перевизначає блок title і блок content: виводить hero-панель, лічильник заміток ({% if filter == 'important' %} ... {% elseif %} ... {% else %}), а в контейнері #notesList через {% for note in notes %} підключає картку {% include 'partials/note_card.twig' with {'note': note} only %}; якщо заміток немає, виконується гілка {% else %} з повідомленням «Заміток поки що немає». Шаблон form.twig наслідує base.twig і виводить форму #noteForm із полями title, text, category (список категорій формується з масиву categories у циклі {% for value, label in categories %}) та прапорцем isImportant (лістинг 6.3).")
    code(doc, extract("lab-06/templates/index.twig", [(1, 38)]) + "\n{# form.twig (фрагмент) #}\n" + extract("lab-06/templates/form.twig", [(1, 15), (29, 35), (52, 52)]), caption="Лістинг 6.3 – Шаблон головної сторінки index.twig і форма form.twig")

    heading(doc, "3. Контейнер DI\\Container і кешування шаблонів у public/index.php", level=2)
    para(doc, "У public/index.php створено контейнер залежностей $container = new Container() (PHP-DI). У ньому зареєстровано сервіс 'twig' — замикання, яке створює FilesystemLoader(ROOT_DIR . '/templates/') і Environment($loader, ['cache' => ROOT_DIR . '/cache/', 'auto_reload' => true, 'debug' => true]); сервіс NoteFileStorage із файлом ROOT_DIR . '/storage/notes.json' і сервіс NotesApiController, який отримує сховище через $c->get(NoteFileStorage::class). Контейнер підключено до Slim через AppFactory::setContainer($container), після чого додано BodyParsingMiddleware, RoutingMiddleware та ErrorMiddleware. У замиканнях маршрутів контейнер доступний через $this->get('twig') і $this->get(NoteFileStorage::class) (лістинг 6.4).")
    code(doc, extract("lab-06/public/index.php", [(20, 49)]), caption="Лістинг 6.4 – Реєстрація сервісів Twig, NoteFileStorage, NotesApiController у DI\\Container")

    heading(doc, "4. Інтеграція Twig зі Slim 4 і jQuery front-end", level=2)
    para(doc, "Маршрут GET / виконує серверний рендеринг: читає зі сховища всі замітки, перевіряє параметр ?filter=all|important|ordinary, формує підписи категорій і важливості з констант NoteFileStorage::CATEGORIES і IMPORTANCE_LABELS, фільтрує замітки на сервері та викликає $twig->render('index.twig', ['page' => 'home', 'filter' => $filter, 'notes' => $notes, 'total' => count($allNotes)]). Маршрут GET /form рендерить form.twig із масивом categories. Обидві сторінки повертаються з Content-Type: text/html; charset=utf-8 і Cache-Control: no-store. Маршрути GET /api/notes, POST /api/add, POST /api/remove залишено для динамічної взаємодії jQuery без перезавантаження (лістинг 6.5).")
    code(doc, extract("lab-06/public/index.php", [(51, 93), (95, 108)]), caption="Лістинг 6.5 – Маршрути GET / і GET /form із рендерингом Twig та серверною фільтрацією")

    para(doc, "У lab-06/public/js/app.js обробник готовності документа більше не виконує GET /api/notes: картки вже присутні в HTML, тому виводиться лише повідомлення «[init] Twig SSR: відрендерено карток N» і перераховується лічильник. Клік по пункту фільтра «Показати» тепер переходить на серверний URL /?filter=..., де Twig рендерить лише потрібні замітки. Делегування кліку за [app-act=\"remove-element\"] надсилає FormData id у POST /api/remove, обробник форми #noteForm — FormData у POST /api/add; відповіді Slim із JSON-командами add-element, remove-element, update-counter і show-toast виконуються функцією runCommands(), а fakeServerResponses() залишається лише резервом при недоступності мережі.")

    heading(doc, "5. Тестування SSR-рендерингу, кешу та API", level=2)
    para(doc, "Головна сторінка http://app.localhost.com/ відкривається з кодом 200 і повертає 9,5 КБ HTML, згенерованого Twig: у консолі DevTools немає запиту /api/notes, а контейнер #notesList одразу містить 6 карток n1–n6 з категоріями Робота, Навчання, Дім, Ідеї та підписом «© Зінченко Кирило Русланович, група КН01-25-М» у підвалі; активний пункт меню — «Головна» (рисунок 6.1).")
    figure(doc, "01_twig_index.png", "Рисунок 6.1 – Головна сторінка, відрендерена Twig (index.twig, base.twig, header, footer, note_card)")

    para(doc, "За адресою http://app.localhost.com/?filter=important сервер ще до відправлення відповіді виконує фільтрацію і Twig виводить лише 3 важливі замітки (n1, n3, n5) та лічильник «Показано важливі замітки: 3 із 3», а пункт випадаючого меню «Важливі» стає активним; аналогічно ?filter=ordinary повертає замітки n2, n4, n6 (рисунок 6.2).")
    figure(doc, "02_twig_filter_ssr.png", "Рисунок 6.2 – Серверна фільтрація ?filter=important: Twig виводить лише важливі замітки")

    para(doc, "Сторінка http://app.localhost.com/form рендериться шаблоном form.twig: містить форму #noteForm із полями title, text, category (4 категорії з NoteFileStorage::CATEGORIES, вибрано «Навчання») і прапорцем isImportant, активний пункт меню «Додати», підвал із ПІБ спільний із base.twig (рисунок 6.3).")
    figure(doc, "03_twig_form.png", "Рисунок 6.3 – Сторінка /form, відрендерена шаблоном form.twig")

    para(doc, "Перевірка curl.exe -s http://app.localhost.com/ підтвердила, що у вихідному HTML відповіді одразу присутні всі 6 карток (елементи з класом note-item і data-note-id від n1 до n6) та кнопки «Видалити», а не порожній контейнер. У каталозі lab-06/cache/ після перших запитів з'явилося 6 скомпільованих PHP-файлів Twig (два підкаталоги хешів, розміри 2 237–9 566 байт), які прискорюють наступні рендеринги; при зміні шаблонів каталог cache/ очищають (рисунок 6.4).")
    figure(doc, "04_view_source_and_cache.png", "Рисунок 6.4 – Вихідний HTML-код відповіді Twig (curl.exe) та скомпільований кеш lab-06/cache/", width_cm=15.5)

    para(doc, "Динамічна взаємодія через API продовжує працювати: POST /api/add із FormData додає замітку n7 (HTTP 201, команди add-element / update-counter / show-toast) і після повторного GET / одразу з'являється в SSR-виводі Twig; POST /api/remove видаляє її (HTTP 200) і картка зникає з HTML. Валідація порожніх полів повертає HTTP 422, видалення неіснуючої замітки — HTTP 404, запити /storage/notes.json, /templates/index.twig і /cache/ захищені (404). Структура lab-06/templates, composer.json із twig/twig і php-di/php-di, результат composer dump-autoload та git log із тегом lab-06 наведено на рисунку 6.5.")
    figure(doc, "05_terminal_composer_git.png", "Рисунок 6.5 – Структура lab-06, Composer (Twig, PHP-DI, dump-autoload) і git log із тегом lab-06", width_cm=15.5)

    heading(doc, "ВИСНОВОК")
    para(doc, "У лабораторній роботі № 6 шаблонізатор Symfony Twig 3.31.1 і контейнер PHP-DI 7.1.1 інтегровано з back-end частиною додатку «Записник» на Slim Framework 4. Сторінку розбито на функціональні Twig-шаблони base.twig, partials/header.twig, partials/footer.twig, partials/note_card.twig, index.twig і form.twig із наслідуванням, підключенням частин, циклом і розгалуженнями, завдяки чому View-частина MVC відокремлена від контролера. Сервіс 'twig' із FilesystemLoader і Environment (cache => ROOT_DIR . '/cache/', auto_reload) та сервіси NoteFileStorage і NotesApiController зареєстровано у DI\\Container і підключено до Slim через AppFactory::setContainer(). Серверний рендеринг підтверджено кодом 200 і готовими картками у вихідному HTML, серверною фільтрацією ?filter=important|ordinary, появою 6 скомпільованих шаблонів у lab-06/cache/ та працездатністю POST /api/add і POST /api/remove для динамічного оновлення сторінки без перезавантаження.")

    page_number_footer(new_sec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
