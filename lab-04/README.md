# Лабораторна робота № 4 — патерни розробки архітектури

Система обліку наявності товарів магазину (ООП, SOLID, патерни проєктування) на **PHP 8.2**.

- Студент: **Зінченко Кирило Русланович**
- Група: **КН01-25-М**

## Структура

- `lab-04/src/Entity/` — `Product` (сутність товару з динамічними атрибутами), `ProductStock` (Value Object залишку).
- `lab-04/src/Contract/` — інтерфейси `ProductFactoryInterface`, `ProductRepositoryInterface`, `InventoryObserverInterface`.
- `lab-04/src/Factory/` — `AbstractProductFactory`, `ElectronicsProductFactory`, `FoodProductFactory`, `ProductFactoryRegistry`.
- `lab-04/src/Repository/` — `InMemoryProductRepository`, `JsonFileProductRepository`, `MySqlProductRepositoryStub`.
- `lab-04/src/Observer/` — `LowStockAlertObserver`, `AuditLogObserver`.
- `lab-04/src/Facade/` — `InventoryService` (Facade / Service Layer).
- `lab-04/src/Demo/InventoryScenario.php` — сценарій демонстрації для CLI та веб-сторінки.
- `lab-04/demo_cli.php` — консольний сценарій.
- `lab-04/public/index.php` — веб-демонстрація (Bootstrap 5.3, архітектурна схема, патерни, SOLID, товари, журнали Observer, JSON-сховище).
- `lab-04/storage/inventory.json` — файлове JSON-сховище, яке генерується сценарієм.
- `lab-04/composer.json`, `lab-04/autoload.php` — PSR-4 автозавантаження `Store\` → `src/`.

## Запуск

```powershell
C:\xampp\php\php.exe lab-04\demo_cli.php
```

Веб-сторінка: <http://app.localhost.com/> (`lab-04/public` є `DocumentRoot` віртуального хосту `app.localhost.com`).

## Патерни та SOLID

- **Entity / Value Object:** `Product`, `ProductStock`.
- **Factory Method / Abstract Factory:** фабрики категорій «Електроніка» та «Продукти» (Open/Closed).
- **Repository + Strategy:** сховища в пам'яті, JSON-файлі та MySQL-заглушка, що перемикаються без зміни `InventoryService`.
- **Observer:** `LowStockAlertObserver` (попередження про низький залишок), `AuditLogObserver` (журнал операцій).
- **Facade / Service Layer:** `InventoryService` — єдина точка керування обліком.
