# Лабораторна робота № 7 — Laravel Eloquent ORM + MySQL

Back-end частина додатку «Записник» на **Slim Framework 4** (PHP 8.2) із шаблонізатором **Symfony Twig 3.x**, контейнером залежностей **PHP-DI 7** та ORM **Laravel Eloquent** (`illuminate/database`) із базою даних **MySQL `notes_app`**; дані заміток зберігаються в таблиці `notes` і використовуються у Twig-сторінках (SSR) і JSON API для jQuery 3.7.1.

- Студент: **Зінченко Кирило Русланович**
- Група: **КН01-25-М**

## Структура

- `lab-07/public/` — єдина публічна директорія: `index.php` (Slim 4 + PHP-DI + Twig + `Illuminate\Database\Capsule\Manager`), `.htaccess`, `css/`, `js/`.
- `lab-07/config/database.php` — параметри підключення до MySQL (`notes_app`, `127.0.0.1:3306`, `utf8mb4`).
- `lab-07/database/schema.sql` — створення БД `notes_app`, таблиці `notes` та 6 початкових заміток.
- `lab-07/src/Models/Note.php` — Eloquent-модель таблиці `notes` (`$table`, `$fillable`, `CATEGORIES`, `IMPORTANCE_LABELS`, `toFrontendArray()`).
- `lab-07/src/Controller/NotesApiController.php` — контролер API на базі `Note::query()`, `Note::create()`, `Note::find()`.
- `lab-07/templates/` — Twig-шаблони (`base.twig`, `index.twig`, `form.twig`, `partials/`), `lab-07/cache/` — кеш Twig (ігнорується Git).

## База даних

```powershell
$sql = Get-Content lab-07\database\schema.sql -Raw -Encoding UTF8
$sql | C:\xampp\mysql\bin\mysql.exe -u root --default-character-set=utf8mb4
```

## Маршрути

| Метод | Шлях | Призначення |
|---|---|---|
| GET | `/` | `index.twig`: замітки з MySQL через Eloquent, `?filter=all\|important\|ordinary` (серверна фільтрація `WHERE importance = ...`) |
| GET | `/form` | `form.twig`: форма нової замітки |
| GET | `/api/notes?filter=...` | JSON-список заміток із MySQL, `Cache-Control: no-store` |
| POST | `/api/add` | `Note::create(...)` (FormData або JSON), валідація, команди `add-element`, `update-counter`, `show-toast` |
| POST | `/api/remove` | `Note::find($id)->delete()`, команди `remove-element`, `update-counter`, `show-toast` |
| POST | `/api/toggle-importance` | Перемикання важливості замітки, команди `update-element`, `show-toast` |

## Запуск

```powershell
cd lab-07
C:\xampp\php\php.exe ..\.tools\composer\composer.phar install
C:\xampp\php\php.exe ..\.tools\composer\composer.phar dump-autoload
```

`DocumentRoot` віртуального хосту `app.localhost.com` вказує на `lab-07/public`, тому додаток доступний за адресою <http://app.localhost.com/>.
