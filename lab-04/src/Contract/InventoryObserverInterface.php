<?php

declare(strict_types=1);

namespace Store\Contract;

use Store\Entity\Product;

/**
 * Інтерфейс спостерігача (патерн Observer).
 * Сервіс обліку повідомляє всіх підписників про зміну кількості товару,
 * не знаючи, які саме дії вони виконують.
 */
interface InventoryObserverInterface
{
    /**
     * @param string $event     одна з подій: product.created, stock.received, stock.sold
     */
    public function onStockChanged(Product $product, string $event, int $before, int $after): void;

    public function getName(): string;

    /**
     * Повертає записи спостерігача (журнал або перелік попереджень).
     *
     * @return list<string>
     */
    public function getRecords(): array;
}
