<?php
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/models/User.php';
require_once __DIR__ . '/models/Libro.php';
require_once __DIR__ . '/models/Prestamo.php';
require_once __DIR__ . '/controllers/BaseController.php';
require_once __DIR__ . '/controllers/AuthController.php';
require_once __DIR__ . '/controllers/LibroController.php';
require_once __DIR__ . '/controllers/UsuarioController.php';
require_once __DIR__ . '/controllers/PrestamoController.php';

$db = getDatabaseConnection();
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$path = rtrim($path, '/');
$method = $_SERVER['REQUEST_METHOD'];
$body = BaseController::getJsonBody();

if (strpos($path, '/api') !== 0) {
    BaseController::sendJson([
        'message' => 'API Biblioteca funcionando',
        'endpoints' => [
            'POST /api/login',
            'POST /api/register',
            'GET /api/libros',
            'POST /api/libros',
            'PUT /api/libros/{id}',
            'DELETE /api/libros/{id}',
            'GET /api/usuarios',
            'POST /api/usuarios',
            'DELETE /api/usuarios/{id}',
            'GET /api/prestamos',
            'POST /api/prestamos',
            'PUT /api/prestamos/{id}/devolver',
        ],
    ]);
}

switch (true) {
    case $path === '/api/login' && $method === 'POST':
        AuthController::login($db, $body);
        break;

    case $path === '/api/register' && $method === 'POST':
        AuthController::register($db, $body);
        break;

    case $path === '/api/libros' && $method === 'GET':
        LibroController::list($db);
        break;

    case $path === '/api/libros' && $method === 'POST':
        LibroController::create($db, $body);
        break;

    case preg_match('#^/api/libros/([0-9]+)$#', $path, $matches) && $method === 'PUT':
        LibroController::update($db, $body, (int)$matches[1]);
        break;

    case preg_match('#^/api/libros/([0-9]+)$#', $path, $matches) && $method === 'DELETE':
        LibroController::delete($db, (int)$matches[1]);
        break;

    case $path === '/api/usuarios' && $method === 'GET':
        UsuarioController::list($db);
        break;

    case $path === '/api/usuarios' && $method === 'POST':
        UsuarioController::create($db, $body);
        break;

    case preg_match('#^/api/usuarios/([0-9]+)$#', $path, $matches) && $method === 'DELETE':
        UsuarioController::delete($db, (int)$matches[1]);
        break;

    case $path === '/api/prestamos' && $method === 'GET':
        PrestamoController::list($db);
        break;

    case $path === '/api/prestamos' && $method === 'POST':
        PrestamoController::create($db, $body);
        break;

    case preg_match('#^/api/prestamos/([0-9]+)/devolver$#', $path, $matches) && $method === 'PUT':
        PrestamoController::returnLoan($db, (int)$matches[1]);
        break;

    default:
        BaseController::sendJson(['error' => 'Endpoint no encontrado'], 404);
        break;
}
