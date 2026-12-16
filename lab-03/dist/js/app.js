/* Записник — динамічний функціонал на jQuery 3.7.1 (лабораторна робота № 3).
 * Реалізовано роботу з DOM, делегування подій, AJAX-запити з FormData,
 * симуляцію відповідей сервера fakeServerResponses та localStorage.
 */
(function ($) {
    'use strict';

    var STORAGE_KEY = 'notes-last-added';
    var MAX_ADDED_NOTES = 5;

    $(document).ready(function () {
        // Контейнери, які часто використовуються в роботі зі сторінкою.
        var $notesList = $('#notesList');
        var $counter = $('#notesCount');
        var $toastContainer = $('#toastContainer');
        var currentFilter = 'all';

        console.log('[init] Записник: jQuery ' + $.fn.jquery + ', карток у DOM: ' + $notesList.find('.note-item').length);
        console.log('[init] Делегування подій: click [app-act="remove-element"], click [data-filter], submit #noteForm');

        // --- Допоміжні функції -------------------------------------------------

        function getNotesFromStorage() {
            try {
                var raw = localStorage.getItem(STORAGE_KEY);
                var notes = raw ? JSON.parse(raw) : [];
                return $.isArray(notes) ? notes : [];
            } catch (e) {
                console.warn('[storage] Не вдалося прочитати localStorage:', e);
                return [];
            }
        }

        function saveNotesToStorage(notes) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(notes));
        }

        function escapeHtml(value) {
            return $('<div/>').text(value == null ? '' : String(value)).html();
        }

        function formatToday() {
            var d = new Date();
            var dd = ('0' + d.getDate()).slice(-2);
            var mm = ('0' + (d.getMonth() + 1)).slice(-2);
            return dd + '.' + mm + '.' + d.getFullYear();
        }

        var CATEGORY_LABELS = {
            work: 'Робота',
            study: 'Навчання',
            home: 'Дім',
            ideas: 'Ідеї'
        };

        function showToast(message, variant) {
            var $toast = $('<div class="toast align-items-center border-0 text-bg-' +
                (variant || 'primary') + '" role="status" aria-live="polite">' +
                '<div class="d-flex"><div class="toast-body"></div>' +
                '<button type="button" class="btn-close btn-close-white me-2 m-auto" ' +
                'data-bs-dismiss="toast" aria-label="Закрити"></button></div></div>');
            $toast.find('.toast-body').text(message);
            $toastContainer.append($toast);
            if (window.bootstrap && bootstrap.Toast) {
                var toast = bootstrap.Toast.getOrCreateInstance($toast[0], { delay: 3200 });
                toast.show();
            } else {
                $toast.addClass('show');
                setTimeout(function () { $toast.remove(); }, 3200);
            }
            $toast.on('hidden.bs.toast', function () { $toast.remove(); });
        }

        function buildNoteCard(note) {
            var important = note.importance === 'important';
            var badgeClass = important ? 'text-bg-danger' : 'text-bg-primary';
            var badgeText = important ? 'Важлива' : 'Звичайна';
            var cardClass = important ? 'important' : 'ordinary';
            var category = CATEGORY_LABELS[note.category] || 'Навчання';
            var $col = $(
                '<div class="col note-item" data-importance="' + (important ? 'important' : 'ordinary') + '">' +
                    '<article class="card note-card ' + cardClass + ' h-100">' +
                        '<div class="card-body d-flex flex-column">' +
                            '<div class="d-flex justify-content-between align-items-start gap-2">' +
                                '<h2 class="card-title"></h2>' +
                                '<span class="badge ' + badgeClass + ' importance-badge">' + badgeText + '</span>' +
                            '</div>' +
                            '<p class="card-text"></p>' +
                            '<p class="note-meta"></p>' +
                            '<div class="mt-auto d-flex justify-content-between align-items-center gap-2">' +
                                '<button type="button" class="btn btn-sm btn-danger" app-act="remove-element">Видалити</button>' +
                                '<a class="btn btn-sm btn-outline-primary" href="form.html">Редагувати</a>' +
                            '</div>' +
                        '</div>' +
                    '</article>' +
                '</div>');
            $col.attr('data-note-id', note.id);
            $col.find('.card-title').text(note.title || 'Моя замітка');
            $col.find('.card-text').text(note.text || '');
            $col.find('.note-meta').text((note.date || formatToday()) + ' · ' + category);
            $col.find('[app-act="remove-element"]').attr('app-rel', note.id);
            return $col;
        }

        function renderStoredNotes() {
            var notes = getNotesFromStorage();
            if (!notes.length) {
                return;
            }
            $.each(notes, function (index, note) {
                if ($notesList.find('[data-note-id="' + note.id + '"]').length === 0) {
                    $notesList.append(buildNoteCard(note));
                    console.log('[storage] Додано збережену замітку #' + note.id + ': ' + note.title);
                }
            });
            updateCounter();
        }

        function updateCounter() {
            var $visible = $notesList.find('.note-item:visible');
            var total = $notesList.find('.note-item').length;
            if (!$counter.length) {
                return;
            }
            $counter.text($visible.length);
            if (currentFilter === 'important') {
                $('#notesSummary').html('Показано важливі замітки: <strong id="notesCount">' + $visible.length + '</strong> із ' + total);
            } else if (currentFilter === 'ordinary') {
                $('#notesSummary').html('Показано звичайні замітки: <strong id="notesCount">' + $visible.length + '</strong> із ' + total);
            } else {
                $('#notesSummary').html('Показано всі замітки: <strong id="notesCount">' + $visible.length + '</strong>');
            }
            $counter = $('#notesCount');
        }

        // --- Симуляція відповідей сервера (поки back-end відсутній) ------------

        function fakeServerResponses(command, formData) {
            if (command === 'remove') {
                var id = formData.get('id');
                return [
                    { action: 'remove-element', element: id },
                    { action: 'update-counter' },
                    { action: 'show-toast', message: 'Замітку #' + id + ' видалено', variant: 'danger' }
                ];
            }
            if (command === 'add') {
                var note = {
                    id: 'n' + Date.now(),
                    title: formData.get('title') || 'Моя замітка',
                    text: formData.get('text') || '',
                    category: formData.get('category') || 'study',
                    importance: formData.get('isImportant') === '1' ? 'important' : 'ordinary',
                    date: formatToday()
                };
                return [
                    { action: 'add-element', note: note },
                    { action: 'update-counter' },
                    { action: 'show-toast', message: 'Замітку «' + note.title + '» додано', variant: 'success' }
                ];
            }
            return [{ action: 'show-toast', message: 'Невідома команда: ' + command, variant: 'warning' }];
        }

        // --- Відправка AJAX-запиту на сервер -----------------------------------

        function sendRequest(command, formData) {
            var url = '/api/' + command;
            var payload = {};
            formData.forEach(function (value, key) {
                payload[key] = value;
            });
            console.log('[ajax] POST ' + url + ' ' + JSON.stringify(payload));

            $.ajax({
                method: 'POST',
                url: url,
                processData: false,
                contentType: false,
                data: formData,
                success: function (response) {
                    console.log('[ajax] Відповідь сервера ' + url + ':', response);
                    handleServerCommands($.isArray(response) ? response : (response && response.commands) || []);
                },
                error: function (jqXHR, textStatus, errorThrown) {
                    // back-end ще відсутній, тому відповідь формує симулятор.
                    console.warn('[ajax] ' + url + ' недоступний (' + textStatus + '), використано fakeServerResponses');
                    var commands = fakeServerResponses(command, formData);
                    console.log('[fakeServerResponses] ' + JSON.stringify(commands));
                    handleServerCommands(commands);
                }
            });
        }

        // --- Виконання команд, отриманих від сервера ---------------------------

        function handleServerCommands(commands) {
            $.each(commands, function (index, command) {
                if (!command || !command.action) {
                    return;
                }
                switch (command.action) {
                    case 'remove-element':
                        var $card = $notesList.find('.note-item[data-note-id="' + command.element + '"]');
                        $card.fadeOut(300, function () {
                            $(this).remove();
                            updateCounter();
                        });
                        break;
                    case 'add-element':
                        if ($notesList.length && !$notesList.find('[data-note-id="' + command.note.id + '"]').length) {
                            var $newCard = buildNoteCard(command.note);
                            $notesList.prepend($newCard);
                            $newCard.hide().fadeIn(300);
                            updateCounter();
                        }
                        break;
                    case 'update-counter':
                        updateCounter();
                        break;
                    case 'show-toast':
                        showToast(command.message, command.variant);
                        break;
                    case 'refresh-page':
                        window.location.reload();
                        break;
                    default:
                        console.warn('[commands] Невідома дія:', command);
                }
            });
        }

        // --- Делегування подій -------------------------------------------------

        // Видалення картки замітки.
        $(document).on('click', '[app-act="remove-element"]', function () {
            var elementId = $(this).attr('app-rel');
            var $card = $(this).closest('.note-item');
            if (!$card.length) {
                return;
            }
            console.log('[click] remove-element id=' + elementId);
            var form = new FormData();
            form.append('id', elementId);
            sendRequest('remove', form);
        });

        // Фільтрація карток через меню «Показати».
        $(document).on('click', '[data-filter]', function (event) {
            event.preventDefault();
            var filter = $(this).data('filter');
            if ($notesList.length === 0) {
                // На сторінці форми лише переходимо на головну з потрібним фільтром.
                return;
            }
            currentFilter = filter;
            var $items = $notesList.find('.note-item');
            $items.removeClass('filtered-out');
            if (filter === 'important') {
                $items.filter('[data-importance!="important"]').hide();
                $items.filter('[data-importance="important"]').show();
            } else if (filter === 'ordinary') {
                $items.filter('[data-importance!="ordinary"]').hide();
                $items.filter('[data-importance="ordinary"]').show();
            } else {
                $items.show();
            }
            updateCounter();
            console.log('[filter] currentFilter=' + filter + ', visible=' + $notesList.find('.note-item:visible').length);
        });

        // Додавання замітки через форму form.html.
        $('#noteForm').on('submit', function (event) {
            event.preventDefault();
            var $form = $(this);
            if (!this.checkValidity()) {
                $form.addClass('was-validated');
                return;
            }
            var form = new FormData(this);
            var note = {
                id: 'n' + Date.now(),
                title: form.get('title') || 'Моя замітка',
                text: form.get('text') || '',
                category: form.get('category') || 'study',
                importance: form.get('isImportant') === '1' ? 'important' : 'ordinary',
                date: formatToday()
            };
            var saved = getNotesFromStorage();
            saved.push(note);
            if (saved.length > MAX_ADDED_NOTES) {
                saved = saved.slice(saved.length - MAX_ADDED_NOTES);
            }
            saveNotesToStorage(saved);
            console.log('[storage] Збережено замітку у localStorage:', note);
            sendRequest('add', form);
            this.reset();
            if (window.bootstrap) {
                var $btn = $form.find('[type="submit"]');
                $btn.prop('disabled', true);
                setTimeout(function () { $btn.prop('disabled', false); }, 900);
            }
        });

        // --- Ініціалізація сторінки --------------------------------------------

        renderStoredNotes();
        if ($notesList.length) {
            updateCounter();
        }
    });
})(jQuery);
