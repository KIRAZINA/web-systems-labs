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
OUT = ROOT / "reports" / "Лабораторна_робота_7_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab7"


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
        8: "Лабораторна робота № 7",
        9: "Використання Laravel Eloquent ORM",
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
        "1. Встановлення illuminate/database та підготовка проєкту lab-07",
        "2. База даних MySQL notes_app і таблиця notes",
        "3. Eloquent-модель App\\Models\\Note та конфігурація підключення",
        "4. Ініціалізація Capsule\\Manager і переведення CRUD на Eloquent",
        "5. Тестування роботи додатку з MySQL",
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
    para(doc, "Побудувати модель Laravel Eloquent ORM (пакет illuminate/database) для додатку «Записник», налаштувати збереження заміток у базі даних MySQL та додати операції над цією моделлю (створення, читання, фільтрація, видалення) до back-end частини на Slim Framework 4, Twig і PHP-DI.")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "Скопіювати проєкт lab-06 у каталог lab-07, встановити через Composer пакет illuminate/database та виконати composer dump-autoload. Створити SQL-файл database/schema.sql, який створює базу даних notes_app (utf8mb4_unicode_ci) і таблицю notes зі стовпцями id (INT UNSIGNED AUTO_INCREMENT PRIMARY KEY), title (VARCHAR(120)), text (TEXT), category (VARCHAR(32), за замовчуванням study), importance (ENUM ordinary/important, за замовчуванням ordinary), created_at і updated_at (TIMESTAMP з CURRENT_TIMESTAMP та ON UPDATE), та заповнити її 6 початковими замітками; виконати файл у MySQL. Створити конфігурацію config/database.php, Eloquent-модель App\\Models\\Note із $table = 'notes', $fillable, константами CATEGORIES, IMPORTANCE_LABELS та методом toFrontendArray(), ініціалізувати Capsule\\Manager (addConnection, setAsGlobal, bootEloquent) у public/index.php, перевести всі операції маршрутів GET /, GET /api/notes, POST /api/add, POST /api/remove і додаткового POST /api/toggle-importance на модель Note (Note::query(), orderByDesc, where, Note::create(), Note::find()->delete()) без звернення до storage/notes.json, перевірити роботу в браузері, через curl.exe та MySQL CLI та оформити звіт.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "У репозиторії web-systems-labs створено каталог lab-07 шляхом копіювання lab-06 без vendor/ і скомпільованих файлів cache/. У C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf для віртуального хосту app.localhost.com змінено DocumentRoot і <Directory> на lab-07\\public, перевірено конфігурацію httpd.exe -t (Syntax OK) і перезапущено Apache. Служба MySQL (MariaDB 10.4.32 XAMPP, порт 3306) уже запущена.")

    heading(doc, "1. Встановлення illuminate/database та підготовка проєкту lab-07", level=2)
    para(doc, "Пакет встановлено командою composer require illuminate/database через локальний Composer 2.11.4 і PHP 8.2.12. Для платформи PHP 8.2 обрано гілку 12.x: illuminate/database v12.77.0 разом із залежностями illuminate/collections, illuminate/container, illuminate/contracts, illuminate/macroable, illuminate/reflection, illuminate/support v12.77.0, nesbot/carbon 3.15.2, brick/math 0.14.8, doctrine/inflector 2.1.1, voku/portable-ascii 2.1.1, symfony/translation 7.4.27, symfony/clock 7.4.21, php-di/php-di 7.1.1, twig/twig v3.31.1, slim/slim 4.16.1 тощо. Файл lab-07/composer.json після встановлення та dump-autoload (лістинг 7.1).")
    code(doc, extract("lab-07/composer.json", [(1, 20)]), caption="Лістинг 7.1 – Файл composer.json із залежністю illuminate/database")

    heading(doc, "2. База даних MySQL notes_app і таблиця notes", level=2)
    para(doc, "Схему бази даних описано в lab-07/database/schema.sql: створюється база notes_app у кодуванні utf8mb4 із порівнянням utf8mb4_unicode_ci, таблиця notes на рушії InnoDB зі стовпцями id, title, text, category, importance (ENUM 'ordinary'/'important'), created_at і updated_at, індексами idx_notes_importance та idx_notes_created_at і шістьма початковими замітками (work/important, study/ordinary, home/important, ideas/ordinary, home/important, ideas/ordinary) з фіксованими датами 2026-12-10 – 2026-12-14. Файл виконано через mysql.exe -u root --default-character-set=utf8mb4; після виконання SELECT id, title, category, importance, created_at, updated_at FROM notes повертає 6 рядків (лістинг 7.2).")
    code(doc, extract("lab-07/database/schema.sql", [(1, 29)]), caption="Лістинг 7.2 – SQL-файл lab-07/database/schema.sql (БД notes_app і таблиця notes)")

    heading(doc, "3. Eloquent-модель App\\Models\\Note та конфігурація підключення", level=2)
    para(doc, "Параметри підключення винесено в lab-07/config/database.php: масив із драйвером mysql, хостом 127.0.0.1, портом 3306, базою notes_app, користувачем root, порожнім паролем, кодуванням utf8mb4, порівнянням utf8mb4_unicode_ci та порожнім префіксом таблиць (лістинг 7.3). Модель App\\Models\\Note (lab-07/src/Models/Note.php) наслідує Illuminate\\Database\\Eloquent\\Model, задає protected $table = 'notes' і protected $fillable = ['title', 'text', 'category', 'importance']; константи CATEGORIES (work — Робота, study — Навчання, home — Дім, ideas — Ідеї) та IMPORTANCE_LABELS (important — Важлива, ordinary — Звичайна) використовуються у Twig-шаблоні форми. Оскільки в таблиці є стовпці created_at і updated_at (TIMESTAMP із CURRENT_TIMESTAMP), Eloquent автоматично заповнює їх під час створення й оновлення рядка, тому константи CREATED_AT і UPDATED_AT не вимикаються. Статичний метод toFrontendArray() перетворює рядок моделі на масив із полями id, title, text, category, category_label, importance, importance_label, date (d.m.Y з created_at) і created_at (лістинг 7.4).")
    code(doc, extract("lab-07/config/database.php", [(9, 19)]), caption="Лістинг 7.3 – Конфігурація підключення до MySQL lab-07/config/database.php")
    code(doc, extract("lab-07/src/Models/Note.php", [(13, 29), (35, 55)]), caption="Лістинг 7.4 – Eloquent-модель App\\Models\\Note: таблиця, fillable і toFrontendArray()")

    heading(doc, "4. Ініціалізація Capsule\\Manager і переведення CRUD на Eloquent", level=2)
    para(doc, "У lab-07/public/index.php після autoload і перед створенням застосунку Slim 4 виконується ініціалізація Eloquent ORM: конфігурація підключається з config/database.php, створюється $capsule = new Capsule() (Illuminate\\Database\\Capsule\\Manager), далі addConnection($dbConfig), setAsGlobal() і bootEloquent(). Контейнер PHP-DI реєструє сервіси 'twig' і NotesApiController (без NoteFileStorage, оскільки JSON-сховище більше не використовується). Маршрут GET / формує запит Note::query()->orderByDesc('created_at')->orderByDesc('id'); для ?filter=important|ordinary додає where('importance', $filter), виконує get(), перетворює моделі на масиви toFrontendArray() і рендерить index.twig, а Note::query()->count() дає загальну кількість заміток (лістинг 7.5).")
    code(doc, extract("lab-07/public/index.php", [(24, 29), (54, 82), (99, 103)]), caption="Лістинг 7.5 – Ініціалізація Capsule\\Manager та маршрут GET / із запитом Eloquent")

    para(doc, "Контролер NotesApiController (lab-07/src/Controller/NotesApiController.php) виконує всі операції виключно через модель Note: метод index() — Note::query()->orderByDesc('created_at')->orderByDesc('id') з умовою where('importance', $filter) та Note::query()->count(); метод add() — валідацію і Note::create([...]) з поверненням $note->fresh()->toArray() (числовий id з AUTO_INCREMENT MySQL); метод remove() — перевірку ctype_digit($id), Note::find((int) $id) і $note->delete(); додатковий метод toggleImportance() — зміну $note->importance і $note->save() із командою update-element. Відповіді POST збережено у форматі JSON-команд add-element, remove-element, update-element, update-counter, show-toast (лістинг 7.6). У template/partials/note_card.twig кнопку «Редагувати» замінено на «Важливість» (app-act=\"toggle-importance\"), а в public/js/app.js додано обробник команди update-element і кліку за [app-act=\"toggle-importance\"]; формат числового id у data-note-id та app-rel використовується без змін.")
    code(doc, extract("lab-07/src/Controller/NotesApiController.php", [(20, 39), (82, 98), (116, 129)]), caption="Лістинг 7.6 – NotesApiController: index(), add() і remove() на базі Eloquent")

    heading(doc, "5. Тестування роботи додатку з MySQL", level=2)
    para(doc, "Головна сторінка http://app.localhost.com/ повертає код 200 і рендерить 6 карток заміток (числові id 1–6) через Twig із таблиці notes бази notes_app: hero-панель повідомляє, що картки сформовано через Laravel Eloquent ORM, у підвалі — «© Зінченко Кирило Русланович, група КН01-25-М», у консолі — «Twig SSR: відрендерено карток 6 (filter=all)» (рисунок 7.1).")
    figure(doc, "01_eloquent_index.png", "Рисунок 7.1 – Головна сторінка з картками заміток із MySQL через Laravel Eloquent ORM")

    para(doc, "На сторінці /form заповнено форму «Нова замітка» (назва «Замітка з лабораторної № 7», текст «Збережено в MySQL через Eloquent ORM», категорія «Робота», позначено «Важлива замітка») і натиснуто «Додати». Браузер надіслав POST /api/add (FormData), Slim виконав Note::create([...]) → INSERT INTO notes, MySQL присвоїв новий id = 7, а відповідь 201 Created із командами add-element / update-counter / show-toast показала зелений toast «Замітку «Замітка з лабораторної № 7» додано (id 7)» (рисунок 7.2).")
    figure(doc, "02_add_and_persist.png", "Рисунок 7.2 – Додавання замітки: POST /api/add створює рядок у MySQL із числовим id = 7")

    para(doc, "Після перезавантаження головної сторінки (F5) нова замітка відображається першою карткою з датою 17.12.2026 і категорією «Робота», лічильник показує 7 заміток. Запит http://app.localhost.com/?filter=important виконує Eloquent-запит із умовою WHERE importance = 'important' і рендерить 4 важливі замітки (id 7, 1, 3, 5); ?filter=ordinary повертає 3 звичайні (id 2, 4, 6). Результат серверної фільтрації наведено на рисунку 7.3.")
    figure(doc, "03b_filter_important_eloquent.png", "Рисунок 7.3 – Серверна фільтрація ?filter=important через Eloquent WHERE importance = 'important'")

    para(doc, "Вивід MySQL CLI (mysql -u root notes_app -e \"SELECT id, title, text, category, importance, created_at, updated_at FROM notes ORDER BY created_at DESC\") після додавання показує 7 рядків: новий рядок id = 7 з полями work/important, created_at = updated_at = 2026-12-17 01:18:11 (заповнені автоматично) і шість початкових рядків (рисунок 7.5). Динамічне видалення POST /api/remove (Note::find((int)$id)->delete()) видаляє рядок, після чого в таблиці знову 6 заміток; POST /api/toggle-importance змінює importance у MySQL (important → ordinary), валідація порожніх полів повертає 422, видалення неіснуючого id — 404, а запити до /config/database.php, /database/schema.sql, /templates/index.twig, /cache/ — 404.")
    figure(doc, "04_phpmyadmin_or_mysql.png", "Рисунок 7.4 – Результат запиту SELECT до таблиці notes_app.notes у MySQL CLI", width_cm=15.5)

    para(doc, "Структура lab-07 (config/database.php, database/schema.sql, src/Models/Note.php, src/Controller/NotesApiController.php, public/index.php), вміст composer.json із illuminate/database ^12.77, результат composer dump-autoload і git log із тегом lab-07 наведено на рисунку 7.6.")
    figure(doc, "05_terminal_composer_git.png", "Рисунок 7.5 – Структура lab-07, Composer (illuminate/database) і git log із тегом lab-07", width_cm=15.5)

    heading(doc, "ВИСНОВОК")
    para(doc, "У лабораторній роботі № 7 для додатку «Записник» (Slim 4 + Twig + PHP-DI) впроваджено Laravel Eloquent ORM (illuminate/database v12.77.0) та базу даних MySQL notes_app. Створено SQL-схему з таблицею notes (id AUTO_INCREMENT, title, text, category, ENUM importance, автоматичні TIMESTAMP created_at/updated_at), Eloquent-модель App\\Models\\Note із $table, $fillable і toFrontendArray(), ініціалізовано Capsule\\Manager (addConnection, setAsGlobal, bootEloquent). Усі операції — рендеринг головної сторінки та фільтрація ?filter через Twig, JSON API GET /api/notes, POST /api/add, POST /api/remove і POST /api/toggle-importance — виконуються виключно через модель Note (Note::query(), where(), orderByDesc(), Note::create(), Note::find()->delete(), save()). Тестування підтвердило збереження нової замітки в MySQL із числовим id, коректне відображення після перезавантаження, серверну фільтрацію через WHERE importance, автоматичне заповнення created_at і updated_at, видалення рядків та роботу динамічних команд jQuery, що завершує формування повнофункціонального додатку на основі всіх попередніх лабораторних робіт.")

    page_number_footer(new_sec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
