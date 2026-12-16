<?php

declare(strict_types=1);

namespace Store\Factory;

use Store\Contract\ProductFactoryInterface;
use InvalidArgumentException;

/**
 * Реєстр фабрик товарів: дозволяє вибирати фабрику за категорією без зміни
 * залежностей сервісу (принцип Open/Closed, відкрита для розширення).
 */
final class ProductFactoryRegistry
{
    /** @var array<string, ProductFactoryInterface> */
    private array $factories = [];

    public function register(ProductFactoryInterface $factory): void
    {
        $this->factories[$factory->getCategory()] = $factory;
    }

    public function factoryFor(string $category): ProductFactoryInterface
    {
        if (!isset($this->factories[$category])) {
            throw new InvalidArgumentException(
                sprintf('Фабрику для категорії «%s» не зареєстровано.', $category)
            );
        }

        return $this->factories[$category];
    }

    /**
     * @return list<string>
     */
    public function categories(): array
    {
        return array_keys($this->factories);
    }
}
