from pathlib import Path
import copy

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "Тітульний аркуш_2023.docx"
OUT = ROOT / "reports" / "Лабораторна_робота_1_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab1"


def set_run_font(run, name="Times New Roman", size=None, bold=None, color=None, italic=None):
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
        run.font.color.rgb = RGBColor(*color)


def set_para_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=0.0, before=0, after=0, line=1.5, keep=False):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Inches(first_line)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if keep:
        pf.keep_with_next = True


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, color="D9E2EC", sz="4"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), sz)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_table_indent(table, width_cm=16.4):
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(int(width_cm / 2.54 * 1440)))
    tbl_w.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def clear_paragraph_content(p):
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)


def write_paragraph(p, text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=0.0, before=0, after=0, line=1.0, name="Times New Roman"):
    clear_paragraph_content(p)
    set_para_format(p, align=align, first_line=first_line, before=before, after=after, line=line)
    run = p.add_run(text)
    set_run_font(run, name=name, size=size, bold=bold)
    return p


def update_title_page(doc, template):
    src = template.paragraphs
    dst = doc.paragraphs
    # The template's revision line is typographically split into runs; replace
    # the whole paragraph so both instances of the old 2023 year disappear.
    for idx in (16, 21):
        p = dst[idx]
        clear_paragraph_content(p)
        run = p.add_run(" «___»   __________2026" if idx == 16 else " «___»   _________2026")
        set_run_font(run, "Times New Roman", 14)
    mapping = {
        8: "Лабораторна робота № 1",
        9: "Інструменти для розробки проекту web-додатку. Створення нового проекту. Використання та налаштування XAMPP",
        10: "з дисципліни: «Програмування та підтримка web-систем»",
        11: "",
        12: "",
        13: "",
        19: "студент гр. КН01-25-М",
        20: "Зінченко Кирило Русланович",
        26: "2026 р.",
    }
    for idx, text in mapping.items():
        p = dst[idx]
        old_rpr = None
        for r in p.runs:
            if r._r.rPr is not None:
                old_rpr = copy.deepcopy(r._r.rPr)
                break
        clear_paragraph_content(p)
        run = p.add_run(text)
        if old_rpr is not None:
            run._r.insert(0, old_rpr)
        run.font.name = run.font.name or "Times New Roman"
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), "Times New Roman")
        if idx == 16:
            rfonts.set(qn("w:cs"), "Times New Roman")
        if idx == 8:
            run.font.size = Pt(30)
        if idx == 9:
            run.font.size = Pt(17)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
        if idx == 10:
            run.font.size = Pt(15)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
        if idx < len(p.runs) and idx in (11, 12, 13):
            run.font.size = Pt(14)
            p.paragraph_format.line_spacing = 1.0
        if idx == 19:
            run.font.size = Pt(14)
        if idx == 20:
            run.font.size = Pt(14)
            p.paragraph_format.left_indent = p.paragraph_format.left_indent or Pt(262)
        if idx == 21:
            run.font.size = Pt(14)


def add_page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    set_para_format(p, WD_ALIGN_PARAGRAPH.LEFT, before=12 if level == 1 else 8, after=6 if level == 1 else 4, line=1.5, keep=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14, bold=True)
    return p


def add_para(doc, text, first_line=0.5, after=0, bold_prefix=None):
    p = doc.add_paragraph()
    set_para_format(p, WD_ALIGN_PARAGRAPH.LEFT, first_line=first_line, after=after, line=1.5)
    p.paragraph_format.widow_control = False
    if bold_prefix and text.startswith(bold_prefix):
        r1 = p.add_run(bold_prefix)
        set_run_font(r1, "Times New Roman", 14, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_run_font(r2, "Times New Roman", 14)
    else:
        r = p.add_run(text)
        set_run_font(r, "Times New Roman", 14)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph()
    set_para_format(p, WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=0.0, after=0, line=1.5)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.2)
    r = p.add_run("– " + text)
    set_run_font(r, "Times New Roman", 14)
    return p


def add_code(doc, code, caption=None):
    # Keep all lines within the A4 body width (16.5 cm) with 10 pt Consolas.
    if caption:
        p = doc.add_paragraph()
        set_para_format(p, WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2, line=1.0, keep=True)
        r = p.add_run(caption)
        set_run_font(r, "Times New Roman", 11, bold=True, italic=True, color=(71, 85, 105))
    table = doc.add_table(rows=1, cols=1)
    table.alignment = 1
    set_table_indent(table)
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F9FC")
    set_cell_border(cell, "B8C4D4", "6")
    # One Word paragraph per source line: explicit line breaks are avoided because
    # some viewers flatten runs containing w:br back into a single display line.
    lines = code.rstrip("\n").splitlines()
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        set_para_format(p, WD_ALIGN_PARAGRAPH.LEFT, line=1.0, before=0, after=0)
        text = line if line else " "
        if len(text) > 96:
            pieces = []
            remaining = text
            while len(remaining) > 96:
                cut = remaining.rfind(" ", 0, 96)
                if cut < 40:
                    cut = 96
                pieces.append(remaining[:cut].rstrip())
                remaining = remaining[cut:].lstrip()
            pieces.append(remaining)
            for j, piece in enumerate(pieces):
                r = p.add_run(piece if piece else " ")
                set_run_font(r, "Consolas", 8)
                if j < len(pieces) - 1:
                    r.add_break()
        else:
            r = p.add_run(text)
            set_run_font(r, "Consolas", 10)
    spacer = doc.add_paragraph()
    set_para_format(spacer, after=0, line=1.0)
    spacer.paragraph_format.space_after = Pt(2)
    return table


def add_figure(doc, filename, caption, width_cm=16.0):
    p = doc.add_paragraph()
    set_para_format(p, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, line=1.0, keep=True)
    p.add_run().add_picture(str(SHOTS / filename), width=Cm(width_cm))
    c = doc.add_paragraph()
    set_para_format(c, WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.15)
    r = c.add_run(caption)
    set_run_font(r, "Times New Roman", 12)


def set_style_font(style, name="Times New Roman", size=14):
    style.font.name = name
    style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def add_page_number_footer(doc):
    section = doc.sections[-1]
    section.footer.is_linked_to_previous = False
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)
    set_run_font(run, "Times New Roman", 12)


def add_toc(doc):
    p = doc.add_paragraph()
    set_para_format(p, WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.5)
    r = p.add_run("ЗМІСТ")
    set_run_font(r, "Times New Roman", 14, bold=True)

    entries = [
        "МЕТА РОБОТИ",
        "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ",
        "ХІД РОБОТИ",
        "1. Перевірка та підготовка інструментів розробки",
        "2. Створення структури проєкту та робота з Git/GitHub",
        "3. Запуск локального сервера XAMPP та перевірка phpMyAdmin",
        "4. Налаштування віртуального хосту app.localhost.com",
        "5. Розробка тестової сторінки index.php та перевірка роботи",
        "ВИСНОВОК",
        "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ",
    ]
    for entry in entries:
        q = doc.add_paragraph()
        set_para_format(q, WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
        rr = q.add_run(entry)
        set_run_font(rr, "Times New Roman", 13)

    pq = doc.add_paragraph()
    set_para_format(pq, WD_ALIGN_PARAGRAPH.LEFT, before=10, line=1.2)
    rq = pq.add_run("Позначення: Рисунок 1.1–1.7 — рис. 1–7 цього звіту; Листинг 1.1–1.6 — лістинги конфігурації та коду.")
    set_run_font(rq, "Times New Roman", 11, italic=True, color=(71, 85, 105))


def main():
    template = Document(TEMPLATE)
    doc = Document(TEMPLATE)

    # Base page setup: А4, поля 2,5 см / 2 / 1,5 / 2
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.footer_distance = Cm(1.0)

    normal = doc.styles["Normal"]
    set_style_font(normal, "Times New Roman", 14)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)

    update_title_page(doc, template)

    # Compact the title page so the year and all requisites remain on page 1
    for idx in (3, 4, 5, 6, 10, 11, 12, 13, 17, 22, 23, 24, 25):
        if idx < len(doc.paragraphs):
            pf = doc.paragraphs[idx].paragraph_format
            pf.line_spacing = 1.0
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
    for idx in (0, 1, 2, 8, 14, 15, 16, 18, 19, 20, 21, 26):
        if idx < len(doc.paragraphs):
            doc.paragraphs[idx].paragraph_format.line_spacing = 1.0
    for idx in (8, 9):
        if idx < len(doc.paragraphs):
            doc.paragraphs[idx].paragraph_format.space_before = Pt(8)
            doc.paragraphs[idx].paragraph_format.space_after = Pt(2)

    # Second section gets page numbers and a separate footer
    new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    new_sec.page_width = Cm(21.0)
    new_sec.page_height = Cm(29.7)
    new_sec.left_margin = Cm(3.0)
    new_sec.right_margin = Cm(1.5)
    new_sec.top_margin = Cm(2.0)
    new_sec.bottom_margin = Cm(2.0)
    new_sec.footer_distance = Cm(1.0)

    add_toc(doc)

    add_heading(doc, "МЕТА РОБОТИ")
    add_para(doc, "Опанувати базові інструменти розробки веб-додатків, систему контролю версій Git із віддаленим репозиторієм GitHub та локальний веб-серверний стек XAMPP (Apache, PHP, MySQL/MariaDB); набути практичних навичок створення тестового веб-проєкту, роботи з історією змін, налаштування віртуального хосту та перевірки відображення веб-сторінки в браузері.")

    add_heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    add_para(doc, "Повторити дії, описані в методичних вказівках, щодо інсталяції та налаштування інструментів, необхідних для розробки веб-додатків; створити тестовий проєкт із розділенням вихідних і готових для сервера файлів; продемонструвати роботу з Git та публікацію в GitHub; налаштувати XAMPP і віртуальний хост; для перевірки роботи локального сервера відобразити веб-сторінку, на якій показано ім’я студента та шифр групи.")

    add_heading(doc, "ХІД РОБОТИ")
    add_para(doc, "Робота виконана в операційній системі Windows 10/11 (64-біт) у кореневій директорії репозиторію web-systems-labs. Команди виконувалися в Windows PowerShell; для зняття браузерних скриншотів використано headless Microsoft Edge/Chromium, для підготовки звіту — Python і python-docx.")

    add_heading(doc, "1. Перевірка та підготовка інструментів розробки", level=2)
    add_para(doc, "Перевірено версії інструментів, які формують базове середовище розробки: PHP із комплекту XAMPP (версія 8.2.12), Node.js (v24.14.1), npm (11.11.0), Composer (2.11.4) та Git (2.56.0.windows.2). Для Composer використано локальний CLI-файл composer.phar, запущений через C:\\xampp\\php\\php.exe; каталог .tools виключено з репозиторію через .gitignore. Перевірка версій наведена на рисунку 1.1.")
    add_figure(doc, "01_tools_versions.png", "Рисунок 1.1 – Перевірка версій встановлених інструментів розробки", width_cm=16)

    add_heading(doc, "2. Створення структури проєкту та робота з Git/GitHub", level=2)
    add_para(doc, "У корені створено репозиторій із гілкою main і віддаленим origin https://github.com/KIRAZINA/web-systems-labs.git. Розроблено структуру каталогів: lab-01/src для вихідних файлів, lab-01/dist для готових файлів, які обслуговує веб-сервер, reports для звіту та reports/screenshots_lab1 для сирих скриншотів. Створено .gitignore, що виключає службові та локальні каталоги (nbproject/, vendor/, node_modules/, .DS_Store, reports/screenshots_lab1/, .tools/), а також навчальні шаблони.")
    add_para(doc, "Демонстрацію роботи з Git виконано у кілька етапів: створено початковий коміт із тестовим виразом <?php echo 'hello world';, наступним комітом додано виведення ПІБ студента та шифру групи, після чого виконано git revert (відкат змін до hello world) і повторне застосування змін комітом Reapply. Структура проєкту та вміст .gitignore показані на рисунку 1.2. Історія комітів, зміни файлу, відкат і публікація в GitHub — на рисунку 1.3.")
    add_code(doc, """.gitignore
nbproject/
vendor/
node_modules/
.DS_Store
reports/screenshots_lab1/
.tools/
__pycache__/
*.pyc
Методичка/
Тітульний аркуш_2023.docx""", caption="Листинг 1.1 – Вміст файлу .gitignore")

    add_code(doc, """<?php

echo 'Зінченко Кирило Русланович, група КН01-25-М';""", caption="Листинг 1.2 – Вихідний тестовий скрипт lab-01/src/index.php")

    add_figure(doc, "02_project_structure.png", "Рисунок 1.2 – Структура проєкту lab-01, файл .gitignore та чисте робоче дерево Git", width_cm=15.5)
    add_figure(doc, "03_git_history.png", "Рисунок 1.3 – Історія комітів, відкат змін і публікація гілки main з тегом lab-01 у GitHub", width_cm=15.5)

    add_para(doc, "Фінальний коміт лабораторної роботи: fd9cf1c — «feat(lab-01): setup project structure, virtual host config and student info page». Створено тег lab-01, виконано команду git push -u origin main --tags; гілка main і тег lab-01 підтверджені у віддаленому репозиторії KIRAZINA/web-systems-labs.")

    add_heading(doc, "3. Запуск локального сервера XAMPP та перевірка phpMyAdmin", level=2)
    add_para(doc, "Знайдено встановлений XAMPP у каталозі C:\\xampp. Запущено сервіси Apache (httpd.exe) і MySQL/MariaDB (mysqld.exe) з відповідними конфігураціями; перевірено прослуховування порту TCP/80 (Apache) та TCP/3306 (MySQL). Стартова сторінка XAMPP на http://localhost/dashboard/ відповідає кодом HTTP 200 і містить напис Welcome to XAMPP for Windows 8.2.12. Перевірку виконано також із браузера, зокрема headless-браузера.")
    add_figure(doc, "04_xampp_dashboard.png", "Рисунок 1.4 – Стартова сторінка XAMPP у браузері", width_cm=15.5)

    add_para(doc, "Після запуску MySQL веб-клієнт phpMyAdmin доступний за адресою http://localhost/phpmyadmin/ (HTTP 200). Сторінка відображає сервер MariaDB 10.4.32, версію PHP 8.2.12 та список баз даних, що підтверджує коректну роботу локального стеку.")
    add_figure(doc, "05_phpmyadmin.png", "Рисунок 1.5 – Веб-інтерфейс phpMyAdmin", width_cm=15.5)

    add_heading(doc, "4. Налаштування віртуального хосту app.localhost.com", level=2)
    add_para(doc, "Перед редагуванням створено резервну копію C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf.bak. У файл httpd-vhosts.conf додано віртуальний хост app.localhost.com із DocumentRoot, що вказує на абсолютний шлях до папки lab-01\\dist поточного проєкту; для коректної роботи стартової сторінки також залишено хост за замовчуванням localhost із каталогом C:\\xampp\\htdocs. Конфігурацію перевірено командою httpd.exe -t (Syntax OK) і перезапущено Apache.")
    add_code(doc, """<VirtualHost 127.0.0.1:80>
    DocumentRoot "C:\\1001110001000111101(1)\\Yjhv\\Работы по универу\\Магістратура\\2 semestr\\Програмування та підтримка\\lab-01\\dist"
    ServerName app.localhost.com
    <Directory "C:\\1001110001000111101(1)\\Yjhv\\Работы по универу\\Магістратура\\2 semestr\\Програмування та підтримка\\lab-01\\dist">
        Options Indexes FollowSymLinks Includes ExecCGI
        AllowOverride All
        Require all granted
    </Directory>
</VirtualHost>""", caption="Листинг 1.3 – Доданий блок віртуального хосту у httpd-vhosts.conf")

    add_para(doc, "У системному файлі C:\\Windows\\System32\\drivers\\etc\\hosts додано запис 127.0.0.1 app.localhost.com. Після очищення DNS-кешу перевірено розв’язання імені: app.localhost.com → 127.0.0.1. Конфігурація vhosts і hosts показана на рисунку 1.6.")
    add_code(doc, """127.0.0.1 app.localhost.com""", caption="Листинг 1.4 – Доданий запис у системному файлі hosts")
    add_figure(doc, "06_vhosts_config.png", "Рисунок 1.6 – Віртуальний хост у httpd-vhosts.conf та запис у файлі hosts", width_cm=15.5)

    add_heading(doc, "5. Розробка тестової сторінки index.php та перевірка роботи", level=2)
    add_para(doc, "Створено сторінку lab-01/dist/index.php, яка динамічно формує HTML-розмітку засобами PHP: виводить назву дисципліни «Програмування та підтримка web-систем», «Лабораторна робота № 1», ПІБ студента «Зінченко Кирило Русланович», шифр групи «КН01-25-М», версію PHP (phpversion()), інформацію про веб-сервер та статус «Веб-сервер працює». Сторінка має адаптивну верстку та використовує htmlspecialchars() для безпечного виведення даних.")
    add_code(doc, """<?php
$student = 'Зінченко Кирило Русланович';
$group = 'КН01-25-М';
$discipline = 'Програмування та підтримка web-систем';
$phpVersion = phpversion();
$serverSoftware = $_SERVER['SERVER_SOFTWARE'] ?? 'не визначено';
$serverName = $_SERVER['SERVER_NAME'] ?? 'app.localhost.com';
$requestTime = date('d.m.Y H:i:s');
?>
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Лабораторна робота № 1 — <?= htmlspecialchars($student) ?></title>
</head>
<body>
<main class="page">
    <header class="topline">
        <h1>Лабораторна робота № 1</h1>
    </header>
    <section class="content">
        <div class="student-card">
            <div class="label">Виконав роботу</div>
            <h2><?= htmlspecialchars($student) ?></h2>
            <p class="group">Група <?= htmlspecialchars($group) ?></p>
        </div>
        <div class="grid">
            <div class="info"><span class="k">Дисципліна</span><span class="v"><?= htmlspecialchars($discipline) ?></span></div>
            <div class="info"><span class="k">Версія PHP</span><span class="v"><?= htmlspecialchars($phpVersion) ?></span></div>
            <div class="info"><span class="k">Веб-сервер</span><span class="v"><?= htmlspecialchars($serverSoftware) ?></span></div>
            <div class="info"><span class="k">Статус</span><span class="v status">Веб-сервер працює</span></div>
        </div>
    </section>
</main>
</body>
</html>""", caption="Листинг 1.5 – Фрагмент коду lab-01/dist/index.php")

    add_para(doc, "Перевірка виконана як програмно (Python requests), так і у браузері. Запит до http://app.localhost.com/ повертає HTTP 200 і HTML-розмітку з ПІБ студента, шифром групи та версією PHP 8.2.12. Браузерний скриншот сторінки наведено на рисунку 1.7.")
    add_figure(doc, "07_result_page.png", "Рисунок 1.7 – Сторінка лабораторної роботи за адресою http://app.localhost.com/", width_cm=15.5)

    add_code(doc, """HTTP/1.1 200 OK
Server: Apache/2.4.58 (Win64) OpenSSL/3.1.3 PHP/8.2.12
Content-Type: text/html; charset=UTF-8

Зінченко Кирило Русланович
Група КН01-25-М
Програмування та підтримка web-систем
Версія PHP: 8.2.12""", caption="Листинг 1.6 – Фрагмент HTTP-відповіді та відображених даних")

    add_heading(doc, "ВИСНОВОК")
    add_para(doc, "У результаті лабораторної роботи створено робочий навчальний проєкт, опановано інструменти розробки (PHP, Node.js, npm, Composer, Git), систему контролю версій Git із публікацією в GitHub, а також локальний стек XAMPP (Apache, PHP, MySQL/MariaDB). Демонстрація комітів, відкату змін через git revert і повторного застосування змін підтвердила вміння керувати історією проєкту без втрати коду.")
    add_para(doc, "Розділення директорій src і dist забезпечує чітке відмежування вихідного коду від файлів, призначених для обслуговування веб-сервером, що спрощує збірку й тестування. Використання віртуального хосту Apache (app.localhost.com) дає змогу працювати з проєктом поза каталогом C:\\xampp\\htdocs, ізолювати різні проєкти за власними доменними іменами та підключати власні налаштування без змін глобальної конфігурації сервера. Налаштований через файл hosts запис і перевірка HTTP-кодів підтвердили коректність роботи віртуального хосту.")

    add_heading(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
    for item in [
        "Методичні вказівки до лабораторної роботи № 1 з дисципліни «Програмування та підтримка web-систем»: Інструменти для розробки проекту web-додатку. Створення нового проекту. Використання та налаштування XAMPP.",
        "Офіційна документація Apache HTTP Server [Електронний ресурс]. — Режим доступу: https://httpd.apache.org/docs/.",
        "Офіційна документація PHP 8.2 [Електронний ресурс]. — Режим доступу: https://www.php.net/manual/.",
        "Git Documentation [Електронний ресурс]. — Режим доступу: https://git-scm.com/doc.",
        "XAMPP — Apache Friends [Електронний ресурс]. — Режим доступу: https://www.apachefriends.org/.",
        "Репозиторій лабораторних робіт KIRAZINA/web-systems-labs [Електронний ресурс]. — Режим доступу: https://github.com/KIRAZINA/web-systems-labs.",
    ]:
        p = doc.add_paragraph()
        set_para_format(p, WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=0.5, after=0, line=1.5)
        r = p.add_run(item)
        set_run_font(r, "Times New Roman", 13)

    add_page_number_footer(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
