CREATE DATABASE IF NOT EXISTS korochki_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE korochki_db;

-- Таблица пользователей
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    fio VARCHAR(150) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100) NOT NULL,
    role ENUM('user', 'admin') DEFAULT 'user'
) ENGINE=InnoDB;

-- Таблица заявок
CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    course_name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    payment_method ENUM('наличными', 'переводом по номеру телефона') NOT NULL,
    status ENUM('Новая', 'Идет обучение', 'Обучение завершено') DEFAULT 'Новая',
    review TEXT DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Создание дефолтного администратора (Модуль 1, п.25)
INSERT INTO users (username, password, fio, phone, email, role)
VALUES ('Admin', 'KorokNET', 'Администратор Портала', '8(000)000-00-00', 'admin@korochki.ru', 'admin')
ON DUPLICATE KEY UPDATE username=username;