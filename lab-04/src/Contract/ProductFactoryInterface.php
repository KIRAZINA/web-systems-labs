<?php

declare(strict_types=1);

namespace Store\Contract;

use Store\Entity\Product;

/**
 * Абстрактна фабрика товарів (патерн Factory Method).
 * Кожна конкретна фабрика створює товари певної категорії з власним
 * набором специфічних атрибутів; завдяки цьому додавання нової категорії
 * не потребує зміни коду сервісу (принцип Open/Closed).
 */
interface ProductFactoryInterface
{
    /**
     * Повертає назву категорії товарів, яку створює фабрика.
     */
    public function getCategory(): string;

    /**
     * Створює товар за артикулом, назвою, ціною, початковою кількістю
     * та довільним масивом специфічних атрибутів із значеннями за замовчуванням.
     *
     * @param array<string, mixed> $attributes
     */
    public function create(
        string $sku,
        string $name,
        float $price,
        int $quantity = 0,
        array $attributes = []
    ): Product;
}
