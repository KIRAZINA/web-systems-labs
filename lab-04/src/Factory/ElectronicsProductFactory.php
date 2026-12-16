<?php

declare(strict_types=1);

namespace Store\Factory;

/**
 * Фабрика товарів категорії «Електроніка».
 * Специфічні атрибути: гарантія (місяців), напруга живлення (В), колір, виробник.
 */
final class ElectronicsProductFactory extends AbstractProductFactory
{
    protected function category(): string
    {
        return 'Електроніка';
    }

    protected function defaults(): array
    {
        return [
            'warranty_months' => 24,
            'voltage' => 220,
            'color' => 'Чорний',
            'manufacturer' => 'Generic',
        ];
    }

    protected function requiredAttributes(): array
    {
        return ['manufacturer'];
    }

    protected function prepareAttributes(array $attributes): array
    {
        if (isset($attributes['warranty_months'])) {
            $attributes['warranty_months'] = max(1, (int) $attributes['warranty_months']);
        }
        if (!isset($attributes['warranty_years'])) {
            $attributes['warranty_years'] = round(((int) ($attributes['warranty_months'] ?? 24)) / 12, 1);
        }

        return $attributes;
    }
}
