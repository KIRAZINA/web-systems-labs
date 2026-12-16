<?php

declare(strict_types=1);

namespace Store\Observer;

use Store\Contract\InventoryObserverInterface;
use Store\Entity\Product;
use Store\Entity\ProductStock;

/**
 * Спостерігач «Попередження про низький залишок»: повідомляє, коли кількість
 * товару на складі стає меншою або дорівнює порогу (minQuantity).
 */
final class LowStockAlertObserver implements InventoryObserverInterface
{
    /** @var list<string> */
    private array $records = [];

    public function __construct(
        private readonly int $minQuantity = 3
    ) {
    }

    public function onStockChanged(Product $product, string $event, int $before, int $after): void
    {
        $stock = new ProductStock(
            $product->getSku(),
            $product->getName(),
            $after,
            $this->minQuantity
        );

        // Попередження не дублюємо при створенні товару з початковим залишком.
        if ($event === 'product.created' && $after > $this->minQuantity) {
            return;
        }

        // Попередження оновлюємо лише тоді, коли залишок став низьким
        // (був вищим за поріг або щойно з'явився), щоб не дублювати записи.
        if ($after > $this->minQuantity) {
            return;
        }
        if ($event !== 'product.created' && $before <= $this->minQuantity && $after > 0) {
            return;
        }

        if ($stock->isEmpty()) {
            $this->records[] = sprintf(
                'ALERT: товар «%s» (%s) відсутній на складі (0 шт.)',
                $product->getName(),
                $product->getSku()
            );

            return;
        }

        if ($stock->isLow()) {
            $this->records[] = sprintf(
                'ALERT: низький залишок товару «%s» (%s) — %d шт. (мінімум %d)',
                $product->getName(),
                $product->getSku(),
                $after,
                $this->minQuantity
            );
        }
    }

    public function getName(): string
    {
        return 'LowStockAlertObserver';
    }

    public function getRecords(): array
    {
        return $this->records;
    }

    public function getMinQuantity(): int
    {
        return $this->minQuantity;
    }
}
