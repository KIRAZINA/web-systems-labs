<?php

declare(strict_types=1);

/**
 * Лабораторна робота № 4 — веб-демонстрація архітектури обліку товарів.
 * Доступ: http://app.localhost.com/
 */

require dirname(__DIR__) . '/autoload.php';

use Store\Demo\InventoryScenario;

function e(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function money(float|int $value): string
{
    return number_format((float) $value, 2, ',', ' ') . ' грн';
}

$scenario = InventoryScenario::run(dirname(__DIR__));
$products = $scenario['products'];
$stocks = $scenario['stocks'];
$events = $scenario['events'];
$audit = $scenario['audit'];
$stats = $scenario['stats'];
$patterns = $scenario['patterns'];
$solid = InventoryScenario::solid();
$json = $scenario['json'];
$phpVersion = PHP_VERSION;
?><!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Записник · Облік товарів — Лабораторна робота № 4</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet"
          integrity="sha384-T3c6CoIi6uLrA9TneNEoa7RxnatzjcDSCmG1MXxSR1GAsXEV/Dwwykc2MPK8M2HN" crossorigin="anonymous">
    <link href="css/style.css?v=1" rel="stylesheet">
</head>
<body>
<header>
    <nav class="navbar navbar-expand-md navbar-dark" style="background:#172033">
        <div class="container">
            <a class="navbar-brand" href="index.php">Записник · Облік товарів</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav"
                    aria-controls="mainNav" aria-expanded="false" aria-label="Відкрити меню">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="mainNav">
                <ul class="navbar-nav ms-auto">
                    <li class="nav-item"><a class="nav-link active" href="#architecture">Архітектура</a></li>
                    <li class="nav-item"><a class="nav-link" href="#patterns">Патерни</a></li>
                    <li class="nav-item"><a class="nav-link" href="#products">Товари</a></li>
                    <li class="nav-item"><a class="nav-link" href="#events">Події</a></li>
                </ul>
            </div>
        </div>
    </nav>
</header>

<main class="app-main container py-4 py-lg-5">
    <section class="hero-panel mb-4">
        <div class="row align-items-center g-3">
            <div class="col-lg-8">
                <h1 class="h3 mb-2">Лабораторна робота № 4: патерни розробки архітектури</h1>
                <p class="lead mb-0">Система обліку наявності товарів магазину на PHP <?= e($phpVersion) ?>:
                    ООП, принципи SOLID, Entity/Value Object, Factory Method, Repository + Strategy, Observer і Facade.</p>
            </div>
            <div class="col-lg-4 text-lg-end">
                <span class="badge text-bg-light text-dark px-3 py-2">Зінченко Кирило Русланович · КН01-25-М</span>
            </div>
        </div>
    </section>

    <section class="row g-3 mb-4">
        <div class="col-6 col-lg-3">
            <div class="stat-card card"><div class="card-body">
                <div class="value"><?= e($stats['products_count']) ?></div>
                <div class="text-secondary">Товарів у сховищі</div>
            </div></div>
        </div>
        <div class="col-6 col-lg-3">
            <div class="stat-card card"><div class="card-body">
                <div class="value"><?= e($stats['total_quantity']) ?> шт.</div>
                <div class="text-secondary">Загальний залишок</div>
            </div></div>
        </div>
        <div class="col-6 col-lg-3">
            <div class="stat-card card"><div class="card-body">
                <div class="value"><?= e(money($stats['value_uah'])) ?></div>
                <div class="text-secondary">Вартість залишків</div>
            </div></div>
        </div>
        <div class="col-6 col-lg-3">
            <div class="stat-card card"><div class="card-body">
                <div class="value"><?= e($stats['alerts_count']) ?> / <?= e($stats['audit_count']) ?></div>
                <div class="text-secondary">Попереджень / записів аудиту</div>
            </div></div>
        </div>
    </section>

    <section id="architecture" class="card section-card mb-4">
        <div class="card-body p-4">
            <h2 class="h4 mb-3">Архітектурна схема</h2>
            <div class="row g-3 align-items-stretch">
                <div class="col-md-6 col-lg-3">
                    <div class="arch-box">
                        <div class="arch-layer">Права доступу · Facade</div>
                        <div class="arch-title">InventoryService</div>
                        <div class="arch-classes">addProduct()<br>receive() / sell()<br>isAvailable()<br>setRepository()</div>
                    </div>
                </div>
                <div class="col-md-6 col-lg-3">
                    <div class="arch-box">
                        <div class="arch-layer">Контракти · Interfaces</div>
                        <div class="arch-title">Абстракції</div>
                        <div class="arch-classes">ProductFactoryInterface<br>ProductRepositoryInterface<br>InventoryObserverInterface</div>
                    </div>
                </div>
                <div class="col-md-6 col-lg-3">
                    <div class="arch-box">
                        <div class="arch-layer">Стратегії · Strategy</div>
                        <div class="arch-title">Репозиторії</div>
                        <div class="arch-classes">InMemoryProductRepository<br>JsonFileProductRepository<br>MySqlProductRepositoryStub</div>
                    </div>
                </div>
                <div class="col-md-6 col-lg-3">
                    <div class="arch-box">
                        <div class="arch-layer">Спостерігачі · Observer</div>
                        <div class="arch-title">Реакції</div>
                        <div class="arch-classes">LowStockAlertObserver<br>AuditLogObserver</div>
                    </div>
                </div>
            </div>
            <div class="arch-arrow">↓ ↑</div>
            <div class="row g-3">
                <div class="col-md-6">
                    <div class="arch-box">
                        <div class="arch-layer">Створення · Factory Method</div>
                        <div class="arch-title">Фабрики товарів</div>
                        <div class="arch-classes">AbstractProductFactory<br>ElectronicsProductFactory<br>FoodProductFactory · ProductFactoryRegistry</div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="arch-box">
                        <div class="arch-layer">Модель · Entity / Value Object</div>
                        <div class="arch-title">Товар і залишок</div>
                        <div class="arch-classes">Product (sku, name, category, priceKop, quantity, attributes[])<br>ProductStock (quantity, minQuantity, status)</div>
                    </div>
                </div>
            </div>
            <p class="table-note mt-3 mb-0">«Імпульс» запиту проходить Chain of Responsibility: <code>index.php → InventoryService → ProductFactory → Product → Repository → Observer</code> і повертається до викликача через <code>ProductStock</code> та журнали спостерігачів.</p>
        </div>
    </section>

    <section id="patterns" class="row g-3 mb-4">
        <div class="col-12">
            <h2 class="h4 mb-2">Патерни проєктування та принципи SOLID</h2>
        </div>
        <?php foreach ($patterns as $pattern): ?>
            <div class="col-md-6 col-xl-4">
                <div class="card pattern-card"><div class="card-body">
                    <div class="pattern-name"><?= e($pattern['name']) ?></div>
                    <div class="pattern-classes mb-2"><?= e($pattern['classes']) ?></div>
                    <p class="mb-0 small text-secondary"><?= e($pattern['purpose']) ?></p>
                </div></div>
            </div>
        <?php endforeach; ?>
        <div class="col-12">
            <div class="card section-card"><div class="card-body p-4">
                <h3 class="h6 mb-3">Дотримання принципів SOLID</h3>
                <div class="row g-3">
                    <?php foreach ($solid as $item): ?>
                        <div class="col-md-6 col-xl-4">
                            <div class="d-flex gap-2">
                                <span class="solid-badge"><?= e($item['key']) ?></span>
                                <div>
                                    <div class="fw-semibold"><?= e($item['name']) ?></div>
                                    <div class="small text-secondary"><?= e($item['text']) ?></div>
                                </div>
                            </div>
                        </div>
                    <?php endforeach; ?>
                </div>
            </div></div>
        </div>
    </section>

    <section id="products" class="card section-card mb-4">
        <div class="card-body p-4">
            <h2 class="h4 mb-1">Товари, створені фабриками</h2>
            <p class="table-note">Дані отримано з <code>JsonFileProductRepository</code> після виконання сценарію обліку.</p>
            <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                    <thead>
                    <tr>
                        <th>Артикул (SKU)</th>
                        <th>Назва</th>
                        <th>Категорія</th>
                        <th class="text-end">Ціна</th>
                        <th class="text-end">Залишок</th>
                        <th class="text-end">Вартість</th>
                        <th>Атрибути</th>
                    </tr>
                    </thead>
                    <tbody>
                    <?php foreach ($products as $product): ?>
                        <tr>
                            <td><code><?= e($product['sku']) ?></code></td>
                            <td><?= e($product['name']) ?></td>
                            <td><span class="badge text-bg-light border"><?= e($product['category']) ?></span></td>
                            <td class="text-end"><?= e(money($product['price_uah'])) ?></td>
                            <td class="text-end">
                                <?= e($product['quantity']) ?> шт.
                                <?php if ($product['quantity'] <= 3): ?>
                                    <span class="badge text-bg-danger ms-1">низький</span>
                                <?php endif; ?>
                            </td>
                            <td class="text-end"><?= e(money($product['total_uah'])) ?></td>
                            <td class="small text-secondary">
                                <?php
                                $chunks = [];
                                foreach ($product['attributes'] as $attrKey => $attrValue) {
                                    if (is_bool($attrValue)) {
                                        $attrValue = $attrValue ? 'так' : 'ні';
                                    }
                                    $chunks[] = $attrKey . ': ' . $attrValue;
                                }
                                echo e(implode('; ', $chunks));
                                ?>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
            <h3 class="h6 mt-4 mb-2">Залишки на складі (ProductStock)</h3>
            <div class="row g-2">
                <?php foreach ($stocks as $stock): ?>
                    <div class="col-md-6 col-xl-3">
                        <div class="border rounded-3 p-2 px-3 bg-light">
                            <div class="d-flex justify-content-between align-items-center gap-2">
                                <span class="fw-semibold small"><?= e($stock['name']) ?></span>
                                <span class="badge <?= $stock['status'] === 'У наявності' ? 'text-bg-success' : ($stock['status'] === 'Низький залишок' ? 'text-bg-warning' : 'text-bg-danger') ?>"><?= e($stock['status']) ?></span>
                            </div>
                            <div class="small text-secondary"><?= e($stock['sku']) ?> · <?= e($stock['quantity']) ?> шт. (мінімум <?= e($stock['min']) ?>)</div>
                        </div>
                    </div>
                <?php endforeach; ?>
            </div>
        </div>
    </section>

    <section id="events" class="row g-4 mb-4">
        <div class="col-lg-6">
            <div class="card section-card h-100"><div class="card-body p-4">
                <h2 class="h5 mb-3">Журнал подій Observer</h2>
                <div class="log-box mb-3" id="alertLog">
                    <?php foreach ($events as $line): ?>
                        <div class="alert-line"><?= e($line) ?></div>
                    <?php endforeach; ?>
                </div>
                <h3 class="h6 mb-2">AuditLogObserver</h3>
                <div class="log-box" id="auditLog">
                    <?php foreach ($audit as $line): ?>
                        <div><?= e($line) ?></div>
                    <?php endforeach; ?>
                </div>
            </div></div>
        </div>
        <div class="col-lg-6">
            <div class="card section-card h-100"><div class="card-body p-4">
                <h2 class="h5 mb-3">JSON-сховище <code><?= e($scenario['json_path']) ?></code></h2>
                <div class="code-box mb-3" id="jsonStorage"><?= e($json) ?></div>
                <h3 class="h6 mb-2">Кроки виконання сценарію</h3>
                <ol class="small text-secondary mb-0 ps-3">
                    <?php foreach ($scenario['steps'] as $step): ?>
                        <li><?= e($step) ?></li>
                    <?php endforeach; ?>
                </ol>
            </div></div>
        </div>
    </section>
</main>

<footer class="app-footer py-3">
    <div class="container text-center">
        <small>© Зінченко Кирило Русланович, група КН01-25-М</small>
    </div>
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"
        integrity="sha384-C6RzsynM9kWDrMNeT87bh95OGNyZPhcTNXj1NW7RuBCsyN/o0jlpcV8Qyq46cDfL" crossorigin="anonymous"></script>
</body>
</html>
