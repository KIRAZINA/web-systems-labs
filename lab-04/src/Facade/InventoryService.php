<?php

declare(strict_types=1);

namespace Store\Facade;

use InvalidArgumentException;
use Store\Contract\InventoryObserverInterface;
use Store\Contract\ProductRepositoryInterface;
use Store\Entity\Product;
use Store\Entity\ProductStock;

/**
 * Фасад сервісу обліку товарів (Facade / Service Layer).
 * Єдина точка входу для роботи з товарами: створення, надходження, продаж,
 * перевірка наявності, зміна сховища та підписка спостерігачів.
 * Сервіс залежить лише від інтерфейсів (Dependency Inversion).
 */
final class InventoryService
{
    private const LOW_STOCK_MIN = 3;
    private const MAX_QTY_PER_OPERATION = 10000;

    /** @var list<InventoryObserverInterface> */
    private array $observers = [];

    public function __construct(
        private ProductRepositoryInterface $repository
    ) {
    }

    public function addProduct(Product $product): Product
    {
        $this->repository->save($product);
        $this->notify($product, 'product.created', 0, $product->getQuantity());

        return $product;
    }

    public function receive(string $sku, int $quantity): Product
    {
        $this->assertPositiveQuantity($quantity);
        $product = $this->requireProduct($sku);
        $before = $product->changeQuantity($quantity);
        $this->repository->save($product);
        $this->notify($product, 'stock.received', $before, $product->getQuantity());

        return $product;
    }

    public function sell(string $sku, int $quantity): Product
    {
        $this->assertPositiveQuantity($quantity);
        $product = $this->requireProduct($sku);
        $before = $product->changeQuantity(-$quantity);
        $this->repository->save($product);
        $this->notify($product, 'stock.sold', $before, $product->getQuantity());

        return $product;
    }

    public function isAvailable(string $sku, int $quantity = 1): bool
    {
        $product = $this->repository->findBySku($sku);

        return $product !== null && $product->getQuantity() >= $quantity;
    }

    public function getStock(string $sku): ProductStock
    {
        return ProductStock::fromProduct($this->requireProduct($sku), self::LOW_STOCK_MIN);
    }

    /**
     * @return list<Product>
     */
    public function findAll(): array
    {
        return $this->repository->findAll();
    }

    /**
     * @return list<ProductStock>
     */
    public function getStocks(): array
    {
        return array_map(
            static fn (Product $product): ProductStock => ProductStock::fromProduct($product, self::LOW_STOCK_MIN),
            $this->repository->findAll()
        );
    }

    public function setRepository(ProductRepositoryInterface $repository): void
    {
        $this->repository = $repository;
    }

    public function getRepository(): ProductRepositoryInterface
    {
        return $this->repository;
    }

    public function attach(InventoryObserverInterface $observer): void
    {
        $this->observers[] = $observer;
    }

    /**
     * Загальна вартість залишків на складі в копійках.
     */
    public function getInventoryValueKop(): int
    {
        $total = 0;
        foreach ($this->repository->findAll() as $product) {
            $total += $product->getTotalValueKop();
        }

        return $total;
    }

    private function requireProduct(string $sku): Product
    {
        $product = $this->repository->findBySku($sku);
        if ($product === null) {
            throw new InvalidArgumentException(sprintf('Товар із артикулом «%s» не знайдено.', $sku));
        }

        return $product;
    }

    private function assertPositiveQuantity(int $quantity): void
    {
        if ($quantity <= 0 || $quantity > self::MAX_QTY_PER_OPERATION) {
            throw new InvalidArgumentException('Кількість операції має бути в межах від 1 до 10000.');
        }
    }

    private function notify(Product $product, string $event, int $before, int $after): void
    {
        foreach ($this->observers as $observer) {
            $observer->onStockChanged($product, $event, $before, $after);
        }
    }
}
