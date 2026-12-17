<?php

declare(strict_types=1);

namespace App\Storage;

use RuntimeException;

/**
 * Файлове JSON-сховище заміток (storage/notes.json).
 * Клас відповідає лише за читання та атомарний запис даних,
 * тому його можна замінити на БД-сховище без зміни контролера.
 */
final class NoteFileStorage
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

    public function __construct(
        private readonly string $filePath
    ) {
    }

    public function getFilePath(): string
    {
        return $this->filePath;
    }

    /**
     * Повертає всі замітки, впорядковані за датою створення (новіші — перші).
     *
     * @return list<array<string, mixed>>
     */
    public function all(): array
    {
        $notes = $this->read();
        usort($notes, static function (array $a, array $b): int {
            return strcmp((string) ($b['created_at'] ?? ''), (string) ($a['created_at'] ?? ''));
        });

        return $notes;
    }

    /**
     * @return list<array<string, mixed>>
     */
    public function findByFilter(string $filter): array
    {
        $notes = $this->all();
        if ($filter === 'important' || $filter === 'ordinary') {
            return array_values(array_filter(
                $notes,
                static fn (array $note): bool => ($note['importance'] ?? 'ordinary') === $filter
            ));
        }

        return $notes;
    }

    /**
     * @return array<string, mixed>|null
     */
    public function find(string $id): ?array
    {
        foreach ($this->read() as $note) {
            if ((string) ($note['id'] ?? '') === $id) {
                return $note;
            }
        }

        return null;
    }

    /**
     * Створює нову замітку з унікальним id та зберігає її у файлі.
     *
     * @param array{title: string, text: string, category: string, importance: string} $data
     * @return array<string, mixed>
     */
    public function add(array $data): array
    {
        $notes = $this->read();
        $maxNumber = 0;
        foreach ($notes as $note) {
            if (preg_match('/^n(\d+)$/', (string) ($note['id'] ?? ''), $matches)) {
                $maxNumber = max($maxNumber, (int) $matches[1]);
            }
        }
        $nextId = 'n' . ($maxNumber + 1);

        $now = new \DateTimeImmutable('now');
        $note = [
            'id' => $nextId,
            'title' => $data['title'],
            'text' => $data['text'],
            'category' => $data['category'],
            'importance' => $data['importance'],
            'date' => $now->format('d.m.Y'),
            'created_at' => $now->format(DATE_ATOM),
        ];
        $notes[] = $note;
        $this->write($notes);

        return $note;
    }

    public function remove(string $id): bool
    {
        $notes = $this->read();
        $filtered = array_values(array_filter(
            $notes,
            static fn (array $note): bool => (string) ($note['id'] ?? '') !== $id
        ));
        if (count($filtered) === count($notes)) {
            return false;
        }
        $this->write($filtered);

        return true;
    }

    public function count(): int
    {
        return count($this->read());
    }

    /**
     * @return list<array<string, mixed>>
     */
    private function read(): array
    {
        if (!is_file($this->filePath)) {
            return [];
        }
        $raw = file_get_contents($this->filePath);
        if ($raw === false || trim($raw) === '') {
            return [];
        }
        $decoded = json_decode($raw, true);
        if (!is_array($decoded)) {
            throw new RuntimeException('Пошкоджений JSON-файл сховища заміток: ' . $this->filePath);
        }
        $notes = $decoded['notes'] ?? $decoded;
        if (!is_array($notes)) {
            return [];
        }
        $result = [];
        foreach ($notes as $note) {
            if (is_array($note) && isset($note['id'])) {
                $result[] = $note;
            }
        }

        return $result;
    }

    /**
     * @param list<array<string, mixed>> $notes
     */
    private function write(array $notes): void
    {
        $directory = dirname($this->filePath);
        if (!is_dir($directory) && !mkdir($directory, 0775, true) && !is_dir($directory)) {
            throw new RuntimeException('Не вдалося створити каталог сховища: ' . $directory);
        }
        $payload = [
            'notes' => $notes,
            'meta' => [
                'updated_at' => date(DATE_ATOM),
                'storage' => 'NoteFileStorage',
                'notes_count' => count($notes),
            ],
        ];
        $json = json_encode($payload, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        if ($json === false || file_put_contents($this->filePath, $json . PHP_EOL, LOCK_EX) === false) {
            throw new RuntimeException('Не вдалося записати JSON-сховище: ' . $this->filePath);
        }
    }
}
