<?php

declare(strict_types=1);

/**
 * Єдина точка входу додатку «Записник»: Slim Framework 4 + Twig + PHP-DI +
 * Laravel Eloquent ORM (illuminate/database) із базою даних MySQL notes_app.
 */

use App\Controller\NotesApiController;
use App\Models\Note;
use DI\Container;
use Illuminate\Database\Capsule\Manager as Capsule;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Slim\Factory\AppFactory;
use Twig\Environment;
use Twig\Loader\FilesystemLoader;

defined('ROOT_DIR') ?: define('ROOT_DIR', dirname(__DIR__));

require ROOT_DIR . '/vendor/autoload.php';

// --- Ініціалізація Eloquent ORM (Capsule Manager) --------------------------
$dbConfig = require ROOT_DIR . '/config/database.php';
$capsule = new Capsule();
$capsule->addConnection($dbConfig);
$capsule->setAsGlobal();
$capsule->bootEloquent();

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

$container->set(NotesApiController::class, static function (): NotesApiController {
    return new NotesApiController();
});

// --- Ініціалізація Slim 4 із контейнером ----------------------------------
AppFactory::setContainer($container);
$app = AppFactory::create();
$app->addBodyParsingMiddleware();
$app->addRoutingMiddleware();
$errorMiddleware = $app->addErrorMiddleware(true, true, true);

// --- GET /: головна сторінка, замітки з MySQL через Eloquent і Twig --------
$app->get('/', function (Request $request, Response $response): Response {
    /** @var Environment $twig */
    $twig = $this->get('twig');

    $filter = strtolower(trim((string) ($request->getQueryParams()['filter'] ?? 'all')));
    if (!in_array($filter, ['all', 'important', 'ordinary'], true)) {
        $filter = 'all';
    }

    $query = Note::query()->orderByDesc('created_at')->orderByDesc('id');
    if ($filter !== 'all') {
        $query->where('importance', $filter);
    }
    $notes = array_map(static fn (Note $note): array => Note::toFrontendArray($note->toArray()), $query->get()->all());
    $total = Note::query()->count();

    $html = $twig->render('index.twig', [
        'page' => 'home',
        'filter' => $filter,
        'notes' => $notes,
        'total' => $total,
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
        'categories' => Note::CATEGORIES,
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
$app->post('/api/toggle-importance', [NotesApiController::class, 'toggleImportance']);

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
