<?php

declare(strict_types=1);

/**
 * Єдина точка входу back-end частини додатку «Записник» (Slim Framework 4 + Twig + PHP-DI).
 * HTML-сторінки формуються шаблонізатором Symfony Twig (каталог templates),
 * компільовані шаблони кешуються у каталозі cache; JSON API обслуговує jQuery front-end.
 */

use App\Controller\NotesApiController;
use App\Storage\NoteFileStorage;
use DI\Container;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Slim\Factory\AppFactory;
use Twig\Environment;
use Twig\Loader\FilesystemLoader;

defined('ROOT_DIR') ?: define('ROOT_DIR', dirname(__DIR__));

require ROOT_DIR . '/vendor/autoload.php';

// --- Контейнер залежностей PHP-DI -----------------------------------------
$container = new Container();

$container->set('twig', static function (): Environment {
    $loader = new FilesystemLoader(ROOT_DIR . '/templates/');
    return new Environment($loader, [
        'cache' => ROOT_DIR . '/cache/',
        'auto_reload' => true,
        'debug' => true,
    ]);
});

$container->set(NoteFileStorage::class, static function (): NoteFileStorage {
    return new NoteFileStorage(ROOT_DIR . '/storage/notes.json');
});

$container->set(NotesApiController::class, static function (Container $c): NotesApiController {
    return new NotesApiController($c->get(NoteFileStorage::class));
});

// --- Ініціалізація Slim 4 із контейнером ----------------------------------
AppFactory::setContainer($container);
$app = AppFactory::create();
$app->addBodyParsingMiddleware();
$app->addRoutingMiddleware();
$errorMiddleware = $app->addErrorMiddleware(true, true, true);

// --- GET /: головна сторінка, відрендерена Twig (index.twig) --------------
$app->get('/', function (Request $request, Response $response): Response {
    /** @var NoteFileStorage $storage */
    $storage = $this->get(NoteFileStorage::class);
    /** @var Environment $twig */
    $twig = $this->get('twig');

    $filter = strtolower(trim((string) ($request->getQueryParams()['filter'] ?? 'all')));
    if (!in_array($filter, ['all', 'important', 'ordinary'], true)) {
        $filter = 'all';
    }
    $allNotes = $storage->all();
    $notes = [];
    foreach ($allNotes as $note) {
        $category = (string) ($note['category'] ?? 'study');
        $importance = (string) ($note['importance'] ?? 'ordinary');
        if ($filter !== 'all' && $importance !== $filter) {
            continue;
        }
        $notes[] = [
            'id' => (string) ($note['id'] ?? ''),
            'title' => (string) ($note['title'] ?? ''),
            'text' => (string) ($note['text'] ?? ''),
            'category' => $category,
            'category_label' => NoteFileStorage::CATEGORIES[$category] ?? 'Навчання',
            'importance' => $importance,
            'importance_label' => NoteFileStorage::IMPORTANCE_LABELS[$importance] ?? 'Звичайна',
            'date' => (string) ($note['date'] ?? date('d.m.Y')),
        ];
    }

    $html = $twig->render('index.twig', [
        'page' => 'home',
        'filter' => $filter,
        'notes' => $notes,
        'total' => count($allNotes),
    ]);
    $response->getBody()->write($html);

    return $response
        ->withHeader('Content-Type', 'text/html; charset=utf-8')
        ->withHeader('Cache-Control', 'no-store');
});

// --- GET /form: форма нової замітки (form.twig) ----------------------------
$app->get('/form', function (Request $request, Response $response): Response {
    /** @var Environment $twig */
    $twig = $this->get('twig');
    $html = $twig->render('form.twig', [
        'page' => 'form',
        'categories' => NoteFileStorage::CATEGORIES,
    ]);
    $response->getBody()->write($html);

    return $response
        ->withHeader('Content-Type', 'text/html; charset=utf-8')
        ->withHeader('Cache-Control', 'no-store');
});

// --- API: JSON-команди для динамічної взаємодії jQuery --------------------
$app->get('/api/notes', [NotesApiController::class, 'index']);
$app->post('/api/add', [NotesApiController::class, 'add']);
$app->post('/api/remove', [NotesApiController::class, 'remove']);

// Невідомі API-маршрути повертають JSON 404.
$app->map(['GET', 'POST', 'PUT', 'DELETE'], '/api/{route:.+}', static function (Request $request, Response $response, array $args): Response {
    $payload = json_encode([
        'status' => 'error',
        'errors' => ['route' => 'Невідомий API-маршрут: /api/' . ($args['route'] ?? '')],
    ], JSON_UNESCAPED_UNICODE);
    $response->getBody()->write((string) $payload);

    return $response->withStatus(404)->withHeader('Content-Type', 'application/json; charset=utf-8');
});

$app->run();
