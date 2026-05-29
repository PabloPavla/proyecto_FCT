<?php

class AuthController extends BaseController
{
    public static function login(PDO $db, array $body): void
    {
        if (empty($body['username']) || empty($body['password'])) {
            self::sendJson(['error' => 'Usuario y contraseña son obligatorios'], 400);
        }

        $user = User::findByUsername($db, $body['username']);
        if (!$user || !password_verify($body['password'], $user['password_hash'])) {
            self::sendJson(['error' => 'Credenciales inválidas'], 401);
        }

        $token = bin2hex(random_bytes(16));
        User::updateToken($db, (int)$user['id'], $token);

        self::sendJson(['token' => $token, 'user' => ['id' => $user['id'], 'username' => $user['username'], 'role' => $user['role']]]);
    }

    public static function register(PDO $db, array $body): void
    {
        if (empty($body['username']) || empty($body['password'])) {
            self::sendJson(['error' => 'Usuario y contraseña son obligatorios'], 400);
        }

        $role = 'lector';

        if (User::findByUsername($db, $body['username'])) {
            self::sendJson(['error' => 'El nombre de usuario ya existe'], 409);
        }

        $user = User::create($db, $body['username'], $body['password'], $role);
        self::sendJson(['token' => $user['token'], 'user' => ['id' => $user['id'], 'username' => $user['username'], 'role' => $user['role']]], 201);
    }
}
