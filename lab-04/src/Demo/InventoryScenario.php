<?php

declare(strict_types=1);

namespace Store\Demo;

use Store\Contract\ProductFactoryInterface;
use Store\Facade\InventoryService;
use Store\Factory\ElectronicsProductFactory;
use Store\Factory\FoodProductFactory;
use Store\Observer\AuditLogObserver;
use Store\Observer\LowStockAlertObserver;
use Store\Repository\InMemoryProductRepository;
use Store\Repository\JsonFileProductRepository;
use Store\Repository\MySqlProductRepositoryStub;

/**
 * Сценарій демонстрації архітектури обліку товарів.
 * Використовується і консольним demo_cli.php, і веб-сторінкою public/index.php,
 * щоб результати в терміналі та браузері були ідентичними.
 */
final class InventoryScenario
{
    public const STORAGE_FILE = 'storage/inventory.json';

    /**
     * @return array{
     *   steps: list<string>,
     *   products: list<array<string, mixed>>,
     *   stocks: list<array<string, mixed>>,
     *   events: list<string>,
     *   audit: list<string>,
     *   json: string,
     *   json_path: string,
     *   patterns: list<array<string, string>>,
     *   stats: array<string, mixed>
     * }
     */
    public static function run(string $labRoot): array
    {
        $steps = [];
        $events = [];
        $jsonPath = $labRoot . '/' . self::STORAGE_FILE;
        if (is_file($jsonPath)) {
            @unlink($jsonPath);
        }

        // 1. Сховище та сервіс: стратегію можна змінити у будь-який момент.
        $memoryRepo = new InMemoryProductRepository();
        $jsonRepo = new JsonFileProductRepository($jsonPath);
        $mysqlRepo = new MySqlProductRepositoryStub();
        $service = new InventoryService($memoryRepo);
        $steps[] = 'Створено InventoryService з InMemoryProductRepository (Strategy: пам\'ять).';

        // 2. Спостерігачі (Observer): аудит та попередження про низький залишок.
        $audit = new AuditLogObserver();
        $alerts = new LowStockAlertObserver(3);
        $service->attach($alerts);
        $service->attach($audit);
        $steps[] = 'Підключено спостерігачів: ' . $alerts->getName() . ', ' . $audit->getName() . '.';

        // 3. Фабрики товарів (Factory Method / Abstract Factory).
        /** @var list<ProductFactoryInterface> $factories */
        $factories = [
            new ElectronicsProductFactory(),
            new FoodProductFactory(),
        ];
        $steps[] = 'Зареєстровано фабрики категорій: '
            . implode(', ', array_map(static fn (ProductFactoryInterface $f): string => $f->getCategory(), $factories)) . '.';

        // 4. Створення товарів через фабрики та додавання до сервісу.
        $electronics = new ElectronicsProductFactory();
        $food = new FoodProductFactory();
        $productsToAdd = [
            $electronics->create('SKU-EL-001', 'Механічна клавіатура', 2450.00, 12, [
                'manufacturer' => 'Keychron',
                'warranty_months' => 36,
                'color' => 'Сірий',
                'switch' => 'Brown',
            ]),
            $food->create('SKU-FD-002', 'Кава арабіка 500 г', 389.50, 5, [
                'weight_grams' => 500,
                'shelf_life_days' => 180,
                'storage' => 'Сухе прохолодне місце',
                'roast' => 'Середній',
            ]),
            $electronics->create('SKU-EL-003', 'USB-C кабель 2 м', 299.00, 4, [
                'manufacturer' => 'Anker',
                'warranty_months' => 12,
                'color' => 'Білий',
                'length_m' => 2,
            ]),
        ];
        foreach ($productsToAdd as $product) {
            $service->addProduct($product);
            $steps[] = sprintf(
                'Фабрика категорії «%s» створила товар %s «%s», ціна %.2f грн, залишок %d шт.',
                $product->getCategory(),
                $product->getSku(),
                $product->getName(),
                $product->getPrice(),
                $product->getQuantity()
            );
        }

        // 5. Зміна залишків: надходження та продаж, спрацювання Observer.
        $service->receive('SKU-EL-001', 5);
        $steps[] = 'Надходження SKU-EL-001: +5 шт. (стало 17).';

        $service->sell('SKU-FD-002', 2);
        $steps[] = 'Продаж SKU-FD-002: -2 шт. (залишилось 3, спрацював LowStockAlertObserver).';

        $service->sell('SKU-EL-003', 2);
        $steps[] = 'Продаж SKU-EL-003: -2 шт. (залишилось 2, низький залишок).';

        $service->receive('SKU-FD-002', 10);
        $steps[] = 'Надходження SKU-FD-002: +10 шт. (стало 13).';

        // 6. Перевірка наявності через сервіс.
        $availableEl = $service->isAvailable('SKU-EL-001', 10) ? 'так' : 'ні';
        $availableUsb = $service->isAvailable('SKU-EL-003', 5) ? 'так' : 'ні';
        $steps[] = "isAvailable('SKU-EL-001', 10) = {$availableEl}; isAvailable('SKU-EL-003', 5) = {$availableUsb}.";

        // 7. Збереження у JSON-сховище (Repository): сервіс працює із пам'яті,
        //    а JSON-репозиторій заповнюємо через його API.
        foreach ($service->findAll() as $product) {
            $jsonRepo->save($product);
        }
        $steps[] = 'Товари збережено у JSON-файл: ' . self::STORAGE_FILE . ' (JsonFileProductRepository).';

        // 8. Перемикання стратегії сховища на JSON: новий товар одразу потрапляє у файл.
        $service->setRepository($jsonRepo);
        $steps[] = 'Стратегію сховища змінено на JsonFileProductRepository (сервіс не змінювався).';
        $newProduct = $food->create('SKU-FD-004', 'Горіхи мигдаль 200 г', 219.00, 7, [
            'weight_grams' => 200,
            'shelf_life_days' => 240,
            'organic' => true,
        ]);
        $service->addProduct($newProduct);
        $steps[] = 'Створено новий товар SKU-FD-004 «' . $newProduct->getName() . '» і збережено у JSON.';

        // 9. Перевірка заглушки MySQL (Strategy: БД) та повернення на JSON.
        $steps[] = 'MySqlProductRepositoryStub готовий до підключення PDO (' . $mysqlRepo->getDsn() . '), дані не зберігає.';
        $service->setRepository($mysqlRepo);
        $steps[] = 'Сервіс тимчасово перемкнуто на MySQL-заглушку: findAll() = ' . count($service->findAll()) . ' товарів.';
        $service->setRepository($jsonRepo);
        $steps[] = 'Сервіс повернено на JsonFileProductRepository: findAll() = ' . count($service->findAll()) . ' товарів.';

        // 10. Підсумкові дані для візуалізації.
        $products = [];
        foreach ($service->findAll() as $product) {
            $products[] = $product->toArray() + [
                'price_uah' => $product->getPrice(),
                'total_uah' => $product->getTotalValueKop() / 100,
            ];
        }
        $stocks = array_map(
            static fn ($stock): array => $stock->toArray(),
            $service->getStocks()
        );

        return [
            'steps' => $steps,
            'products' => $products,
            'stocks' => $stocks,
            'events' => $alerts->getRecords(),
            'audit' => $audit->getRecords(),
            'json' => $jsonRepo->getRawJson(),
            'json_path' => self::STORAGE_FILE,
            'patterns' => self::patterns(),
            'stats' => [
                'products_count' => count($products),
                'total_quantity' => array_sum(array_column($products, 'quantity')),
                'value_uah' => $service->getInventoryValueKop() / 100,
                'alerts_count' => count($alerts->getRecords()),
                'audit_count' => count($audit->getRecords()),
            ],
        ];
    }

    /**
     * Опис застосованих патернів і принципів SOLID для сторінки та звіту.
     *
     * @return list<array<string, string>>
     */
    public static function patterns(): array
    {
        return [
            ['name' => 'Entity / Value Object', 'classes' => 'Product, ProductStock', 'purpose' => 'Модель товару з динамічними атрибутами та незмінний знімок залишку.'],
            ['name' => 'Factory Method / Abstract Factory', 'classes' => 'ProductFactoryInterface, AbstractProductFactory, ElectronicsProductFactory, FoodProductFactory', 'purpose' => 'Створення різних категорій товарів із власними наборами атрибутів (Open/Closed).'],
            ['name' => 'Repository + Strategy', 'classes' => 'ProductRepositoryInterface, InMemoryProductRepository, JsonFileProductRepository, MySqlProductRepositoryStub', 'purpose' => 'Прозора заміна сховища (пам’ять, JSON-файл, БД) без зміни коду сервісу (Dependency Inversion).'],
            ['name' => 'Observer', 'classes' => 'InventoryObserverInterface, AuditLogObserver, LowStockAlertObserver', 'purpose' => 'Сповіщення підписників про зміни залишків: аудит операцій і попередження про низький залишок.'],
            ['name' => 'Facade / Service Layer', 'classes' => 'InventoryService', 'purpose' => 'Єдина точка керування обліком: додавання товару, надходження, продаж, перевірка наявності, перемикання сховища.'],
        ];
    }

    /**
     * Принципи SOLID у проєкті.
     *
     * @return list<array<string, string>>
     */
    public static function solid(): array
    {
        return [
            ['key' => 'S', 'name' => 'Single Responsibility', 'text' => 'Кожен клас відповідає за одну дію: Product зберігає стан товару, фабрика створює товар, репозиторій — сховище, спостерігач — реакцію.'],
            ['key' => 'O', 'name' => 'Open/Closed', 'text' => 'Нова категорія товарів додається новою фабрикою, а нове сховище — новим репозиторієм без зміни InventoryService.'],
            ['key' => 'L', 'name' => 'Liskov Substitution', 'text' => 'Будь-яка фабрика чи репозиторій взаємозамінні в межах своїх інтерфейсів (InMemory, JSON, MySQL-заглушка).'],
            ['key' => 'I', 'name' => 'Interface Segregation', 'text' => 'Вузькі інтерфейси: ProductRepositoryInterface, ProductFactoryInterface, InventoryObserverInterface не змушують реалізовувати зайві методи.'],
            ['key' => 'D', 'name' => 'Dependency Inversion', 'text' => 'InventoryService залежить лише від абстракцій (інтерфейсів), а конкретні класи передаються конструктором.'],
        ];
    }
}
