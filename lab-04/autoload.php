<?php

declare(strict_types=1);

/**
 * Простий PSR-4 автозавантажувач для простору імен Store\ (lab-04/src).
 * Використовується, коли Composer-автозавантаження недоступне.
 */
spl_autoload_register(static function (string $className): void {
    static $prefixes = null;
    if ($prefixes === null) {
        $prefixes = ['Store\\' => __DIR__ . '/src/'];
        $composerMap = __DIR__ . '/vendor/composer/autoload_psr4.php';
        if (is_file($composerMap)) {
            $map = require $composerMap;
            if (is_array($map)) {
                foreach ($map as $prefix => $paths) {
                    if (is_array($paths)) {
                        $prefixes[$prefix] = rtrim((string) ($paths[0] ?? ''), '/\\') . '/';
                    }
                }
            }
        }
    }

    foreach ($prefixes as $prefix => $baseDir) {
        if (str_starts_with($className, $prefix) === false) {
            continue;
        }
        $relative = substr($className, strlen($prefix));
        $file = $baseDir . str_replace('\\', '/', $relative) . '.php';
        if (is_file($file)) {
            require_once $file;
        }
    }
});
