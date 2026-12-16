<?php

declare(strict_types=1);

namespace App\Controller;

use App\Storage\NoteFileStorage;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;

/**
 * REST/command контролер API «Записника».
 * GET /api/notes — список заміток (з фільтром ?filter=all|important|ordinary);
 * POST /api/add — додавання замітки з FormData або JSON;
 * POST /api/remove — видалення замітки за id.
 * Відповіді POST повертають масив JSON-команд для front-end частини.
 */
final class NotesApiController
{
    public function __construct(
        private readonly NoteFileStorage $storage
    ) {
    }

    public function index(Request $request, Response $response): Response
    {
        $filter = strtolower(trim((string) ($request->getQueryParams()['filter'] ?? 'all')));
        if (!in_array($filter, ['all', 'important', 'ordinary'], true)) {
            $filter = 'all';
        }
        $notes = $this->storage->findByFilter($filter);
        $payload = [
            'filter' => $filter,
            'count' => count($notes),
            'total' => $this->storage->count(),
            'notes' => array_map([$this, 'presentNote'], $notes),
        ];

        return $this->json($response, $payload, 200);
    }

    public function add(Request $request, Response $response): Response
    {
        $data = $this->extractData($request);
        $title = trim((string) ($data['title'] ?? ''));
        $text = trim((string) ($data['text'] ?? ''));
        $category = trim((string) ($data['category'] ?? 'study'));
        $importance = trim((string) ($data['importance'] ?? ''));
        if ($importance === '') {
            $flag = $data['isImportant'] ?? $data['important'] ?? false;
            $importance = ((string) $flag === '1' || $flag === true || $flag === 'true') ? 'important' : 'ordinary';
        }

        $errors = [];
        if ($title === '') {
            $errors['title'] = 'Введіть назву замітки.';
        } elseif (mb_strlen($title) > 120) {
            $errors['title'] = 'Назва замітки не може бути довшою за 120 символів.';
        }
        if ($text === '') {
            $errors['text'] = 'Введіть текст замітки.';
        } elseif (mb_strlen($text) > 2000) {
            $errors['text'] = 'Текст замітки не може бути довшим за 2000 символів.';
        }
        if (!array_key_exists($category, NoteFileStorage::CATEGORIES)) {
            $category = 'study';
        }
        if (!array_key_exists($importance, NoteFileStorage::IMPORTANCE_LABELS)) {
            $importance = 'ordinary';
        }
        if ($errors !== []) {
            return $this->json($response, [
                'status' => 'error',
                'errors' => $errors,
                'commands' => [[
                    'action' => 'show-toast',
                    'message' => reset($errors) ?: 'Помилка валідації форми',
                    'variant' => 'warning',
                ]],
            ], 422);
        }

        $note = $this->storage->add([
            'title' => $title,
            'text' => $text,
            'category' => $category,
            'importance' => $importance,
        ]);
        $note = $this->presentNote($note);

        return $this->json($response, [
            'status' => 'ok',
            'commands' => [
                ['action' => 'add-element', 'note' => $note],
                ['action' => 'update-counter'],
                ['action' => 'show-toast', 'message' => 'Замітку «' . $note['title'] . '» додано (id ' . $note['id'] . ')', 'variant' => 'success'],
            ],
        ], 201);
    }

    public function remove(Request $request, Response $response): Response
    {
        $data = $this->extractData($request);
        $id = trim((string) ($data['id'] ?? $data['element'] ?? ''));
        if ($id === '') {
            return $this->json($response, [
                'status' => 'error',
                'errors' => ['id' => 'Не передано ідентифікатор замітки.'],
                'commands' => [[
                    'action' => 'show-toast',
                    'message' => 'Не передано ідентифікатор замітки',
                    'variant' => 'warning',
                ]],
            ], 422);
        }

        $note = $this->storage->find($id);
        if ($note === null || !$this->storage->remove($id)) {
            return $this->json($response, [
                'status' => 'error',
                'errors' => ['id' => 'Замітку не знайдено.'],
                'commands' => [[
                    'action' => 'show-toast',
                    'message' => 'Замітку #' . $id . ' не знайдено',
                    'variant' => 'warning',
                ]],
            ], 404);
        }

        return $this->json($response, [
            'status' => 'ok',
            'commands' => [
                ['action' => 'remove-element', 'element' => $id],
                ['action' => 'update-counter'],
                ['action' => 'show-toast', 'message' => 'Замітку #' . $id . ' видалено', 'variant' => 'danger'],
            ],
        ], 200);
    }

    /**
     * @param array<string, mixed> $note
     * @return array<string, mixed>
     */
    private function presentNote(array $note): array
    {
        $category = (string) ($note['category'] ?? 'study');
        $importance = (string) ($note['importance'] ?? 'ordinary');

        return [
            'id' => (string) ($note['id'] ?? ''),
            'title' => (string) ($note['title'] ?? ''),
            'text' => (string) ($note['text'] ?? ''),
            'category' => $category,
            'category_label' => NoteFileStorage::CATEGORIES[$category] ?? 'Навчання',
            'importance' => $importance,
            'importance_label' => NoteFileStorage::IMPORTANCE_LABELS[$importance] ?? 'Звичайна',
            'date' => (string) ($note['date'] ?? date('d.m.Y')),
            'created_at' => (string) ($note['created_at'] ?? ''),
        ];
    }

    /**
     * @return array<string, mixed>
     */
    private function extractData(Request $request): array
    {
        $parsed = $request->getParsedBody();
        if (is_array($parsed) && $parsed !== []) {
            return $parsed;
        }
        $raw = (string) $request->getBody();
        if (trim($raw) === '') {
            return [];
        }
        $decoded = json_decode($raw, true);
        if (is_array($decoded)) {
            return $decoded;
        }
        parse_str($raw, $form);
        if (is_array($form) && $form !== []) {
            return $form;
        }

        return $request->getQueryParams();
    }

    /**
     * @param array<string, mixed>|list<mixed> $payload
     */
    private function json(Response $response, array $payload, int $status): Response
    {
        $response->getBody()->write(json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
        return $response
            ->withStatus($status)
            ->withHeader('Content-Type', 'application/json; charset=utf-8')
            ->withHeader('Cache-Control', 'no-store, no-cache, must-revalidate')
            ->withHeader('Pragma', 'no-cache');
    }
}
