<?php

declare(strict_types=1);

/**
 * Лабораторна робота № 4 — консольна демонстрація архітектури обліку товарів.
 * Запуск: C:\xampp\php\php.exe lab-04\demo_cli.php
 */

require __DIR__ . '/autoload.php';

use Store\Demo\InventoryScenario;

function out(string $line = ''): void
{
    echo $line . PHP_EOL;
}

function heading(string $title): void
{
    out();
    out('===============================================================================');
    out('  ' . $title);
    out('===============================================================================');
}

if (PHP_SAPI !== 'cli') {
    out('Скрипт призначений для запуску з командного рядка (php lab-04/demo_cli.php).');
    exit(1);
}

$scenario = InventoryScenario::run(__DIR__);

out('Лабораторна робота № 4 | Записник-облік товарів | PHP ' . PHP_VERSION);
out('Студент: Зінченко Кирило Русланович, група КН01-25-М');

heading('1. Виконання сценарію обліку');
foreach ($scenario['steps'] as $i => $step) {
    out(sprintf('  %2d. %s', $i + 1, $step));
}

heading('2. Товари, створені фабриками (Factory Method / Abstract Factory)');
foreach ($scenario['products'] as $product) {
    out(sprintf(
        '  %-10s | %-24s | %-12s | %8.2f грн | %2d шт. | %8.2f грн',
        $product['sku'],
        $product['name'],
        $product['category'],
        $product['price_uah'],
        $product['quantity'],
        $product['total_uah']
    ));
    foreach ($product['attributes'] as $key => $value) {
        if (is_bool($value)) {
            $value = $value ? 'так' : 'ні';
        }
        out(sprintf('      атрибут %-16s = %s', $key, (string) $value));
    }
}

heading('3. Залишки на складі (ProductStock)');
foreach ($scenario['stocks'] as $stock) {
    out(sprintf(
        '  %-10s | %-24s | %2d шт. | %-20s',
        $stock['sku'],
        $stock['name'],
        $stock['quantity'],
        $stock['status']
    ));
}

heading('4. Журнал подій Observer: LowStockAlertObserver');
foreach ($scenario['events'] as $line) {
    out('  ' . $line);
}

heading('5. Журнал подій Observer: AuditLogObserver');
foreach ($scenario['audit'] as $line) {
    out('  ' . $line);
}

heading('6. Вміст JSON-сховища ' . $scenario['json_path']);
out($scenario['json']);

heading('7. Підсумок');
$stats = $scenario['stats'];
out(sprintf('  Товарів у сховищі: %d, загальна кількість: %d шт.', $stats['products_count'], $stats['total_quantity']));
out(sprintf('  Вартість залишків: %.2f грн', $stats['value_uah']));
out(sprintf('  Попереджень про низький залишок: %d', $stats['alerts_count']));
out(sprintf('  Записів аудиту: %d', $stats['audit_count']));
out('  Використані патерни: Entity/VO, Factory Method/Abstract Factory, Repository+Strategy, Observer, Facade/Service Layer.');
out('  Принципи SOLID: SRP, OCP, LSP, ISP, DIP.');
