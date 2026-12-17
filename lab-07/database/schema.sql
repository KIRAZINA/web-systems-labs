-- Лабораторна робота № 7 — схема бази даних додатку «Записник»
CREATE DATABASE IF NOT EXISTS `notes_app`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `notes_app`;

DROP TABLE IF EXISTS `notes`;

CREATE TABLE `notes` (
    `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `title` VARCHAR(120) NOT NULL,
    `text` TEXT NOT NULL,
    `category` VARCHAR(32) NOT NULL DEFAULT 'study',
    `importance` ENUM('ordinary', 'important') NOT NULL DEFAULT 'ordinary',
    `created_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_notes_importance` (`importance`),
    KEY `idx_notes_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `notes` (`title`, `text`, `category`, `importance`, `created_at`, `updated_at`) VALUES
('Моя замітка', 'Якийсь текст моєї замітки', 'work', 'important', '2026-12-14 09:00:00', '2026-12-14 09:00:00'),
('Моя замітка', 'Якийсь текст моєї замітки', 'study', 'ordinary', '2026-12-14 08:30:00', '2026-12-14 08:30:00'),
('Моя замітка', 'Якийсь текст моєї замітки', 'home', 'important', '2026-12-13 18:15:00', '2026-12-13 18:15:00'),
('Моя замітка', 'Якийсь текст моєї замітки', 'ideas', 'ordinary', '2026-12-12 12:00:00', '2026-12-12 12:00:00'),
('Моя замітка', 'Якийсь текст моєї замітки', 'home', 'important', '2026-12-11 10:45:00', '2026-12-11 10:45:00'),
('Моя замітка', 'Якийсь текст моєї замітки', 'ideas', 'ordinary', '2026-12-10 16:20:00', '2026-12-10 16:20:00');
