<?php

declare(strict_types=1);

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/**
 * Eloquent-модель таблиці notes бази даних notes_app.
 * Eloquent автоматично керує полями created_at і updated_at (TIMESTAMP).
 */
class Note extends Model
{
    public const CATEGORIES = [
        'work' => 'Робота',
        'study' => 'Навчання',
        'home' => 'Дім',
        'ideas' => 'Ідеї',
    ];

    public const IMPORTANCE_LABELS = [
        'important' => 'Важлива',
        'ordinary' => 'Звичайна',
    ];

    protected $table = 'notes';

    protected $fillable = ['title', 'text', 'category', 'importance'];

    /**
     * @param array<string, mixed> $row
     * @return array<string, mixed>
     */
    public static function toFrontendArray(array $row): array
    {
        $category = (string) ($row['category'] ?? 'study');
        $importance = (string) ($row['importance'] ?? 'ordinary');
        $createdAt = (string) ($row['created_at'] ?? '');
        $date = $createdAt !== '' && strtotime($createdAt) !== false
            ? date('d.m.Y', (int) strtotime($createdAt))
            : date('d.m.Y');

        return [
            'id' => (string) ($row['id'] ?? ''),
            'title' => (string) ($row['title'] ?? ''),
            'text' => (string) ($row['text'] ?? ''),
            'category' => $category,
            'category_label' => self::CATEGORIES[$category] ?? 'Навчання',
            'importance' => $importance,
            'importance_label' => self::IMPORTANCE_LABELS[$importance] ?? 'Звичайна',
            'date' => $date,
            'created_at' => $createdAt,
        ];
    }

    /**
     * @return array<string, mixed>
     */
    public function toFrontend(): array
    {
        return self::toFrontendArray($this->toArray());
    }
}
