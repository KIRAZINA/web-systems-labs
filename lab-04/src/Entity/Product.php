<?php

declare(strict_types=1);

namespace Store\Entity;

use InvalidArgumentException;

/**
 * Сутність «Товар» (Entity) з підтримкою довільних динамічних атрибутів.
 * Ціна зберігається в копійках (int), щоб уникнути похибок обчислень із float.
 */
final class Product
{
    private const MIN_PRICE_KOP = 1;

    /** @var array<string, mixed> */
    private array $attributes;

    /**
     * @param array<string, mixed> $attributes специфічні атрибути категорії
     */
    public function __construct(
        private readonly string $sku,
        private readonly string $name,
        private readonly string $category,
        private readonly int $priceKop,
        private int $quantity,
        array $attributes = []
    ) {
        if (trim($sku) === '') {
            throw new InvalidArgumentException('Артикул (SKU) не може бути порожнім.');
        }
        if (trim($name) === '') {
            throw new InvalidArgumentException('Назва товару не може бути порожньою.');
        }
        if ($priceKop < self::MIN_PRICE_KOP) {
            throw new InvalidArgumentException('Ціна товару має бути більшою за нуль.');
        }
        if ($quantity < 0) {
            throw new InvalidArgumentException('Кількість товару не може бути від\'ємною.');
        }

        $this->attributes = $attributes;
    }

    public function getSku(): string
    {
        return $this->sku;
    }

    public function getName(): string
    {
        return $this->name;
    }

    public function getCategory(): string
    {
        return $this->category;
    }

    public function getPriceKop(): int
    {
        return $this->priceKop;
    }

    public function getPrice(): float
    {
        return $this->priceKop / 100;
    }

    public function getQuantity(): int
    {
        return $this->quantity;
    }

    /**
     * Змінює кількість на складі; повертає попереднє значення.
     */
    public function changeQuantity(int $delta): int
    {
        $before = $this->quantity;
        $after = $before + $delta;
        if ($after < 0) {
            throw new InvalidArgumentException(
                sprintf('Недостатньо товару %s на складі: залишок %d, потрібно %d.', $this->sku, $before, -$delta)
            );
        }
        $this->quantity = $after;

        return $before;
    }

    public function hasAttribute(string $name): bool
    {
        return array_key_exists($name, $this->attributes);
    }

    public function getAttribute(string $name, mixed $default = null): mixed
    {
        return $this->attributes[$name] ?? $default;
    }

    /**
     * @param array<string, mixed> $attributes
     */
    public function setAttributes(array $attributes): void
    {
        $this->attributes = array_merge($this->attributes, $attributes);
    }

    /**
     * @return array<string, mixed>
     */
    public function getAttributes(): array
    {
        return $this->attributes;
    }

    public function getTotalValueKop(): int
    {
        return $this->priceKop * $this->quantity;
    }

    /**
     * @return array<string, mixed>
     */
    public function toArray(): array
    {
        return [
            'sku' => $this->sku,
            'name' => $this->name,
            'category' => $this->category,
            'price_kop' => $this->priceKop,
            'quantity' => $this->quantity,
            'attributes' => $this->attributes,
        ];
    }

    /**
     * @param array<string, mixed> $data
     */
    public static function fromArray(array $data): self
    {
        return new self(
            (string) ($data['sku'] ?? ''),
            (string) ($data['name'] ?? ''),
            (string) ($data['category'] ?? 'general'),
            (int) ($data['price_kop'] ?? 0),
            (int) ($data['quantity'] ?? 0),
            is_array($data['attributes'] ?? null) ? $data['attributes'] : []
        );
    }
}
