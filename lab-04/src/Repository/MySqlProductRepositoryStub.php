<?php

declare(strict_types=1);

namespace Store\Repository;

use LogicException;
use Store\Contract\ProductRepositoryInterface;
use Store\Entity\Product;

/**
 * Заглушка репозиторію для бази даних MySQL/MariaDB (Strategy: БД).
 * Демонструє можливість заміни сховища без зміни сервісу; реалізація SQL
 * буде додана на наступних лабораторних роботах (PHP + MySQL).
 */
final class MySqlProductRepositoryStub implements ProductRepositoryInterface
{
    public function __construct(
        private readonly string $dsn = 'mysql:host=127.0.0.1;dbname=store;charset=utf8mb4',
        private readonly string $table = 'products'
    ) {
    }

    public function save(Product $product): void
    {
        throw new LogicException('MySqlProductRepositoryStub: SQL-реалізація ще не підключена (PDO + таблиця ' . $this->table . ').');
    }

    public function findBySku(string $sku): ?Product
    {
        return null;
    }

    public function findAll(): array
    {
        return [];
    }

    public function deleteBySku(string $sku): bool
    {
        return false;
    }

    public function getDsn(): string
    {
        return $this->dsn;
    }
}
