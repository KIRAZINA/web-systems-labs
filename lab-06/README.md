# Лабораторна робота № 6 — Twig + PHP-DI + Slim Framework 4

Back-end частина додатку «Записник» на **Slim Framework 4** (PHP 8.2) із шаблонізатором **Symfony Twig 3.x** та контейнером залежностей **PHP-DI 7**; HTML-сторінки рендеряться на сервері (SSR), а JSON API обслуговує jQuery 3.7.1 front-end.

- Студент: **Зінченко Кирило Русланович**
- Група: **КН01-25-М**

## Структура

- `lab-06/public/` — єдина публічна директорія: `index.php` (точка входу Slim + PHP-DI + Twig), `.htaccess`, `css/`, `js/`.
- `lab-06/templates/` — Twig-шаблони: `base.twig`, `index.twig`, `form.twig`, `partials/header.twig`, `partials/footer.twig`, `partials/note_card.twig`.
- `lab-06/cache/` — скомпільовані Twig-шаблони, `.htaccess` із `Require all denied`.
- `lab-06/src/Storage/NoteFileStorage.php` — файлове JSON-сховище заміток `storage/notes.json`.
- `lab-06/src/Controller/NotesApiController.php` — REST/command контролер API.
- `lab-06/composer.json`, `lab-06/composer.lock` — залежності `slim/slim`, `slim/psr7`, `twig/twig`, `php-di/php-di`, PSR-4 `App\` → `src/`.

## Маршрути

| Метод | Шлях | Призначення |
|---|---|---|
| GET | `/` | `index.twig`: картки заміток із `storage/notes.json`, `?filter=all\|important\|ordinary` (серверна фільтрація) |
| GET | `/form` | `form.twig`: форма нової замітки |
| GET | `/api/notes?filter=all\|important\|ordinary` | JSON-список заміток, `Cache-Control: no-store` |
| POST | `/api/add` | Додавання замітки (FormData або JSON), валідація, JSON-команди `add-element`, `update-counter`, `show-toast` |
| POST | `/api/remove` | Видалення замітки за `id`, JSON-команди `remove-element`, `update-counter`, `show-toast` |

## Запуск

```powershell
cd lab-06
C:\xampp\php\php.exe ..\.tools\composer\composer.phar install
C:\xampp\php\php.exe ..\.tools\composer\composer.phar dump-autoload
```

`DocumentRoot` віртуального хосту `app.localhost.com` вказує на `lab-06/public`, тому додаток доступний за адресою <http://app.localhost.com/>. Після зміни шаблонів Twig достатньо очистити каталог `cache/` (файли `.gitkeep` і `.htaccess` не видаляти).
