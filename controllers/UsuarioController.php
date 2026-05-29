<?php

class UsuarioController extends BaseController
{
    public static function create(PDO $db, array $body): void
    {
        self::requireAuth($db, true);
        if (empty($body['username']) || empty($body['password'])) {
            self::sendJson(['error' => 'Usuario y contraseña son obligatorios'], 400);
        }
        if (User::findByUsername($db, $body['username'])) {
            self::sendJson(['error' => 'El nombre de usuario ya existe'], 409);
        }

        $role = 'lector';
        if (!empty($body['role']) && $body['role'] === 'bibliotecario') {
            $role = 'bibliotecario';
        }

        $user = User::create($db, $body['username'], $body['password'], $role);
        self::sendJson(['id' => $user['id'], 'username' => $user['username'], 'role' => $user['role']], 201);
    }

    public static function list(PDO $db): void
    {
        self::requireAuth($db, true);
        self::sendJson(User::listAll($db));
    }

    public static function delete(PDO $db, int $id): void
    {
        $currentUser = self::requireAuth($db, true);
        if ((int)$currentUser['id'] === $id) {
            self::sendJson(['error' => 'No puede eliminar su propio usuario'], 400);
        }

        $user = User::findById($db, $id);
        if (!$user) {
            self::sendJson(['error' => 'Usuario no encontrado'], 404);
        }
        if (strtolower($user['username']) === 'admin') {
            self::sendJson(['error' => 'El usuario admin no puede eliminarse'], 400);
        }

        $activeLoans = Prestamo::findActiveByUser($db, $id);
        foreach ($activeLoans as $loan) {
            Prestamo::returnLoan($db, (int)$loan['id']);
            Libro::setAvailability($db, (int)$loan['libro_id'], true);
        }

        $deleted = User::delete($db, $id);
        if (!$deleted) {
            self::sendJson(['error' => 'No se pudo eliminar el usuario'], 500);
        }

        self::sendJson(['success' => true, 'returned_loans' => count($activeLoans)]);
    }
}
