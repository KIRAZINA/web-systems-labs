<?php

declare(strict_types=1);

namespace Store\Factory;

/**
 * Фабрика товарів категорії «Продукти».
 * Специфічні атрибути: вага (грами), термін придатності (днів), умови зберігання.
 */
final class FoodProductFactory extends AbstractProductFactory
{
    protected function category(): string
    {
        return 'Продукти';
    }

    protected function defaults(): array
    {
        return [
            'weight_grams' => 500,
            'shelf_life_days' => 30,
            'storage' => 'Кімнатна температура',
        ];
    }

    protected function requiredAttributes(): array
    {
        return ['weight_grams'];
    }

    protected function prepareAttributes(array $attributes): array
    {
        if (isset($attributes['weight_grams'])) {
            $attributes['weight_grams'] = max(1, (int) $attributes['weight_grams']);
        }
        if (!isset($attributes['organic'])) {
            $attributes['organic'] = false;
        }

        return $attributes;
    }
}
