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
OUT = ROOT / "reports" / "Лабораторна_робота_3_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab3"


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
        8: "Лабораторна робота № 3",
        9: "Використання бібліотеки jQuery",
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
    max_h_cm = 14.5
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
        "1. Підключення jQuery 3.7.1 і підготовка сторінок",
        "2. Робота із селекторами, делегування подій і фільтрація заміток",
        "3. Видалення заміток: AJAX-запит, FormData і симуляція сервера",
        "4. Додавання замітки: форма, localStorage і відображення результату",
        "5. Тестування в браузері",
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
    new_sec.top_margin = Cm(1.8)
    new_sec.bottom_margin = Cm(1.8)
    new_sec.footer_distance = Cm(1.0)
    toc(doc)

    heading(doc, "МЕТА РОБОТИ")
    para(doc, "Опанувати бібліотеку jQuery 3.7.1 для динамічної зміни вмісту веб-сторінок: навчитися використовувати селектори, події та базові методи роботи з DOM, реалізувати делегування подій, фільтрацію елементів і асинхронні запити з об'єктом FormData, а також симулювати відповіді сервера у форматі JSON-команд для веб-додатку «Записник».")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "На основі адаптивного шаблону «Записника» (лабораторна робота № 2) реалізувати динамічний функціонал на jQuery 3.7.1: ініціалізацію при готовності DOM, делегування подій, видалення карток заміток із AJAX-запитом POST /api/remove та FormData, фільтрацію карток через меню «Показати» (Усі, Важливі, Звичайні), додавання замітки через форму form.html із відправкою POST /api/add і збереженням у localStorage. Оскільки back-end частина ще відсутня, передбачити функцію fakeServerResponses для симуляції відповідей сервера у вигляді масиву JSON-команд і обробник handleServerCommands, що виконує ці команди та виводить інформацію в консоль браузера.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "Для ізоляції кожної лабораторної створено окрему папку lab-03 у корені репозиторію web-systems-labs. Вміст lab-02 скопійовано в lab-03, текст заповнювачів демонстраційних карток виправлено на коректний «Якийсь текст моєї замітки», а публічну папку lab-03/dist підключено як DocumentRoot віртуального хосту app.localhost.com у файлі C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf. Після перевірки конфігурації командою httpd.exe -t (Syntax OK) Apache перезапущено; головна сторінка та сторінка форми доступні за адресами http://app.localhost.com/ і http://app.localhost.com/form.html.")

    heading(doc, "1. Підключення jQuery 3.7.1 і підготовка сторінок", level=2)
    para(doc, "У папці lab-03/dist/js розміщено локальну копію бібліотеки jQuery 3.7.1 (jquery-3.7.1.min.js, 87 533 байти, завантажено з jsDelivr CDN). Бібліотеку підключено перед власним скриптом js/app.js на обох сторінках; попереду підключається bootstrap.bundle.min.js. У розмітці index.html кожній картці додано атрибути data-note-id (ідентифікатор замітки) і data-importance (important або ordinary), а кнопкам «Видалити» — атрибути app-act=\"remove-element\" і app-rel=\"<id>\". Пункти меню «Показати» отримали атрибут data-filter зі значеннями all, important, ordinary.")
    code(doc, """<button type="button" class="btn btn-sm btn-danger"
        app-act="remove-element" app-rel="1">Видалити</button>

<ul class="dropdown-menu dropdown-menu-end">
    <li><a class="dropdown-item" href="#" data-filter="all">Усі</a></li>
    <li><a class="dropdown-item" href="#" data-filter="important">Важливі</a></li>
    <li><a class="dropdown-item" href="#" data-filter="ordinary">Звичайні</a></li>
</ul>

<script src="js/bootstrap.bundle.min.js"></script>
<script src="js/jquery-3.7.1.min.js"></script>
<script src="js/app.js"></script>""", caption="Лістинг 3.1 – Атрибути елементів керування та підключення jQuery 3.7.1")

    heading(doc, "2. Робота із селекторами, делегування подій і фільтрація заміток", level=2)
    para(doc, "Обробник $(document).ready(...) зберігає часто використовувані контейнери у змінних $notesList (#notesList), $counter (#notesCount), $toastContainer (#toastContainer), виводить у консоль повідомлення про ініціалізацію та прив'язує делеговані обробники подій. Використано селектори за атрибутами ([data-importance], [app-act=\"remove-element\"]), фільтр за атрибутом .filter(), псевдоклас :visible, а також методи .show(), .hide(), .removeClass(), .data(), .attr(), .closest() і .each().")
    code(doc, """$(document).ready(function () {
    var $notesList = $('#notesList');
    var $counter = $('#notesCount');
    var $toastContainer = $('#toastContainer');
    var currentFilter = 'all';

    console.log('[init] Записник: jQuery ' + $.fn.jquery +
        ', карток у DOM: ' + $notesList.find('.note-item').length);

    $(document).on('click', '[data-filter]', function (event) {
        event.preventDefault();
        var filter = $(this).data('filter');
        var $items = $notesList.find('.note-item');
        if (filter === 'important') {
            $items.filter('[data-importance!="important"]').hide();
            $items.filter('[data-importance="important"]').show();
        } else if (filter === 'ordinary') {
            $items.filter('[data-importance!="ordinary"]').hide();
            $items.filter('[data-importance="ordinary"]').show();
        } else {
            $items.show();
        }
        updateCounter();
        console.log('[filter] currentFilter=' + filter +
            ', visible=' + $notesList.find('.note-item:visible').length);
    });
});""", caption="Лістинг 3.2 – Ініціалізація та делегування події фільтрації карток")

    heading(doc, "3. Видалення заміток: AJAX-запит, FormData і симуляція сервера", level=2)
    para(doc, "Клік по кнопці «Видалити» обробляється делегованою подією на документі: з атрибута app-rel зчитується ідентифікатор замітки, створюється об'єкт FormData з полем id і викликається функція sendRequest('remove', form). Функція sendRequest виконує $.ajax POST-запит на /api/remove з параметрами processData: false і contentType: false. Оскільки серверна частина відсутня, обробник error викликає fakeServerResponses('remove', formData), яка повертає масив JSON-команд: remove-element, update-counter і show-toast.")
    code(doc, """$(document).on('click', '[app-act="remove-element"]', function () {
    var elementId = $(this).attr('app-rel');
    console.log('[click] remove-element id=' + elementId);
    var form = new FormData();
    form.append('id', elementId);
    sendRequest('remove', form);
});

function sendRequest(command, formData) {
    var url = '/api/' + command;
    $.ajax({
        method: 'POST',
        url: url,
        processData: false,
        contentType: false,
        data: formData,
        success: function (response) {
            console.log('[ajax] Відповідь сервера ' + url + ':', response);
            handleServerCommands(response);
        },
        error: function (jqXHR, textStatus) {
            console.warn('[ajax] ' + url + ' недоступний (' +
                textStatus + '), використано fakeServerResponses');
            var commands = fakeServerResponses(command, formData);
            console.log('[fakeServerResponses] ' + JSON.stringify(commands));
            handleServerCommands(commands);
        }
    });
}

function fakeServerResponses(command, formData) {
    if (command === 'remove') {
        var id = formData.get('id');
        return [
            { action: 'remove-element', element: id },
            { action: 'update-counter' },
            { action: 'show-toast', message: 'Замітку #' + id + ' видалено',
              variant: 'danger' }
        ];
    }
    return [];
}""", caption="Лістинг 3.3 – AJAX-запит із FormData та симуляція відповіді сервера для видалення")

    para(doc, "Обробник handleServerCommands перебирає масив команд методом $.each. Команда remove-element знаходить картку через селектор .note-item[data-note-id=\"<id>\"] і плавно видаляє її методом .fadeOut(300, function () { $(this).remove(); updateCounter(); }), команда update-counter оновлює лічильник видимих заміток, а show-toast виводить повідомлення Bootstrap Toast.")
    code(doc, """function handleServerCommands(commands) {
    $.each(commands, function (index, command) {
        if (!command || !command.action) {
            return;
        }
        switch (command.action) {
            case 'remove-element':
                var $card = $notesList.find(
                    '.note-item[data-note-id="' + command.element + '"]');
                $card.fadeOut(300, function () {
                    $(this).remove();
                    updateCounter();
                });
                break;
            case 'add-element':
                if ($notesList.length) {
                    var $newCard = buildNoteCard(command.note);
                    $notesList.prepend($newCard);
                    $newCard.hide().fadeIn(300);
                    updateCounter();
                }
                break;
            case 'update-counter':
                updateCounter();
                break;
            case 'show-toast':
                showToast(command.message, command.variant);
                break;
        }
    });
}""", caption="Лістинг 3.4 – Виконання JSON-команд handleServerCommands")

    heading(doc, "4. Додавання замітки: форма, localStorage і відображення результату", level=2)
    para(doc, "На сторінці form.html обробник submit форми #noteForm скасовує стандартну поведінку (event.preventDefault()), перевіряє валідність полів, збирає дані у FormData, зберігає нову замітку в localStorage під ключем notes-last-added і викликає sendRequest('add', form). Симулятор fakeServerResponses формує команди add-element (із об'єктом note), update-counter і show-toast. На головній сторінці renderStoredNotes() після готовності DOM читає localStorage та додає збережені замітки в #notesList, завдяки чому нова замітка з'являється на головній сторінці.")
    code(doc, """$('#noteForm').on('submit', function (event) {
    event.preventDefault();
    var $form = $(this);
    if (!this.checkValidity()) {
        $form.addClass('was-validated');
        return;
    }
    var form = new FormData(this);
    var note = {
        id: 'n' + Date.now(),
        title: form.get('title') || 'Моя замітка',
        text: form.get('text') || '',
        category: form.get('category') || 'study',
        importance: form.get('isImportant') === '1' ? 'important' : 'ordinary',
        date: formatToday()
    };
    var saved = getNotesFromStorage();
    saved.push(note);
    saveNotesToStorage(saved);
    console.log('[storage] Збережено замітку у localStorage:', note);
    sendRequest('add', form);
    this.reset();
});""", caption="Лістинг 3.5 – Обробка submit форми додавання замітки та збереження у localStorage")

    heading(doc, "5. Тестування в браузері", level=2)
    para(doc, "Функціонування перевірено в headless Microsoft Edge/Chromium через DevTools протокол (CDP) на сторінках http://app.localhost.com/ і http://app.localhost.com/form.html. У консолі зафіксовано повідомлення ініціалізації «[init] Записник: jQuery 3.7.1, карток у DOM: 6» (рисунок 3.1). Після натискання кнопки «Видалити» на першій картці в консолі з'явилися записи «[click] remove-element id=1», «[ajax] POST /api/remove {\"id\":\"1\"}», попередження про використання fakeServerResponses і масив JSON-команд; картка зникла, залишилося 5 карток (рисунок 3.2). Фільтр «Показати → Важливі» залишив лише 2 картки з бейджем «Важлива» (рисунок 3.3). У формі на form.html заповнено поля та натиснуто «Додати»: у консолі видно POST /api/add і команди add-element (рисунок 3.4). Після переходу на головну сторінку нова замітка відобразилася з localStorage, карток стало 7 (рисунок 3.5). Структура lab-03, підключення jquery-3.7.1.min.js і історія комітів показані на рисунку 3.6.")
    figure(doc, "01_initial_state.png", "Рисунок 3.1 – Початковий стан головної сторінки та лог ініціалізації в консолі")
    figure(doc, "02_after_remove.png", "Рисунок 3.2 – Головна сторінка після видалення картки та запит /api/remove у консолі")
    figure(doc, "03_filter_important.png", "Рисунок 3.3 – Робота фільтра «Показати → Важливі»")
    figure(doc, "04_form_submit.png", "Рисунок 3.4 – Відправка форми додавання замітки з FormData")
    figure(doc, "05_after_add.png", "Рисунок 3.5 – Головна сторінка з новою доданою заміткою")
    figure(doc, "06_terminal_git.png", "Рисунок 3.6 – Структура lab-03, підключення jQuery і історія комітів")

    heading(doc, "ВИСНОВОК")
    para(doc, "Під час лабораторної роботи № 3 шаблон «Записника» доповнено динамічним функціоналом на jQuery 3.7.1: реалізовано ініціалізацію при готовності DOM, делегування подій для видалення карток і фільтрації заміток, AJAX-запити з FormData на /api/remove та /api/add, симуляцію відповідей сервера fakeServerResponses і виконання JSON-команд через handleServerCommands. Додавання замітки через форму супроводжується збереженням у localStorage, що забезпечує відображення нової замітки на головній сторінці. Перевірка в браузері підтвердила коректну роботу всіх сценаріїв: видалення картки, фільтрації «Важливі», додавання замітки та логування запитів у консолі DevTools. Отриманий функціонал стане основою для інтеграції з back-end частиною додатку на наступних лабораторних роботах.")

    heading(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
    for item in [
        "Методичні вказівки до лабораторної роботи № 3 з дисципліни «Програмування та підтримка web-систем»: Використання бібліотеки JQuery.",
        "jQuery API Documentation [Електронний ресурс]. — Режим доступу: https://api.jquery.com/.",
        "jQuery Events [Електронний ресурс]. — Режим доступу: https://api.jquery.com/category/events/.",
        "jQuery Selectors [Електронний ресурс]. — Режим доступу: https://api.jquery.com/category/selectors/.",
        "jQuery Manipulation [Електронний ресурс]. — Режим доступу: https://api.jquery.com/category/manipulation/.",
        "jQuery Miscellaneous [Електронний ресурс]. — Режим доступу: https://api.jquery.com/category/miscellaneous/.",
        "jQuery AJAX [Електронний ресурс]. — Режим доступу: https://api.jquery.com/category/ajax/.",
        "Bootstrap 5.3 Documentation [Електронний ресурс]. — Режим доступу: https://getbootstrap.com/docs/5.3/.",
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
