<?php
$loginContext = stream_context_create([
    'http' => [
        'method' => 'POST',
        'header' => "Content-Type: application/json\r\n",
        'content' => json_encode(['username' => 'admin', 'password' => 'admin123']),
    ],
]);
$loginResponse = file_get_contents('http://localhost:8000/api/login', false, $loginContext);
var_dump($loginResponse);
var_dump(bin2hex($loginResponse));
$loginData = json_decode($loginResponse, true);
var_dump(json_last_error(), json_last_error_msg());
var_dump($loginData);
$token = $loginData['token'] ?? null;
var_dump($token);

$createContext = stream_context_create([
    'http' => [
        'method' => 'POST',
        'header' => "Content-Type: application/json\r\nAuthorization: Bearer {$token}\r\n",
        'content' => json_encode(['titulo' => 'Libro de prueba', 'autor' => 'Autor', 'anio' => 2026, 'disponible' => true]),
    ],
]);
$response = file_get_contents('http://localhost:8000/api/libros', false, $createContext);
var_dump($response);
