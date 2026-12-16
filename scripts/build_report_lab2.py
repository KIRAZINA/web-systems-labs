from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
import copy

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "Тітульний аркуш_2023.docx"
OUT = ROOT / "reports" / "Лабораторна_робота_2_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab2"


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
        8: "Лабораторна робота № 2",
        9: "Створення шаблону web-додатку за допомогою інструменту Bootstrap 5",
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
        elif idx == 19:
            r.font.size = Pt(14)
        elif idx in (20, 21):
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


def bullet(doc, text):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=0.0, line=1.5)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    r = p.add_run("– " + text)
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
        set_run_font(r, "Consolas", 9 if len(line) > 100 else 10)
    sp = doc.add_paragraph()
    set_para(sp, line=1.0)
    return table


def figure(doc, filename, caption, width_cm=12.5):
    from PIL import Image
    if "mobile" in filename:
        width_cm = 8.0
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, line=1.0, keep=True)
    with Image.open(SHOTS / filename) as im:
        px_w, px_h = im.size
    max_h_cm = 15.5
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
        "1. Підключення Bootstrap 5.3 та підготовка проєкту",
        "2. Розробка головної сторінки зі списком заміток",
        "3. Розробка сторінки форми додавання замітки",
        "4. Перевірка адаптивності та результатів роботи",
        "ВИСНОВОК",
        "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ",
    ]:
        q = doc.add_paragraph()
        set_para(q, WD_ALIGN_PARAGRAPH.LEFT, line=1.5)
        rr = q.add_run(entry)
        set_run_font(rr, "Times New Roman", 13)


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
    new_sec.top_margin = Cm(2.0)
    new_sec.bottom_margin = Cm(2.0)
    new_sec.footer_distance = Cm(1.0)
    toc(doc)

    heading(doc, "МЕТА РОБОТИ")
    para(doc, "Навчитися створювати адаптивні HTML-шаблони «Записника» на основі Bootstrap 5.3, опанувати основні компоненти фреймворку (Navbar, Grid, Card, Form control, Checks & radios, Buttons, Spacing, Display) та використовувати класи наслідування для побудови зон відповідальності веб-сторінки.")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "Створити два адаптивні HTML-шаблони на основі класів Bootstrap 5.3 для трьох розмірів екрана: головну сторінку зі списком карток заміток та додаткову сторінку з формою додавання замітки. Шаблони повинні містити адаптивне верхнє меню, блок основного змісту із сіткою карток та підвал із підписом «© Зінченко Кирило Русланович, група КН01-25-М». Передбачити перехід меню у мобільну версію на малих екранах і зміну кількості колонок карток залежно від ширини вікна.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "Для ізоляції кожної лабораторної створено окрему папку lab-02 у корені репозиторію web-systems-labs. Публічна папка lab-02/dist підключена як DocumentRoot віртуального хосту app.localhost.com у файлі C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf; після перевірки httpd.exe -t (Syntax OK) Apache перезапущено, сторінка доступна за адресою http://app.localhost.com/.")

    heading(doc, "1. Підключення Bootstrap 5.3 та підготовка проєкту", level=2)
    para(doc, "У папці lab-02/dist створено підкаталоги css і js та завантажено локальні копії Bootstrap 5.3.2 із jsDelivr CDN: bootstrap.min.css (таблиці стилів) і bootstrap.bundle.min.js (базові JS-скрипти з Popper). Локальні копії дозволяють демонструвати й тестувати шаблон без залежності від мережі; при цьому в HTML збережено посилання на офіційні файли CDN у коментарях.")
    code(doc, """<link href="css/bootstrap.min.css" rel="stylesheet">
<link href="css/style.css" rel="stylesheet">
...
<script src="js/bootstrap.bundle.min.js"></script>""", caption="Листинг 1.1 – Підключення Bootstrap 5.3.2 та власних стилів")

    heading(doc, "2. Розробка головної сторінки зі списком заміток", level=2)
    para(doc, "Сторінка index.html складається з трьох основних зон: <header> з адаптивним <nav class=\"navbar navbar-expand-md\">, <main> із контейнером, hero-панеллю та сіткою карток заміток і <footer> з підписом студента. Сітка рядків використовує класи row-cols-1 row-cols-md-2 row-cols-lg-4, що дає 1 колонку на мобільному екрані, 2 — на планшеті та 4 — на десктопі. Картки оформлено класом card із бейджами важливості, датою, категорією та кнопками «Видалити» / «Редагувати».")
    code(doc, """<nav class="navbar navbar-expand-md navbar-dark bg-primary shadow-sm">
  <div class="container">
    <a class="navbar-brand" href="index.html">Записник</a>
    <button class="navbar-toggler" type="button"
            data-bs-toggle="collapse" data-bs-target="#mainNav">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="mainNav">
      <ul class="navbar-nav ms-auto mb-2 mb-md-0">
        <li class="nav-item"><a class="nav-link active" href="index.html">Головна</a></li>
        <li class="nav-item"><a class="nav-link" href="form.html">Додати</a></li>
        <li class="nav-item dropdown">
          <a class="nav-link dropdown-toggle" data-bs-toggle="dropdown">Показати</a>
          <ul class="dropdown-menu dropdown-menu-end">
            <li><a class="dropdown-item" href="#">Усі</a></li>
            <li><a class="dropdown-item" href="#">Важливі</a></li>
            <li><a class="dropdown-item" href="#">Звичайні</a></li>
          </ul>
        </li>
      </ul>
    </div>
  </div>
</nav>""", caption="Листинг 1.2 – Адаптивний Navbar головної сторінки")

    code(doc, """<div class="row row-cols-1 row-cols-md-2 row-cols-lg-4 g-3 g-lg-4" id="notesList">
  <div class="col">
    <article class="card note-card important h-100">
      <div class="card-body d-flex flex-column">
        <div class="d-flex justify-content-between">
          <h2 class="card-title">Моя замітка</h2>
          <span class="badge text-bg-danger">Важлива</span>
        </div>
        <p class="card-text">Якийсь тест мод замітки</p>
        <p class="note-meta">14.12.2026 · Робота</p>
        <div class="mt-auto d-flex justify-content-between">
          <button class="btn btn-sm btn-danger">Видалити</button>
          <a class="btn btn-sm btn-outline-primary" href="form.html">Редагувати</a>
        </div>
      </div>
    </article>
  </div>
</div>""", caption="Листинг 1.3 – Сітка карток заміток із адаптивною поведінкою")

    code(doc, """<footer class="app-footer py-3">
  <div class="container text-center">
    <small>© Зінченко Кирило Русланович, група КН01-25-М</small>
  </div>
</footer>""", caption="Листинг 1.4 – Підвал сторінки")

    heading(doc, "3. Розробка сторінки форми додавання замітки", level=2)
    para(doc, "Сторінка form.html повторює спільні зони шапки та підвалу, а в основній частині розміщує картку з формою: поле «Назва» (form-control), багаторядкове поле «Текст» (textarea), список категорій (form-select), прапорець «Важлива замітка» (form-check-input) та кнопки «Додати» / «Скасувати». Використано класи grid (row / col), spacing (mb-3, p-4) і display, що забезпечує адаптивність форми на мобільних і десктопних екранах.")
    code(doc, """<form id="noteForm" action="#" method="post" novalidate>
  <div class="mb-3">
    <label for="noteTitle" class="form-label">Назва</label>
    <input type="text" class="form-control" id="noteTitle" name="title"
           placeholder="Моя замітка" required>
  </div>
  <div class="mb-3">
    <label for="noteText" class="form-label">Текст</label>
    <textarea class="form-control" id="noteText" name="text" rows="6"
              placeholder="Якийсь текст замітки" required></textarea>
  </div>
  <div class="mb-3">
    <label for="noteCategory" class="form-label">Категорія</label>
    <select class="form-select" id="noteCategory" name="category">
      <option value="work">Робота</option>
      <option value="study" selected>Навчання</option>
      <option value="home">Дім</option>
      <option value="ideas">Ідеї</option>
    </select>
  </div>
  <div class="form-check mb-4">
    <input class="form-check-input" type="checkbox" value="1"
           id="isImportant" name="isImportant">
    <label class="form-check-label" for="isImportant">Важлива замітка</label>
  </div>
  <div class="d-flex flex-column flex-sm-row gap-2">
    <button type="submit" class="btn btn-primary">Додати</button>
    <a href="index.html" class="btn btn-outline-secondary">Скасувати</a>
  </div>
</form>""", caption="Листинг 1.5 – Форма додавання замітки (form.html)")

    heading(doc, "4. Перевірка адаптивності та результатів роботи", level=2)
    para(doc, "Перевірку виконано через HTTP-запити (усі сторінки та ресурси повертають HTTP 200) і у headless Microsoft Edge/Chromium з ширинами вікна 420, 800 і 1280 px. На десктопі (1280×800) меню відображається в один рядок, а картки розміщуються у чотири колонки (рисунок 2.1). На планшеті (800 px) — дві колонки карток (рисунок 2.2), на мобільному (420 px) — одна колонка та бургер-меню (рисунок 2.3); розкрите мобільне меню показано на рисунку 2.4. Сторінка форми на десктопі та мобільному — на рисунках 2.5 і 2.6, структура проєкту та залежності Bootstrap — на рисунку 2.7.")
    figure(doc, "01_desktop_index.png", "Рисунок 2.1 – Головна сторінка «Записника» (десктоп, 1280×800)")
    figure(doc, "02_tablet_index.png", "Рисунок 2.2 – Головна сторінка на планшеті (800 px)")
    figure(doc, "03_mobile_index.png", "Рисунок 2.3 – Головна сторінка на мобільному (420 px)")
    figure(doc, "06_mobile_nav_open.png", "Рисунок 2.4 – Розкрите мобільне меню")
    figure(doc, "04_desktop_form.png", "Рисунок 2.5 – Форма додавання замітки (десктоп, 1280×800)")
    figure(doc, "05_mobile_form.png", "Рисунок 2.6 – Форма додавання замітки на мобільному (420 px)")
    figure(doc, "07_structure_git.png", "Рисунок 2.7 – Структура lab-02, залежності Bootstrap і коміт у Git")

    heading(doc, "ВИСНОВОК")
    para(doc, "Під час лабораторної роботи створено два адаптивні шаблони «Записника» на Bootstrap 5.3.2. Використано компоненти Navbar із бургер-меню, Grid з класами row-cols-1 row-cols-md-2 row-cols-lg-4, Card для карток заміток, Form control / Checks & radios для форми, Buttons, Spacing і Display. Результати перевірки в браузері підтвердили коректну адаптацію меню та сітки карток для мобільного, планшетного й десктопного екранів. Отриманий шаблон буде базою для «Записника» в наступних лабораторних роботах.")

    heading(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
    for item in [
        "Методичні вказівки до лабораторної роботи № 2 з дисципліни «Програмування та підтримка web-систем»: Створення шаблону web-додатку за допомогою інструменту Bootstrap 5.",
        "Документація Bootstrap 5.3 [Електронний ресурс]. — Режим доступу: https://getbootstrap.com/docs/5.3/getting-started/introduction/.",
        "Bootstrap 5.3 Containers [Електронний ресурс]. — Режим доступу: https://getbootstrap.com/docs/5.3/layout/containers/.",
        "Bootstrap 5.3 Grid [Електронний ресурс]. — Режим доступу: https://getbootstrap.com/docs/5.3/layout/grid/.",
        "Bootstrap 5.3 Cards, Navbar, Forms [Електронний ресурс]. — Режим доступу: https://getbootstrap.com/docs/5.3/components/.",
        "W3Schools HTML/CSS Tutorial [Електронний ресурс]. — Режим доступу: https://www.w3schools.com/.",
        "Репозиторій лабораторних робіт KIRAZINA/web-systems-labs [Електронний ресурс]. — Режим доступу: https://github.com/KIRAZINA/web-systems-labs.",
    ]:
        q = doc.add_paragraph()
        set_para(q, WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=18, line=1.5)
        rr = q.add_run(item)
        set_run_font(rr, "Times New Roman", 13)

    page_number_footer(new_sec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
