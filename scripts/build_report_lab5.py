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
OUT = ROOT / "reports" / "Лабораторна_робота_5_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab5"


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
        8: "Лабораторна робота № 5",
        9: "Розробка простого веб додатку на основі Slim Framework",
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
    if filename.startswith("01_"):
        width_cm *= 1.12
        width_cm = min(width_cm, 15.0)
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
        "1. Підготовка проєкту та встановлення Slim 4 через Composer",
        "2. Структура lab-05 і захист системних каталогів",
        "3. Єдина точка входу та маршрути API",
        "4. Інтеграція jQuery front-end із реальним API",
        "5. Тестування роботи додатку та перевірка захисту",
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
    para(doc, "Ознайомитися з мікрофреймворком Slim Framework 4 для PHP 8.2, навчитися встановлювати його через Composer і налаштовувати PSR-4 автозавантаження, а також розробити простий веб-додаток «Записник» за архітектурою REST/command: єдина публічна точка входу public/index.php, захищені системні каталоги, JSON-сховище, маршрути GET /api/notes, POST /api/add, POST /api/remove та інтеграція з інтерфейсом користувача на Bootstrap 5.3 і jQuery 3.7.1.")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "Створити каталог lab-05 з єдиною публічною директорією public (index.php, .htaccess, статичні файли index.html, form.html, css/, js/ з лабораторної роботи № 3), системними каталогами src (PSR-4, App\\Storage\\NoteFileStorage, App\\Controller\\NotesApiController) і storage (notes.json та .htaccess із забороною доступу). Встановити через Composer пакети slim/slim 4.x і slim/psr7, налаштувати PSR-4 «App\\» → «src/», виконати composer dump-autoload. Налаштувати DocumentRoot віртуального хосту app.localhost.com на lab-05/public із AllowOverride All, перевірити конфігурацію httpd.exe -t і перезапустити Apache. Реалізувати маршрути GET / та GET /form для HTML-сторінок, GET /api/notes із фільтром ?filter=all|important|ordinary та заголовком Cache-Control: no-store, POST /api/add (FormData або JSON, валідація, JSON-команди add-element, update-counter, show-toast) і POST /api/remove (JSON-команди remove-element, update-counter, show-toast). Перевести front-end на реальні запити GET /api/notes, POST /api/add і POST /api/remove, залишивши fakeServerResponses лише як резерв на випадок збою мережі. Перевірити збереження та видалення заміток у storage/notes.json, доступність API і неможливість прямого доступу до системних каталогів, а також оформити звіт.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "У репозиторії web-systems-labs створено каталог lab-05. Для керування залежностями використано Composer 2.11.4, який запускається через PHP 8.2.12 локального XAMPP: C:\\xampp\\php\\php.exe .tools\\composer\\composer.phar. У lab-05/composer.json проголошено ім'я пакета kn01-25-m/web-systems-lab-05, вимогу php >=8.2, залежності slim/slim ^4.14 і slim/psr7 ^1.7 та PSR-4 автозавантаження простору імен App\\ із каталогу src/. Після команди composer install встановлено slim/slim 4.16.1, slim/psr7 1.8.2 і супутні пакети (nikic/fast-route, psr/container, psr/http-factory, psr/http-message, psr/http-server-handler, psr/http-server-middleware, psr/log, fig/http-message-util, ralouphie/getallheaders), а composer dump-autoload згенерував файл vendor/autoload.php із мапою класів App\\ (лістинг 5.1).")

    heading(doc, "1. Підготовка проєкту та встановлення Slim 4 через Composer", level=2)
    para(doc, "Файл lab-05/composer.json описує залежності та правило PSR-4, завдяки якому класи App\\Storage\\NoteFileStorage (файл src/Storage/NoteFileStorage.php) і App\\Controller\\NotesApiController (файл src/Controller/NotesApiController.php) автоматично знаходяться без ручних require.")
    code(doc, extract("lab-05/composer.json", [(1, 15)]), caption="Лістинг 5.1 – Файл composer.json із залежностями Slim 4 та PSR-4")

    heading(doc, "2. Структура lab-05 і захист системних каталогів", level=2)
    para(doc, "Каталог lab-05 містить: public/ — єдина директорія, доступна веб-серверу (index.php, .htaccess, index.html, form.html, css/bootstrap.min.css, css/style.css, js/app.js, js/jquery-3.7.1.min.js, js/bootstrap.bundle.min.js, скопійовані з lab-03/dist); src/ — PHP-класи (Storage/NoteFileStorage.php, Controller/NotesApiController.php); storage/ — файл notes.json із базовими замітками та .htaccess; vendor/ — залежності Composer (ігнорується Git). У C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf для віртуального хосту app.localhost.com змінено DocumentRoot і <Directory> на шлях lab-05\\public, AllowOverride All дозволяє дію .htaccess; після перевірки httpd.exe -t (Syntax OK) Apache перезапущено. У public/.htaccess правилами mod_rewrite усі запити до неіснуючих файлів і каталогів перенаправляються на index.php, а Options -Indexes вимикає лістинг каталогів. У storage/.htaccess директивою Require all denied заборонено прямий доступ до JSON-сховища (лістинг 5.2). Каталоги src/ і vendor/ розташовані поза DocumentRoot, тому веб-сервер їх не обслуговує взагалі.")
    htaccess = (ROOT / "lab-05/public/.htaccess").read_text(encoding="utf-8").rstrip("\n") + "\n\n# storage/.htaccess\n" + (ROOT / "lab-05/storage/.htaccess").read_text(encoding="utf-8").rstrip("\n")
    code(doc, htaccess, caption="Лістинг 5.2 – Файли .htaccess для public/ і storage/")

    heading(doc, "3. Єдина точка входу та маршрути API", level=2)
    para(doc, "Файл public/index.php визначає глобальну константу ROOT_DIR (dirname(__DIR__)) і підключає ROOT_DIR . '/vendor/autoload.php'. Далі створюється застосунок Slim через AppFactory::create(), додаються BodyParsingMiddleware (розбір FormData і JSON), RoutingMiddleware та ErrorMiddleware. Сховище NoteFileStorage(ROOT_DIR . '/storage/notes.json') передається в контролер NotesApiController через конструктор. Маршрути GET /, /form, /index.html, /form.html повертають HTML-сторінки інтерфейсу з Cache-Control: no-store; маршрути GET /api/notes, POST /api/add, POST /api/remove делегуються методам контролера; невідомі API-шляхи повертають JSON із кодом 404 (лістинг 5.3).")
    code(doc, extract("lab-05/public/index.php", [(19, 66), (78, 78)]), caption="Лістинг 5.3 – Єдина точка входу public/index.php (ROOT_DIR, middleware, маршрути)")

    para(doc, "Контролер NotesApiController визначає методи index(), add() і remove(). Метод index() приймає параметр ?filter=all|important|ordinary, звертається до сховища findByFilter() і повертає JSON із полями filter, count, total, notes; відповідь супроводжується заголовками Cache-Control: no-store, no-cache, must-revalidate та Pragma: no-cache. Метод extractData() приймає дані як із FormData (getParsedBody), так і з JSON-тіла запиту або query-параметрів. Метод add() перевіряє обов'язковість і довжину title (до 120 символів) і text (до 2000 символів), допустимість категорії та важливості, зберігає замітку й повертає HTTP 201 із масивом команд add-element (із повними даними замітки, включно з унікальним id), update-counter і show-toast; при помилці валідації — HTTP 422 із командою show-toast і полем errors. Метод remove() шукає замітку за id, видаляє її зі сховища та повертає HTTP 200 із командами remove-element (element = id), update-counter, show-toast, а для відсутньої замітки — HTTP 404 (лістинг 5.4).")
    code(doc, extract("lab-05/src/Controller/NotesApiController.php", [(25, 40), (83, 99), (117, 138), (190, 198)]), caption="Лістинг 5.4 – Фрагменти NotesApiController: index(), команди add(), remove() і формування JSON-відповіді")

    para(doc, "Клас NoteFileStorage відповідає за читання та запис файлу storage/notes.json. Він зберігає константи CATEGORIES (work — Робота, study — Навчання, home — Дім, ideas — Ідеї) і IMPORTANCE_LABELS (important — Важлива, ordinary — Звичайна). Метод all() сортує замітки за created_at (новіші перші), findByFilter() фільтрує за важливістю, find() шукає за id. Метод add() обчислює наступний унікальний id формату n<число> (n7 після n1–n6) і додає дату у форматі d.m.Y та мітку часу DATE_ATOM. Метод remove() виключає замітку з масиву й перезаписує файл. Запис виконується функцією json_encode з прапорцями JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES і блокуванням LOCK_EX; у файлі зберігаються масив notes і службовий об'єкт meta (updated_at, storage, notes_count). Базовий файл notes.json містить 6 заміток (n1–n6), що відповідають демонстраційним карткам лабораторної роботи № 3 (лістинг 5.5).")
    code(doc, extract("lab-05/src/Storage/NoteFileStorage.php", [(89, 129)]), caption="Лістинг 5.5 – Методи add() і remove() файлового JSON-сховища NoteFileStorage")

    heading(doc, "4. Інтеграція jQuery front-end із реальним API", level=2)
    para(doc, "Статичні картки заміток із lab-03/dist/index.html прибрано: контейнер #notesList тепер порожній і заповнюється з сервера. У public/js/app.js функція loadNotes(filter) виконує GET /api/notes?filter=... (cache: false) і методом renderNotes() будує картки Bootstrap із даних JSON (id, title, text, category_label, importance_label, date). Метод sendRequest(command, formData) формує POST-запит на /api/<command> із FormData (jQuery.ajax з processData: false, contentType: false), отримує JSON з масивом commands і передає його у runCommands(), яка виконує команди add-element, remove-element, update-counter, show-toast та refresh-page. Обробник кліку за [app-act=\"remove-element\"] читає app-rel (id замітки), створює FormData з полем id і викликає POST /api/remove; обробник форми #noteForm на сторінці form.html або form.html через маршрут /form збирає FormData з полями title, text, category, isImportant і викликає POST /api/add. Функція fakeServerResponses() з лабораторної роботи № 3 залишена лише у гілці error обробника $.ajax як резерв при недоступності мережі, про що свідчить консольне повідомлення (лістинг 5.6). Фільтр «Показати» (important/ordinary) тепер виконує запит до сервера з відповідним параметром ?filter=, а лічильник перераховується за видимими картками.")
    code(doc, extract("lab-05/public/js/app.js", [(179, 198), (214, 231)]), caption="Лістинг 5.6 – Фрагменти app.js: sendRequest() і loadNotes() із реальними запитами до Slim 4")

    heading(doc, "5. Тестування роботи додатку та перевірка захисту", level=2)
    para(doc, "Перевірка API виконана командою curl.exe -i http://app.localhost.com/api/notes. Сервер Apache 2.4.58 із PHP 8.2.12 повернув HTTP/1.1 200 OK, Content-Type: application/json; charset=utf-8, Cache-Control: no-store, no-cache, must-revalidate і JSON із полями filter = all, count = 6, total = 6 та масивом notes із шести заміток (рисунок 5.1). Запит ?filter=important повертає 3 важливі замітки, а ?filter=ordinary — 3 звичайні; невідоме значення фільтра трактується як all.")
    figure(doc, "01_slim_api_get.png", "Рисунок 5.1 – Відповідь GET http://app.localhost.com/api/notes (200 OK, JSON, Cache-Control: no-store)")

    para(doc, "У браузері головна сторінка http://app.localhost.com/ завантажується з Slim 4: у консолі DevTools видно GET /api/notes?filter=all із кодом 200 і повідомлення «Заміток із сервера: 6», після чого відображаються 6 карток заміток, побудованих із JSON. Натискання кнопки «Видалити» на картці n6 надсилає POST /api/remove (FormData id=n6), отримує команди remove-element, update-counter, show-toast; картка зникає, лічильник показує 5, з'являється червоний toast «Замітку #n6 видалено». Повідомлення «fakeServerResponses не викликалася» підтверджує роботу з реальним сервером (рисунок 5.2). Видалення відразу відобразилося у lab-05/storage/notes.json — після запиту там залишилося 5 заміток (n1–n5).")
    figure(doc, "02_frontend_loaded_from_slim.png", "Рисунок 5.2 – Головна сторінка «Записника»: реальні GET /api/notes і POST /api/remove у консолі")

    para(doc, "На сторінці form.html (маршрут /form) заповнено форму «Нова замітка»: назва «Замітка з лабораторної № 5», текст «Збережено на сервері Slim 4 у storage/notes.json», категорія «Робота», позначено «Важлива замітка». Після натискання «Додати» браузер надіслав POST /api/add із FormData, Slim повернув HTTP 201 і команди add-element, update-counter, show-toast; у консолі зафіксовано відповідь із id n6, а на сторінці з'явився зелений toast про успішне додавання (рисунок 5.3). У файлі lab-05/storage/notes.json після цього міститься 6 заміток, остання з яких має id n6, дату 17.12.2026 та важливість important.")
    figure(doc, "03_add_note_real_backend.png", "Рисунок 5.3 – Додавання замітки через form.html: POST /api/add і відповідь Slim 4 із командами")

    para(doc, "Після перезавантаження головної сторінки клавішею F5 замітка «Замітка з лабораторної № 5» відображається першою карткою з датою 17.12.2026 та категорією «Робота»: дані прочитані з файлу storage/notes.json через GET /api/notes, що підтверджує реальне збереження на сервері, а не в localStorage браузера (рисунок 5.4).")
    figure(doc, "04_storage_json_updated.png", "Рисунок 5.4 – Головна сторінка після F5: збережена на сервері замітка в списку")

    para(doc, "Окремо перевірено захист системних каталогів: запити GET /storage/notes.json, GET /../storage/notes.json, GET /src/Storage/NoteFileStorage.php і GET /vendor/autoload.php повертають 404 (файли поза DocumentRoot, а для storage додатково діє Require all denied), тоді як невідомий маршрут /api/unknown повертає JSON 404 із полем errors. Також перевірено валідацію: POST /api/add із порожніми title і text повертає HTTP 422 і команду show-toast із текстом «Введіть назву замітки.», а POST /api/remove із неіснуючим id — HTTP 404 і toast «Замітку #nope не знайдено». Структура lab-05, вміст composer.json, результат composer dump-autoload та історія комітів із тегом lab-05 показані на рисунку 5.5.")
    figure(doc, "05_terminal_composer_git.png", "Рисунок 5.5 – Структура lab-05, Composer (slim/slim, slim/psr7, dump-autoload) і git log із тегом lab-05", width_cm=15.5)

    heading(doc, "ВИСНОВОК")
    para(doc, "У лабораторній роботі № 5 розроблено back-end частину веб-додатку «Записник» на Slim Framework 4 (slim/slim 4.16.1, slim/psr7 1.8.2) із PSR-4 автозавантаженням простору імен App\\, єдиною публічною точкою входу public/index.php та захищеними каталогами src/, storage/ і vendor/ поза DocumentRoot. Реалізовано REST/command API: GET /api/notes із фільтрацією та Cache-Control: no-store, POST /api/add із підтримкою FormData і JSON, валідацією та командами add-element / update-counter / show-toast, POST /api/remove із командами remove-element / update-counter / show-toast; дані зберігаються у storage/notes.json класом NoteFileStorage. Front-end на Bootstrap 5.3 і jQuery 3.7.1 інтегровано з реальним API, а fakeServerResponses залишено лише як резерв на випадок збою мережі. Тестування в терміналі, браузері та HTTP-запити підтвердили коректне завантаження, додавання, видалення й збереження заміток на сервері та недоступність системних файлів через веб-сервер.")

    page_number_footer(new_sec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
