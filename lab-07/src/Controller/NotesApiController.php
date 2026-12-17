<?php

declare(strict_types=1);

namespace App\Controller;

use App\Models\Note;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;

/**
 * REST/command контролер API «Записника» на базі Eloquent ORM.
 * GET /api/notes — список заміток з MySQL (фільтр ?filter=all|important|ordinary);
 * POST /api/add — додавання замітки (FormData або JSON) через Note::create();
 * POST /api/remove — видалення замітки за числовим id через Note::find($id)->delete();
 * POST /api/toggle-importance — перемикання важливості замітки.
 */
final class NotesApiController
{
    public function index(Request $request, Response $response): Response
    {
        $filter = strtolower(trim((string) ($request->getQueryParams()['filter'] ?? 'all')));
        if (!in_array($filter, ['all', 'important', 'ordinary'], true)) {
            $filter = 'all';
        }

        $query = Note::query()->orderByDesc('created_at')->orderByDesc('id');
        if ($filter !== 'all') {
            $query->where('importance', $filter);
        }
        $notes = array_map(static fn (Note $note): array => Note::toFrontendArray($note->toArray()), $query->get()->all());

        return $this->json($response, [
            'filter' => $filter,
            'count' => count($notes),
            'total' => Note::query()->count(),
            'notes' => $notes,
        ], 200);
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
        if (!array_key_exists($category, Note::CATEGORIES)) {
            $category = 'study';
        }
        if (!array_key_exists($importance, Note::IMPORTANCE_LABELS)) {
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

        $note = Note::create([
            'title' => $title,
            'text' => $text,
            'category' => $category,
            'importance' => $importance,
        ]);
        $note = Note::toFrontendArray($note->fresh()->toArray());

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
        if ($id === '' || !ctype_digit($id)) {
            return $this->json($response, [
                'status' => 'error',
                'errors' => ['id' => 'Не передано числовий ідентифікатор замітки.'],
                'commands' => [[
                    'action' => 'show-toast',
                    'message' => 'Не передано ідентифікатор замітки',
                    'variant' => 'warning',
                ]],
            ], 422);
        }

        $note = Note::find((int) $id);
        if ($note === null) {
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
        $note->delete();

        return $this->json($response, [
            'status' => 'ok',
            'commands' => [
                ['action' => 'remove-element', 'element' => $id],
                ['action' => 'update-counter'],
                ['action' => 'show-toast', 'message' => 'Замітку #' . $id . ' видалено з MySQL', 'variant' => 'danger'],
            ],
        ], 200);
    }

    public function toggleImportance(Request $request, Response $response): Response
    {
        $data = $this->extractData($request);
        $id = trim((string) ($data['id'] ?? ''));
        $note = ctype_digit($id) ? Note::find((int) $id) : null;
        if ($note === null) {
            return $this->json($response, ['status' => 'error', 'errors' => ['id' => 'Замітку не знайдено.']], 404);
        }
        $note->importance = $note->importance === 'important' ? 'ordinary' : 'important';
        $note->save();
        $presented = Note::toFrontendArray($note->fresh()->toArray());

        return $this->json($response, [
            'status' => 'ok',
            'note' => $presented,
            'commands' => [
                ['action' => 'update-element', 'note' => $presented],
                ['action' => 'show-toast', 'message' => 'Важливість замітки #' . $id . ' змінено: ' . $presented['importance_label'], 'variant' => 'primary'],
            ],
        ], 200);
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
