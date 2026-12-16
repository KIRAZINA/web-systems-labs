<?php

declare(strict_types=1);

namespace Store\Entity;

/**
 * Значення (Value Object): знімок залишку одного товару на складі.
 * Незмінний об'єкт, що зберігає артикул, назву та кількість на певний момент.
 */
final class ProductStock
{
    public function __construct(
        private readonly string $sku,
        private readonly string $name,
        private readonly int $quantity,
        private readonly int $minQuantity = 3
    ) {
    }

    public function getSku(): string
    {
        return $this->sku;
    }

    public function getName(): string
    {
        return $this->name;
    }

    public function getQuantity(): int
    {
        return $this->quantity;
    }

    public function getMinQuantity(): int
    {
        return $this->minQuantity;
    }

    public function isEmpty(): bool
    {
        return $this->quantity === 0;
    }

    public function isLow(): bool
    {
        return $this->quantity > 0 && $this->quantity <= $this->minQuantity;
    }

    public function getStatus(): string
    {
        if ($this->isEmpty()) {
            return 'Немає в наявності';
        }

        return $this->isLow() ? 'Низький залишок' : 'У наявності';
    }

    /**
     * @return array{sku: string, name: string, quantity: int, min: int, status: string}
     */
    public function toArray(): array
    {
        return [
            'sku' => $this->sku,
            'name' => $this->name,
            'quantity' => $this->quantity,
            'min' => $this->minQuantity,
            'status' => $this->getStatus(),
        ];
    }

    public static function fromProduct(Product $product, int $minQuantity = 3): self
    {
        return new self($product->getSku(), $product->getName(), $product->getQuantity(), $minQuantity);
    }
}
