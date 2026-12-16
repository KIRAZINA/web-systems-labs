# Лабораторна робота № 5 — Slim Framework 4

Back-end частина додатку «Записник» на **Slim Framework 4** (PHP 8.2) з інтеграцією front-end частини з ЛР № 3 (Bootstrap 5 + jQuery 3.7.1).

- Студент: **Зінченко Кирило Русланович**
- Група: **КН01-25-М**

## Структура

- `lab-05/public/` — єдина публічна директорія веб-сервера: `index.php` (точка входу Slim), `.htaccess` (перенаправлення на `index.php`), `index.html`, `form.html`, `css/`, `js/`.
- `lab-05/src/Storage/NoteFileStorage.php` — файлове JSON-сховище заміток `storage/notes.json`.
- `lab-05/src/Controller/NotesApiController.php` — REST/command контролер API.
- `lab-05/storage/notes.json` — дані заміток, `.htaccess` із `Require all denied`.
- `lab-05/composer.json`, `lab-05/composer.lock` — залежності `slim/slim`, `slim/psr7`, PSR-4 `App\` → `src/`.

## Маршрути

| Метод | Шлях | Призначення |
|---|---|---|
| GET | `/`, `/index.html`, `/form`, `/form.html` | HTML-сторінки «Записника» |
| GET | `/api/notes?filter=all\|important\|ordinary` | JSON-список заміток, `Cache-Control: no-store` |
| POST | `/api/add` | Додавання замітки (FormData або JSON), валідація, JSON-команди `add-element`, `update-counter`, `show-toast` |
| POST | `/api/remove` | Видалення замітки за `id`, JSON-команди `remove-element`, `update-counter`, `show-toast` |

## Запуск

```powershell
cd lab-05
C:\xampp\php\php.exe ..\.tools\composer\composer.phar install
C:\xampp\php\php.exe ..\.tools\composer\composer.phar dump-autoload
```

`DocumentRoot` віртуального хосту `app.localhost.com` вказує на `lab-05/public`, тому додаток доступний за адресою <http://app.localhost.com/>.
