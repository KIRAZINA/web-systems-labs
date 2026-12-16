<?php

declare(strict_types=1);

namespace Store\Repository;

use Store\Contract\ProductRepositoryInterface;
use Store\Entity\Product;

/**
 * Репозиторій товарів у оперативній пам'яті (Strategy: швидке «сховище»
 * для демонстрацій та тестів; дані зникають після завершення запиту).
 */
final class InMemoryProductRepository implements ProductRepositoryInterface
{
    /** @var array<string, Product> */
    private array $products = [];

    public function save(Product $product): void
    {
        $this->products[$product->getSku()] = $product;
    }

    public function findBySku(string $sku): ?Product
    {
        return $this->products[$sku] ?? null;
    }

    public function findAll(): array
    {
        $products = array_values($this->products);
        usort($products, static fn (Product $a, Product $b): int => strcmp($a->getSku(), $b->getSku()));

        return $products;
    }

    public function deleteBySku(string $sku): bool
    {
        if (!isset($this->products[$sku])) {
            return false;
        }
        unset($this->products[$sku]);

        return true;
    }

    /**
     * @return list<string>
     */
    public function getLog(): array
    {
        return ['InMemoryProductRepository: операції виконуються лише в пам’яті процесу.'];
    }
}
