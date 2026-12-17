<?php

declare(strict_types=1);

/**
 * Конфігурація підключення до бази даних MySQL для Eloquent ORM (Capsule).
 * Використовується в lab-07/public/index.php під час ініціалізації Illuminate\Database\Capsule\Manager.
 */
return [
    'driver' => 'mysql',
    'host' => '127.0.0.1',
    'port' => 3306,
    'database' => 'notes_app',
    'username' => 'root',
    'password' => '',
    'charset' => 'utf8mb4',
    'collation' => 'utf8mb4_unicode_ci',
    'prefix' => '',
];
