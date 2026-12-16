<?php

declare(strict_types=1);

namespace Store\Repository;

use RuntimeException;
use Store\Contract\ProductRepositoryInterface;
use Store\Entity\Product;

/**
 * Репозиторій товарів у JSON-файлі (Strategy: файлове сховище).
 * Формат файлу: { "products": [ { "sku": ..., "name": ..., ... } ], "meta": {...} }.
 */
final class JsonFileProductRepository implements ProductRepositoryInterface
{
    public function __construct(
        private readonly string $filePath
    ) {
    }

    public function save(Product $product): void
    {
        $data = $this->read();
        $data['products'][$product->getSku()] = $product->toArray();
        $data['meta'] = [
            'updated_at' => date(DATE_ATOM),
            'storage' => 'JsonFileProductRepository',
            'products_count' => count($data['products']),
        ];
        $this->write($data);
    }

    public function findBySku(string $sku): ?Product
    {
        $data = $this->read();
        if (!isset($data['products'][$sku])) {
            return null;
        }

        return Product::fromArray($data['products'][$sku]);
    }

    public function findAll(): array
    {
        $data = $this->read();
        $products = [];
        foreach ($data['products'] as $row) {
            if (is_array($row)) {
                $products[] = Product::fromArray($row);
            }
        }
        usort($products, static fn (Product $a, Product $b): int => strcmp($a->getSku(), $b->getSku()));

        return $products;
    }

    public function deleteBySku(string $sku): bool
    {
        $data = $this->read();
        if (!isset($data['products'][$sku])) {
            return false;
        }
        unset($data['products'][$sku]);
        $data['meta']['products_count'] = count($data['products']);
        $this->write($data);

        return true;
    }

    public function getFilePath(): string
    {
        return $this->filePath;
    }

    public function getRawJson(): string
    {
        return (string) file_get_contents($this->filePath);
    }

    /**
     * @return array{products: array<string, array<string, mixed>>, meta: array<string, mixed>}
     */
    private function read(): array
    {
        if (!is_file($this->filePath)) {
            return ['products' => [], 'meta' => []];
        }
        $raw = file_get_contents($this->filePath);
        if ($raw === false || trim($raw) === '') {
            return ['products' => [], 'meta' => []];
        }
        $decoded = json_decode($raw, true);
        if (!is_array($decoded)) {
            throw new RuntimeException('Пошкоджений JSON-файл сховища: ' . $this->filePath);
        }
        $products = $decoded['products'] ?? [];
        if (!is_array($products)) {
            $products = [];
        }
        $normalized = [];
        foreach ($products as $sku => $row) {
            if (is_array($row)) {
                $normalized[(string) ($row['sku'] ?? $sku)] = $row;
            }
        }

        return [
            'products' => $normalized,
            'meta' => is_array($decoded['meta'] ?? null) ? $decoded['meta'] : [],
        ];
    }

    /**
     * @param array<string, mixed> $data
     */
    private function write(array $data): void
    {
        $directory = dirname($this->filePath);
        if (!is_dir($directory) && !mkdir($directory, 0775, true) && !is_dir($directory)) {
            throw new RuntimeException('Не вдалося створити каталог сховища: ' . $directory);
        }
        $json = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        if ($json === false || file_put_contents($this->filePath, $json . PHP_EOL, LOCK_EX) === false) {
            throw new RuntimeException('Не вдалося записати JSON-сховище: ' . $this->filePath);
        }
    }
}
