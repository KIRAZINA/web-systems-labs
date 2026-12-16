<?php

declare(strict_types=1);

/**
 * Єдина точка входу back-end частини додатку «Записник» (Slim Framework 4).
 * Системні файли (src, storage, vendor) розташовані поза public і недоступні
 * через веб-сервер; усі запити обробляються цим файлом.
 */

use App\Controller\NotesApiController;
use App\Storage\NoteFileStorage;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Slim\App;
use Slim\Exception\HttpNotFoundException;
use Slim\Factory\AppFactory;

defined('ROOT_DIR') ?: define('ROOT_DIR', dirname(__DIR__));

require ROOT_DIR . '/vendor/autoload.php';

$app = AppFactory::create();
$app->addBodyParsingMiddleware();
$app->addRoutingMiddleware();
$errorMiddleware = $app->addErrorMiddleware(true, true, true);

$storage = new NoteFileStorage(ROOT_DIR . '/storage/notes.json');
$controller = new NotesApiController($storage);

// --- GET: сторінки інтерфейсу «Записника» ---------------------------------
$sendHtml = static function (Response $response, string $file): Response {
    $path = __DIR__ . '/' . $file;
    if (!is_file($path)) {
        throw new \RuntimeException('Не знайдено HTML-сторінку: ' . $file);
    }
    $response->getBody()->write((string) file_get_contents($path));

    return $response
        ->withHeader('Content-Type', 'text/html; charset=utf-8')
        ->withHeader('Cache-Control', 'no-store');
};

$app->get('/', static function (Request $request, Response $response) use ($sendHtml): Response {
    return $sendHtml($response, 'index.html');
});

$app->get('/form', static function (Request $request, Response $response) use ($sendHtml): Response {
    return $sendHtml($response, 'form.html');
});

$app->get('/index.html', static function (Request $request, Response $response) use ($sendHtml): Response {
    return $sendHtml($response, 'index.html');
});

$app->get('/form.html', static function (Request $request, Response $response) use ($sendHtml): Response {
    return $sendHtml($response, 'form.html');
});

// --- API: GET /api/notes ---------------------------------------------------
$app->get('/api/notes', [$controller, 'index']);

// --- API: POST /api/add і POST /api/remove ---------------------------------
$app->post('/api/add', [$controller, 'add']);
$app->post('/api/remove', [$controller, 'remove']);

// Для невідомих API-маршрутів повертаємо JSON замість HTML-сторінки помилки.
$app->map(['GET', 'POST', 'PUT', 'DELETE'], '/api/{route:.+}', static function (Request $request, Response $response, array $args): Response {
    $payload = json_encode([
        'status' => 'error',
        'errors' => ['route' => 'Невідомий API-маршрут: /api/' . ($args['route'] ?? '')],
    ], JSON_UNESCAPED_UNICODE);
    $response->getBody()->write((string) $payload);

    return $response->withStatus(404)->withHeader('Content-Type', 'application/json; charset=utf-8');
});

$app->run();
