<?php

class BaseController
{
    public static function sendJson($data, int $status = 200): void
    {
        http_response_code($status);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($data, JSON_UNESCAPED_UNICODE);
        exit;
    }

    public static function getJsonBody(): array
    {
        $body = json_decode(file_get_contents('php://input'), true);
        return is_array($body) ? $body : [];
    }

    public static function getBearerToken(): ?string
    {
        $header = null;
        if (function_exists('getallheaders')) {
            $headers = getallheaders();
            $header = $headers['Authorization'] ?? $headers['authorization'] ?? null;
        }
        if (!$header && isset($_SERVER['HTTP_AUTHORIZATION'])) {
            $header = $_SERVER['HTTP_AUTHORIZATION'];
        }
        if (!$header) {
            return null;
        }
        return trim(str_replace('Bearer', '', $header));
    }

    public static function requireAuth(PDO $db, bool $mustBeLibrarian = false): array
    {
        $token = self::getBearerToken();
        if (!$token) {
            self::sendJson(['error' => 'Autorización requerida'], 401);
        }

        $user = User::findByToken($db, $token);
        if (!$user) {
            self::sendJson(['error' => 'Token inválido'], 401);
        }
        if ($mustBeLibrarian && $user['role'] !== 'bibliotecario') {
            self::sendJson(['error' => 'Acceso denegado'], 403);
        }
        return $user;
    }

    public static function validateLibroData(array $data, bool $requireAll = true): void
    {
        $required = ['titulo', 'autor', 'anio'];
        foreach ($required as $field) {
            if ($requireAll && empty($data[$field])) {
                self::sendJson(['error' => "El campo $field es obligatorio"], 400);
            }
        }
        if (isset($data['anio']) && $data['anio'] !== '' && !is_numeric($data['anio'])) {
            self::sendJson(['error' => 'El año debe ser numérico'], 400);
        }
    }
}
