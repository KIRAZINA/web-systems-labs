# Лабораторна робота № 3

## «Записник» на Bootstrap 5.3 + jQuery 3.7.1

- Студент: **Зінченко Кирило Русланович**
- Група: **КН01-25-М**

### Структура

- `lab-03/dist/index.html` — головна сторінка зі списком карток заміток, меню «Показати» та кнопками «Видалити».
- `lab-03/dist/form.html` — сторінка форми додавання замітки з відправкою через `FormData` і збереженням у `localStorage`.
- `lab-03/dist/css/bootstrap.min.css` — локальна копія Bootstrap 5.3.2.
- `lab-03/dist/js/bootstrap.bundle.min.js` — JS-компоненти Bootstrap.
- `lab-03/dist/js/jquery-3.7.1.min.js` — локальна копія jQuery 3.7.1.
- `lab-03/dist/css/style.css`, `lab-03/dist/js/app.js` — власні стилі та скрипт динамічного функціоналу.

### Динамічний функціонал (`app.js`)

- Ініціалізація в `$(document).ready(...)`, збереження контейнерів `#notesList`, `#notesCount`, `#toastContainer`.
- Делегування подій: `click` на `[app-act="remove-element"]` (видалення картки), `click` на `[data-filter]` (фільтр «Усі / Важливі / Звичайні»), `submit` на `#noteForm` (додавання замітки).
- `sendRequest(command, formData)` — `$.ajax` POST на `/api/<command>` із `FormData`; поки back-end відсутній, відповідь формує `fakeServerResponses`.
- `handleServerCommands(commands)` — виконання JSON-команд (`remove-element` через `.fadeOut()`, `add-element`, `update-counter`, `show-toast`), логування в консоль браузера.
- Нові замітки зберігаються в `localStorage` і відображаються на головній сторінці після переходу.

### Доступ

`lab-03/dist` призначено як `DocumentRoot` для віртуального хосту `app.localhost.com` у `httpd-vhosts.conf`, тому сторінка доступна за адресою <http://app.localhost.com/>.
