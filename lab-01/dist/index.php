<?php
/**
 * Лабораторна робота № 1.
 * Тестова сторінка для перевірки роботи віртуального хосту app.localhost.com.
 */
$student = 'Зінченко Кирило Русланович';
$group = 'КН01-25-М';
$discipline = 'Програмування та підтримка web-систем';
$phpVersion = phpversion();
$serverSoftware = $_SERVER['SERVER_SOFTWARE'] ?? 'не визначено';
$serverName = $_SERVER['SERVER_NAME'] ?? 'app.localhost.com';
$requestTime = date('d.m.Y H:i:s');
?>
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Лабораторна робота № 1 — <?= htmlspecialchars($student) ?></title>
    <style>
        :root {
            --ink: #102a43;
            --muted: #52606d;
            --accent: #0f62fe;
            --ok: #1f9d55;
            --bg: #f7f9fc;
            --card: #ffffff;
            --border: #d9e2ec;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            min-height: 100vh;
            display: grid;
            place-items: center;
            padding: 32px;
            font-family: "Segoe UI", Tahoma, Arial, sans-serif;
            color: var(--ink);
            background: radial-gradient(circle at top left, #dbeafe 0, var(--bg) 42%, #eef2f7 100%);
        }
        .page {
            width: min(980px, 100%);
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 22px;
            box-shadow: 0 24px 60px rgba(16, 42, 67, 0.16);
            overflow: hidden;
        }
        .topline {
            padding: 28px 40px 24px;
            background: linear-gradient(135deg, #0b3b75, #0f62fe);
            color: #fff;
        }
        .topline .eyebrow { text-transform: uppercase; letter-spacing: .14em; font-size: 13px; opacity: .85; }
        h1 { margin: 8px 0 0; font-size: 34px; line-height: 1.2; }
        .content { padding: 28px 40px 34px; }
        .lead { margin: 0 0 24px; color: var(--muted); line-height: 1.65; }
        .student-card {
            padding: 24px;
            border: 2px solid #bfdbfe;
            border-radius: 16px;
            background: #f0f7ff;
        }
        .student-card .label { color: var(--muted); font-size: 14px; text-transform: uppercase; letter-spacing: .08em; }
        .student-card h2 { margin: 8px 0; font-size: 31px; color: #0b3b75; }
        .student-card .group { margin: 0; font-size: 22px; font-weight: 700; }
        .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 22px; }
        .info { padding: 17px 18px; border: 1px solid var(--border); border-radius: 12px; background: #fff; }
        .info .k { display: block; color: var(--muted); font-size: 13px; margin-bottom: 6px; }
        .info .v { font-weight: 700; overflow-wrap: anywhere; }
        .status { display: inline-flex; align-items: center; gap: 8px; color: var(--ok); }
        .status::before { content: ""; width: 10px; height: 10px; border-radius: 50%; background: var(--ok); box-shadow: 0 0 0 4px rgba(31,157,85,.15); }
        .footer { margin-top: 24px; padding-top: 18px; border-top: 1px solid var(--border); color: var(--muted); font-size: 14px; line-height: 1.55; }
        @media (max-width: 680px) {
            .topline, .content { padding-left: 22px; padding-right: 22px; }
            .grid { grid-template-columns: 1fr; }
            h1 { font-size: 27px; }
            .student-card h2 { font-size: 24px; }
        }
    </style>
</head>
<body>
<main class="page">
    <header class="topline">
        <div class="eyebrow">Локальний віртуальний хост</div>
        <h1>Лабораторна робота № 1</h1>
    </header>
    <section class="content">
        <p class="lead">Тестова сторінка підтверджує, що веб-сервер Apache у складі XAMPP коректно обробляє PHP та віддає проєкт із папки <strong>lab-01/dist</strong>.</p>
        <div class="student-card">
            <div class="label">Виконав роботу</div>
            <h2><?= htmlspecialchars($student) ?></h2>
            <p class="group">Група <?= htmlspecialchars($group) ?></p>
        </div>
        <div class="grid">
            <div class="info"><span class="k">Дисципліна</span><span class="v"><?= htmlspecialchars($discipline) ?></span></div>
            <div class="info"><span class="k">Тема</span><span class="v">Інструменти для розробки проєкту web-додатку</span></div>
            <div class="info"><span class="k">Версія PHP</span><span class="v"><?= htmlspecialchars($phpVersion) ?></span></div>
            <div class="info"><span class="k">Веб-сервер</span><span class="v"><?= htmlspecialchars($serverSoftware) ?></span></div>
            <div class="info"><span class="k">Адреса сторінки</span><span class="v">http://<?= htmlspecialchars($serverName) ?>/</span></div>
            <div class="info"><span class="k">Статус</span><span class="v status">Веб-сервер працює</span></div>
        </div>
        <footer class="footer">Сторінку згенеровано <?= htmlspecialchars($requestTime) ?>. Дані студента та інформація про середовище виводяться динамічно за допомогою PHP.</footer>
    </section>
</main>
</body>
</html>
