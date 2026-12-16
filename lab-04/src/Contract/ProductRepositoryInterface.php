<?php

declare(strict_types=1);

namespace Store\Contract;

use Store\Entity\Product;

/**
 * Абстракція сховища товарів (патерн Repository, Dependency Inversion).
 * Сервіс обліку знає лише цей інтерфейс і не залежить від конкретної
 * реалізації: оперативної пам'яті, JSON-файлу або бази даних.
 */
interface ProductRepositoryInterface
{
    /**
     * Зберігає товар у сховищі (створює новий або оновлює наявний).
     */
    public function save(Product $product): void;

    /**
     * Знаходить товар за артикулом (SKU) або повертає null.
     */
    public function findBySku(string $sku): ?Product;

    /**
     * Повертає всі товари сховища, впорядковані за артикулом.
     *
     * @return list<Product>
     */
    public function findAll(): array;

    /**
     * Видаляє товар за артикулом; повертає true, якщо товар існував.
     */
    public function deleteBySku(string $sku): bool;
}
