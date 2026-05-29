<?php
// Inicializa / seed de la base de datos sin recrearla si ya existe.
require_once __DIR__ . '/../config/database.php';

// Comprobar extensiones necesarias
if (!extension_loaded('pdo_sqlite')) {
    echo "ERROR: La extensión pdo_sqlite no está habilitada in PHP.\n";
    echo "Habilítala editando tu php.ini y activando: extension=pdo_sqlite\n";
    exit(1);
}

if (!extension_loaded('sqlite3')) {
    echo "AVISO: La extensión sqlite3 no está habilitada. No es estrictamente necesaria, pero recomendable.\n";
}

try {
    $db = getDatabaseConnection();
} catch (Exception $e) {
    echo "ERROR: No se puede conectar/crear la base de datos: " . $e->getMessage() . "\n";
    exit(1);
}

// Seed libros si tabla vacía
try {
    $count = (int)$db->query('SELECT COUNT(*) FROM libros')->fetchColumn();
} catch (Exception $e) {
    echo "ERROR al comprobar libros: " . $e->getMessage() . "\n";
    exit(1);
}

if ($count > 0) {
    echo "La base de datos ya contiene $count libro(s). No se añadirá seed.\n";
    exit(0);
}

$books = [
    ['titulo' => 'Cien años de soledad', 'autor' => 'Gabriel García Márquez', 'anio' => 1967, 'disponible' => 1],
    ['titulo' => 'Don Quijote de la Mancha', 'autor' => 'Miguel de Cervantes', 'anio' => 1605, 'disponible' => 1],
    ['titulo' => 'El Principito', 'autor' => 'Antoine de Saint-Exupéry', 'anio' => 1943, 'disponible' => 1],
];

$insert = $db->prepare('INSERT INTO libros (titulo, autor, anio, disponible) VALUES (:titulo, :autor, :anio, :disponible)');
foreach ($books as $b) {
    $insert->execute([':titulo' => $b['titulo'], ':autor' => $b['autor'], ':anio' => $b['anio'], ':disponible' => $b['disponible']]);
}

echo "Seed completado: se insertaron " . count($books) . " libros.\n";
exit(0);
