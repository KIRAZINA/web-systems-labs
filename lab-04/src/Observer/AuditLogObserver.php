<?php

declare(strict_types=1);

namespace Store\Observer;

use Store\Contract\InventoryObserverInterface;
use Store\Entity\Product;

/**
 * Спостерігач «Аудит»: фіксує кожну зміну залишку в журналі операцій.
 * Додає в рядок коду операції (R — надходження, S — продаж, N — створення)
 * кількість до/після та код операції для подальшого аудиту.
 */
final class AuditLogObserver implements InventoryObserverInterface
{
    /** @var list<string> */
    private array $records = [];

    /**
     * Повертає позначку операції для журналу.
     */
    private function codeForEvent(string $event): string
    {
        return match ($event) {
            'stock.received' => 'R',
            'stock.sold' => 'S',
            'product.created' => 'N',
            default => '?',
        };
    }

    /**
     * @param list<string> $extra
     */
    public function record(string $line, array $extra = []): void
    {
        $this->records[] = $line;
        foreach ($extra as $item) {
            $this->records[] = $item;
        }
    }

    public function onStockChanged(Product $product, string $event, int $before, int $after): void
    {
        $code = $this->codeForEvent($event);
        $delta = $after - $before;
        $sign = $delta > 0 ? '+' : '';
        $this->records[] = sprintf(
            '[%s %s] %s (%s): %d → %d (%s%d)',
            date('H:i:s'),
            $code,
            $product->getName(),
            $product->getSku(),
            $before,
            $after,
            $sign,
            $delta
        );
    }

    public function getName(): string
    {
        return 'AuditLogObserver';
    }

    public function getRecords(): array
    {
        return $this->records;
    }
}
