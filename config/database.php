<?php

function getDatabaseConnection()
{
    $dbFile = __DIR__ . '/../data/library.db';
    if (!file_exists($dbFile)) {
        initDatabase($dbFile);
    }

    $db = new PDO('sqlite:' . $dbFile);
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    return $db;
}

function initDatabase($dbFile)
{
    $dir = dirname($dbFile);
    if (!is_dir($dir)) {
        mkdir($dir, 0755, true);
    }

    $db = new PDO('sqlite:' . $dbFile);
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

    $db->exec('CREATE TABLE usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        token TEXT
    )');

    $db->exec('CREATE TABLE libros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        autor TEXT NOT NULL,
        anio INTEGER NOT NULL,
        disponible INTEGER NOT NULL DEFAULT 1
    )');

    $db->exec('CREATE TABLE prestamos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        libro_id INTEGER NOT NULL,
        usuario_id INTEGER NOT NULL,
        prestamo_fecha TEXT NOT NULL,
        devolucion_fecha TEXT,
        FOREIGN KEY(libro_id) REFERENCES libros(id),
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
    )');

    $hash = password_hash('admin123', PASSWORD_DEFAULT);
    $token = bin2hex(random_bytes(16));
    $stmt = $db->prepare('INSERT INTO usuarios (username, password_hash, role, token) VALUES (:username, :hash, :role, :token)');
    $stmt->execute([':username' => 'admin', ':hash' => $hash, ':role' => 'bibliotecario', ':token' => $token]);
}
