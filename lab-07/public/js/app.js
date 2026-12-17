/* Записник — front-end на jQuery 3.7.1 із back-end частиною Slim 4 + Twig + PHP-DI + Laravel Eloquent ORM (лабораторна робота № 7).
 * Сторінки / та /form рендерить Twig (SSR) із даних MySQL через Eloquent; картки заміток присутні в HTML одразу;
 * GET /api/notes — отримання заміток із MySQL через Eloquent (Note::query());
 * POST /api/toggle-importance — перемикання важливості замітки в MySQL;
 * POST /api/add — додавання замітки (FormData);
 * POST /api/remove — видалення замітки (FormData);
 * fakeServerResponses залишено лише як резервний fallback при збої мережі.
 */
(function ($) {
    'use strict';

    $(document).ready(function () {
        var $notesList = $('#notesList');
        var $toastContainer = $('#toastContainer');
        var currentFilter = 'all';
        var currentNotes = [];

        console.log('[init] Записник: jQuery ' + $.fn.jquery + ', сторінка: ' + window.location.pathname);

        // --- Допоміжні функції -------------------------------------------------

        function escapeHtml(value) {
            return $('<div/>').text(value == null ? '' : String(value)).html();
        }

        function showToast(message, variant) {
            var $toast = $('<div class="toast align-items-center border-0 text-bg-' +
                (variant || 'primary') + '" role="status" aria-live="polite">' +
                '<div class="d-flex"><div class="toast-body"></div>' +
                '<button type="button" class="btn-close btn-close-white me-2 m-auto" ' +
                'data-bs-dismiss="toast" aria-label="Закрити"></button></div></div>');
            $toast.find('.toast-body').text(message);
            $toastContainer.append($toast);
            if (window.bootstrap && bootstrap.Toast) {
                bootstrap.Toast.getOrCreateInstance($toast[0], { delay: 3200 }).show();
            } else {
                $toast.addClass('show');
                setTimeout(function () { $toast.remove(); }, 3200);
            }
            $toast.on('hidden.bs.toast', function () { $toast.remove(); });
        }

        function buildNoteCard(note) {
            var important = note.importance === 'important';
            var badgeClass = important ? 'text-bg-danger' : 'text-bg-primary';
            var badgeText = note.importance_label || (important ? 'Важлива' : 'Звичайна');
            var cardClass = important ? 'important' : 'ordinary';
            var category = note.category_label || note.category || 'Навчання';
            var date = note.date || '';
            var $col = $(
                '<div class="col note-item" data-importance="' + (important ? 'important' : 'ordinary') + '">' +
                    '<article class="card note-card ' + cardClass + ' h-100">' +
                        '<div class="card-body d-flex flex-column">' +
                            '<div class="d-flex justify-content-between align-items-start gap-2">' +
                                '<h2 class="card-title"></h2>' +
                                '<span class="badge ' + badgeClass + ' importance-badge">' + escapeHtml(badgeText) + '</span>' +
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
            $col.find('.note-meta').text((date ? date + ' · ' : '') + category);
            $col.find('[app-act="remove-element"]').attr('app-rel', note.id);
            return $col;
        }

        function updateCounter() {
            var $notes = $notesList.find('.note-item');
            var total = $notes.length;
            var $visible = $notes.filter(function () { return $(this).css('display') !== 'none'; });
            var count = $visible.length;
            if ($notesList.length) {
                if (currentFilter === 'important') {
                    $('#notesSummary').html('Показано важливі замітки: <strong id="notesCount">' + count + '</strong> із ' + total);
                } else if (currentFilter === 'ordinary') {
                    $('#notesSummary').html('Показано звичайні замітки: <strong id="notesCount">' + count + '</strong> із ' + total);
                } else {
                    $('#notesSummary').html('Показано всі замітки: <strong id="notesCount">' + count + '</strong>');
                }
            }
        }

        function applyFilter(filter) {
            currentFilter = filter || 'all';
            var $items = $notesList.find('.note-item');
            if (currentFilter === 'important') {
                $items.filter('[data-importance!="important"]').hide();
                $items.filter('[data-importance="important"]').show();
            } else if (currentFilter === 'ordinary') {
                $items.filter('[data-importance!="ordinary"]').hide();
                $items.filter('[data-importance="ordinary"]').show();
            } else {
                $items.show();
            }
            updateCounter();
        }

        function renderNotes(notes) {
            currentNotes = notes || [];
            $notesList.empty();
            $.each(currentNotes, function (index, note) {
                $notesList.append(buildNoteCard(note));
            });
            applyFilter(currentFilter);
        }

        // --- Резервна симуляція відповідей сервера при збої мережі ------------------

        function fakeServerResponses(command, formData) {
            if (command === 'remove') {
                var id = formData.get('id');
                return [
                    { action: 'remove-element', element: id },
                    { action: 'update-counter' },
                    { action: 'show-toast', message: 'Замітку #' + id + ' видалено (резервна симуляція)', variant: 'danger' }
                ];
            }
            if (command === 'add') {
                var note = {
                    id: 'local-' + Date.now(),
                    title: formData.get('title') || 'Моя замітка',
                    text: formData.get('text') || '',
                    category: formData.get('category') || 'study',
                    category_label: 'Навчання',
                    importance: (formData.get('isImportant') === '1' || formData.get('isImportant') === 'true') ? 'important' : 'ordinary',
                    importance_label: (formData.get('isImportant') === '1' || formData.get('isImportant') === 'true') ? 'Важлива' : 'Звичайна',
                    date: new Date().toLocaleDateString('uk-UA')
                };
                return [
                    { action: 'add-element', note: note },
                    { action: 'update-counter' },
                    { action: 'show-toast', message: 'Замітку «' + note.title + '» додано (резервна симуляція)', variant: 'success' }
                ];
            }
            return [{ action: 'show-toast', message: 'Невідома команда: ' + command, variant: 'warning' }];
        }

        function runCommands(commands) {
            $.each(commands || [], function (index, command) {
                if (!command || !command.action) {
                    return;
                }
                switch (command.action) {
                    case 'remove-element':
                        $notesList.find('.note-item[data-note-id="' + command.element + '"]').fadeOut(250, function () {
                            $(this).remove();
                            updateCounter();
                        });
                        break;
                    case 'add-element':
                        if ($notesList.length && !$notesList.find('[data-note-id="' + command.note.id + '"]').length) {
                            var $newCard = buildNoteCard(command.note);
                            $notesList.prepend($newCard);
                            $newCard.hide().fadeIn(250);
                            updateCounter();
                        }
                        break;
                    case 'update-element':
                        if (command.note && command.note.id) {
                            var $item = $notesList.find('.note-item[data-note-id="' + command.note.id + '"]');
                            var important = command.note.importance === 'important';
                            $item.attr('data-importance', important ? 'important' : 'ordinary');
                            $item.find('.note-card').removeClass('important ordinary').addClass(important ? 'important' : 'ordinary')
                                .toggleClass('border-danger', important);
                            $item.find('.importance-badge').text(command.note.importance_label)
                                .removeClass('text-bg-danger text-bg-primary').addClass(important ? 'text-bg-danger' : 'text-bg-primary');
                        }
                        break;
                    case 'update-counter':
                        updateCounter();
                        break;
                    case 'show-toast':
                        showToast(command.message, command.variant);
                        break;
                    case 'refresh-page':
                        loadNotes(currentFilter);
                        break;
                }
            });
        }

        // --- HTTP-запити до Slim 4 ---------------------------------------------

        function sendRequest(command, formData) {
            var url = '/api/' + command;
            var payload = {};
            if (formData && formData.forEach) {
                formData.forEach(function (value, key) { payload[key] = value; });
            }
            console.log('[ajax] POST ' + url + ' ' + JSON.stringify(payload));

            $.ajax({
                method: 'POST',
                url: url,
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                data: formData,
                processData: false,
                contentType: false,
                dataType: 'json',
                success: function (response) {
                    console.log('[ajax] Відповідь Slim ' + url + ':', response);
                    var commands = $.isArray(response) ? response : (response && response.commands) || [];
                    runCommands(commands);
                },
                error: function (jqXHR, textStatus) {
                    if (jqXHR && jqXHR.responseJSON && jqXHR.responseJSON.commands) {
                        console.warn('[ajax] Помилка сервера ' + url + ' (HTTP ' + jqXHR.status + '), виконано команди відповіді');
                        runCommands(jqXHR.responseJSON.commands);
                        return;
                    }
                    console.warn('[ajax] ' + url + ' недоступний (' + textStatus + '), використано fakeServerResponses');
                    var commands = fakeServerResponses(command, formData);
                    console.log('[fakeServerResponses] ' + JSON.stringify(commands));
                    runCommands(commands);
                }
            });
        }

        function loadNotes(filter) {
            if (!$notesList.length) {
                return;
            }
            var url = '/api/notes?filter=' + encodeURIComponent(filter || 'all');
            console.log('[ajax] GET ' + url);
            $.ajax({
                method: 'GET',
                url: url,
                dataType: 'json',
                cache: false,
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                success: function (response) {
                    console.log('[ajax] Відповідь Slim GET ' + url + ':', response);
                    var notes = response && $.isArray(response.notes) ? response.notes : [];
                    renderNotes(notes);
                    console.log('[render] Заміток із сервера: ' + notes.length);
                },
                error: function (jqXHR, textStatus) {
                    console.warn('[ajax] GET /api/notes недоступний (' + textStatus + '), сервер не відповів');
                    showToast('Сервер Slim недоступний: ' + textStatus, 'warning');
                }
            });
        }

        // --- Делегування подій -------------------------------------------------

        $(document).on('click', '[app-act="remove-element"]', function () {
            var elementId = $(this).attr('app-rel');
            if (!elementId) {
                return;
            }
            console.log('[click] remove-element id=' + elementId);
            var form = new FormData();
            form.append('id', elementId);
            sendRequest('remove', form);
        });

        $(document).on('click', '[app-act="toggle-importance"]', function () {
            var elementId = $(this).attr('app-rel');
            if (!elementId) {
                return;
            }
            console.log('[click] toggle-importance id=' + elementId);
            var form = new FormData();
            form.append('id', elementId);
            sendRequest('toggle-importance', form);
        });

        $(document).on('click', '[data-filter]', function (event) {
            // Фільтр тепер серверний: Twig рендерить лише потрібні замітки за ?filter=...
            event.preventDefault();
            var filter = $(this).data('filter') || $(this).attr('data-filter') || 'all';
            window.location.href = '/?filter=' + encodeURIComponent(filter);
        });

        $('#noteForm').on('submit', function (event) {
            event.preventDefault();
            var $form = $(this);
            if (!this.checkValidity()) {
                $form.addClass('was-validated');
                return;
            }
            var form = new FormData(this);
            console.log('[form] submit FormData: ' + JSON.stringify(Object.fromEntries(form.entries())));
            sendRequest('add', form);
            this.reset();
            $form.removeClass('was-validated');
        });

        // --- Ініціалізація сторінки --------------------------------------------
        // У лабораторній роботі № 6 картки заміток уже відрендерені Twig на сервері,
        // тому повторний GET /api/notes при завантаженні не виконується.

        if ($notesList.length) {
            var params = new URLSearchParams(window.location.search);
            currentFilter = $notesList.data('filter') || params.get('filter') || 'all';
            var rendered = $notesList.find('.note-item').length;
            console.log('[init] Twig SSR: відрендерено карток ' + rendered + ' (filter=' + currentFilter + ')');
            updateCounter();
        }
    });
})(jQuery);
