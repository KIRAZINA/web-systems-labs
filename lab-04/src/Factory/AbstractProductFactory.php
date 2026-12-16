<?php

declare(strict_types=1);

namespace Store\Factory;

use Store\Contract\ProductFactoryInterface;
use Store\Entity\Product;
use InvalidArgumentException;

/**
 * Абстрактна фабрика товарів (Abstract Factory / Factory Method).
 * Конкретні фабрики визначають категорію, обов'язкові атрибути та значення
 * за замовчуванням; нові категорії додаються без зміни сервісу обліку.
 */
abstract class AbstractProductFactory implements ProductFactoryInterface
{
    /**
     * Назва категорії товарів, яку створює фабрика.
     */
    abstract protected function category(): string;

    /**
     * Атрибути зі значеннями за замовчуванням.
     *
     * @return array<string, mixed>
     */
    abstract protected function defaults(): array;

    /**
     * Атрибути, які обов'язково має передати викликач (можуть бути виведені з інших).
     *
     * @return list<string>
     */
    abstract protected function requiredAttributes(): array;

    /**
     * Правила перетворення вхідних атрибутів (наприклад, гарантія у місяцях).
     *
     * @param array<string, mixed> $attributes
     * @return array<string, mixed>
     */
    protected function prepareAttributes(array $attributes): array
    {
        return $attributes;
    }

    public function getCategory(): string
    {
        return $this->category();
    }

    public function create(
        string $sku,
        string $name,
        float $price,
        int $quantity = 0,
        array $attributes = []
    ): Product {
        if ($price <= 0) {
            throw new InvalidArgumentException('Ціна товару має бути більшою за нуль.');
        }

        $merged = array_merge($this->defaults(), $this->prepareAttributes($attributes));
        foreach ($this->requiredAttributes() as $required) {
            if (!array_key_exists($required, $merged) || $merged[$required] === '' || $merged[$required] === null) {
                throw new InvalidArgumentException(
                    sprintf('Для категорії «%s» обов\'язковий атрибут «%s».', $this->category(), $required)
                );
            }
        }

        return new Product($sku, $name, $this->category(), (int) round($price * 100), $quantity, $merged);
    }
}
