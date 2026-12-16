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
OUT = ROOT / "reports" / "Лабораторна_робота_4_Зінченко_КН01-25-М.docx"
SHOTS = ROOT / "reports" / "screenshots_lab4"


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
        8: "Лабораторна робота № 4",
        9: "Патерни розробки архітектури",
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
    max_h_cm = 14.0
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
        "1. Виділення діючих об'єктів предметної області",
        "2. Обґрунтування вибору патернів та дотримання принципів SOLID",
        "3. Інтерфейси та ключові класи архітектури",
        "4. Перевірка роботи в CLI та браузері",
        "ВИСНОВОК",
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
    para(doc, "Закріпити знання принципів об'єктно-орієнтованого програмування та SOLID, опанувати патерни проєктування архітектури (Entity, Value Object, Factory Method, Abstract Factory, Repository, Strategy, Observer, Facade) і навчитися будувати скелет веб-додатку на PHP 8.2, у якому запит проходить крізь ланцюг об'єктів від інтерфейсу до сховища даних і повертається назад.")

    heading(doc, "ЗАВДАННЯ ЛАБОРАТОРНОЇ РОБОТИ")
    para(doc, "Створити основний скелет програми для ведення обліку наявності товарів магазину. Магазин продає товари різних категорій із різними властивостями, а інформація про них може зберігатися в будь-якому сховищі (пам'ять, JSON-файл, база даних). Необхідно виділити діючі об'єкти предметної області, обґрунтувати вибір патернів і дотримання принципів SOLID, реалізувати ООП-архітектуру на PHP 8.2 з PSR-4 автозавантаженням, підготувати консольний сценарій demo_cli.php і веб-сторінку public/index.php, а також перевірити роботу системи в терміналі та браузері.")

    heading(doc, "ХІД РОБОТИ")
    para(doc, "У корені репозиторію web-systems-labs створено окрему папку lab-04 з підкаталогами src (класи та інтерфейси за стандартом PSR-4, простір імен Store\\), storage (файлове JSON-сховище), public (веб-інтерфейс демонстрації). Публічну папку lab-04/public підключено як DocumentRoot віртуального хосту app.localhost.com у файлі C:\\xampp\\apache\\conf\\extra\\httpd-vhosts.conf; після перевірки httpd.exe -t (Syntax OK) Apache перезапущено, сторінка доступна за адресою http://app.localhost.com/. Для автозавантажування створено composer.json (PSR-4: Store\\ → src/) і власний autoload.php, який працює як із мапою Composer, так і без неї.")

    heading(doc, "1. Виділення діючих об'єктів предметної області", level=2)
    para(doc, "Аналіз задачі дозволив виділити такі діючі об'єкти та події: Товар (Product) — сутність із артикулом SKU, назвою, категорією, ціною в копійках, кількістю на складі та довільним набором динамічних атрибутів (гарантія, виробник, вага, термін придатності тощо); Залишок (ProductStock) — незмінний знімок кількості товару, що може бути «у наявності», «низький залишок» або «немає в наявності»; Фабрика товарів — створює товар певної категорії; Сховище (репозиторій) — зберігає, знаходить і видаляє товари; Спостерігач — реагує на зміну залишку (попередження про низький залишок, журнал аудиту); Сервіс обліку (InventoryService) — єдина точка керування операціями: додати товар, прийняти надходження, продати, перевірити наявність, змінити сховище. «Імпульс» запиту проходить ланцюгом: public/index.php або demo_cli.php → InventoryService → фабрика → Product → репозиторій → спостерігачі → ProductStock і журнали, після чого повертається до викликача.")

    heading(doc, "2. Обґрунтування вибору патернів та дотримання принципів SOLID", level=2)
    para(doc, "Для кожної частини системи обрано класичні патерни: Entity / Value Object (Product, ProductStock) для моделі даних; Factory Method / Abstract Factory (ProductFactoryInterface, AbstractProductFactory, ElectronicsProductFactory, FoodProductFactory, ProductFactoryRegistry) для створення товарів різних категорій; Repository + Strategy (ProductRepositoryInterface і три реалізації — InMemoryProductRepository, JsonFileProductRepository, MySqlProductRepositoryStub) для прозорої заміни сховища; Observer (InventoryObserverInterface, LowStockAlertObserver, AuditLogObserver) для сповіщення підписників про зміни; Facade / Service Layer (InventoryService) як єдиний вхід до обліку. Такий розподіл відповідає принципам SOLID: єдина відповідальність (S) — кожен клас має одну роль; відкритість/закритість (O) — нова категорія додається новою фабрикою, нове сховище — новим репозиторієм без зміни сервісу; підстановка Лісков (L) — реалізації взаємозамінні за інтерфейсами; розділення інтерфейсів (I) — вузькі контракти Factory, Repository, Observer; інверсія залежностей (D) — InventoryService залежить лише від абстракцій, конкретні класи передаються через конструктор або setRepository().")
    para(doc, "Ключові інтерфейси-контракти наведено в лістингу 4.1.")
    code(doc, """interface ProductFactoryInterface
{
    public function getCategory(): string;

    public function create(
        string $sku, string $name, float $price,
        int $quantity = 0, array $attributes = []
    ): Product;
}

interface ProductRepositoryInterface
{
    public function save(Product $product): void;
    public function findBySku(string $sku): ?Product;
    public function findAll(): array;
    public function deleteBySku(string $sku): bool;
}

interface InventoryObserverInterface
{
    public function onStockChanged(
        Product $product, string $event, int $before, int $after
    ): void;
    public function getName(): string;
    public function getRecords(): array;
}""", caption="Лістинг 4.1 – Ключові інтерфейси (Contract)")

    heading(doc, "3. Інтерфейси та ключові класи архітектури", level=2)
    para(doc, "Фасад InventoryService залежить лише від інтерфейсу сховища та інтерфейсу спостерігача. Методи addProduct(), receive() і sell() змінюють кількість, зберігають товар у поточному сховищі та повідомляють спостерігачів про події product.created, stock.received, stock.sold; метод setRepository() дозволяє перемкнути стратегію сховища без зміни інших методів сервісу. Фрагмент сервісу наведено в лістингу 4.2.")
    code(doc, """final class InventoryService
{
    private const LOW_STOCK_MIN = 3;

    /** @var list<InventoryObserverInterface> */
    private array $observers = [];

    public function __construct(
        private ProductRepositoryInterface $repository
    ) {
    }

    public function addProduct(Product $product): Product
    {
        $this->repository->save($product);
        $this->notify($product, 'product.created', 0, $product->getQuantity());
        return $product;
    }

    public function receive(string $sku, int $quantity): Product
    {
        $this->assertPositiveQuantity($quantity);
        $product = $this->requireProduct($sku);
        $before = $product->changeQuantity($quantity);
        $this->repository->save($product);
        $this->notify($product, 'stock.received', $before, $product->getQuantity());
        return $product;
    }

    public function sell(string $sku, int $quantity): Product
    {
        $this->assertPositiveQuantity($quantity);
        $product = $this->requireProduct($sku);
        $before = $product->changeQuantity(-$quantity);
        $this->repository->save($product);
        $this->notify($product, 'stock.sold', $before, $product->getQuantity());
        return $product;
    }

    public function setRepository(ProductRepositoryInterface $repository): void
    {
        $this->repository = $repository;
    }

    public function attach(InventoryObserverInterface $observer): void
    {
        $this->observers[] = $observer;
    }

    private function notify(Product $product, string $event, int $before, int $after): void
    {
        foreach ($this->observers as $observer) {
            $observer->onStockChanged($product, $event, $before, $after);
        }
    }
}""", caption="Лістинг 4.2 – Фасад InventoryService (Facade / Service Layer)")

    para(doc, "Абстрактна фабрика AbstractProductFactory визначає категорію, значення атрибутів за замовчуванням, обов'язкові атрибути та перетворення вхідних даних; конкретні фабрики ElectronicsProductFactory і FoodProductFactory лише перевизначають ці правила. Репозиторій JsonFileProductRepository зберігає товари у форматі JSON (лістинг 4.3), а MySqlProductRepositoryStub демонструє готовність до заміни сховища на базу даних без зміни сервісу.")
    code(doc, """final class JsonFileProductRepository implements ProductRepositoryInterface
{
    public function __construct(private readonly string $filePath) {}

    public function save(Product $product): void
    {
        $data = $this->read();
        $data['products'][$product->getSku()] = $product->toArray();
        $data['meta'] = [
            'updated_at' => date(DATE_ATOM),
            'storage' => 'JsonFileProductRepository',
            'products_count' => count($data['products']),
        ];
        $this->write($data);
    }

    public function findBySku(string $sku): ?Product
    {
        $data = $this->read();
        return isset($data['products'][$sku])
            ? Product::fromArray($data['products'][$sku]) : null;
    }

    public function findAll(): array
    {
        $data = $this->read();
        $products = [];
        foreach ($data['products'] as $row) {
            if (is_array($row)) {
                $products[] = Product::fromArray($row);
            }
        }
        usort($products, static fn (Product $a, Product $b): int =>
            strcmp($a->getSku(), $b->getSku()));
        return $products;
    }

    public function deleteBySku(string $sku): bool
    {
        $data = $this->read();
        if (!isset($data['products'][$sku])) {
            return false;
        }
        unset($data['products'][$sku]);
        $this->write($data);
        return true;
    }
}""", caption="Лістинг 4.3 – Репозиторій JSON-сховища JsonFileProductRepository")

    heading(doc, "4. Перевірка роботи в CLI та браузері", level=2)
    para(doc, "Сценарій демонстрації винесено в клас Store\\Demo\\InventoryScenario, який використовують і консольний demo_cli.php, і веб-сторінка public/index.php, тому результати в терміналі та браузері ідентичні. Сценарій створює товари через фабрики «Електроніка» і «Продукти», підключає спостерігачів, виконує надходження та продажі (SKU-FD-002 опускається до 3 шт., SKU-EL-003 — до 2 шт., спрацьовує LowStockAlertObserver), зберігає товари в storage/inventory.json, перемикає сховище на MySQL-заглушку та повертається до JSON, додаючи новий товар SKU-FD-004. Запуск C:\\xampp\\php\\php.exe lab-04\\demo_cli.php показано на рисунку 4.1: 4 товари, 39 шт., вартість залишків 48 844,50 грн, 2 попередження, 8 записів аудиту.")
    figure(doc, "01_cli_execution.png", "Рисунок 4.1 – Виконання консольного сценарію php lab-04\\demo_cli.php")
    para(doc, "Веб-сторінка http://app.localhost.com/ відображає архітектурну схему, таблицю патернів і принципів SOLID, таблицю товарів і залишків, журнал подій Observer та вміст JSON-сховища (рисунки 4.2 та 4.3). У нижній частині сторінки розміщено підвал із підписом «© Зінченко Кирило Русланович, група КН01-25-М». Структура каталогів lab-04/src і історія комітів показані на рисунку 4.4.")
    figure(doc, "02_web_demo_top.png", "Рисунок 4.2 – Верхня частина веб-демонстрації: архітектура, патерни та товари")
    figure(doc, "03_web_demo_events.png", "Рисунок 4.3 – Нижня частина сторінки: журнали Observer, JSON-сховище та підвал")
    figure(doc, "04_tree_git.png", "Рисунок 4.4 – Структура lab-04 і історія комітів у Git")

    heading(doc, "ВИСНОВОК")
    para(doc, "У лабораторній роботі № 4 спроєктовано та реалізовано скелет системи обліку товарів магазину на PHP 8.2 з дотриманням принципів SOLID. Виділено діючі об'єкти предметної області (Product, ProductStock, фабрики, репозиторії, спостерігачі, InventoryService) і застосовано патерни Entity / Value Object, Factory Method / Abstract Factory, Repository, Strategy, Observer та Facade / Service Layer. Продемонстровано прозору зміну сховища (пам'ять → JSON-файл → MySQL-заглушка) без зміни коду сервісу, спрацювання спостерігачів при зменшенні залишків та єдиний сценарій роботи для CLI і веб-інтерфейсу. Перевірка показала коректне створення товарів, збереження в JSON, попередження про низький залишок і журнал аудиту; отримана архітектура буде основою для наступних лабораторних робіт із back-end частиною «Записника».")

    page_number_footer(new_sec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
