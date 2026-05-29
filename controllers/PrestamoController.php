<?php

class PrestamoController extends BaseController
{
    public static function list(PDO $db): void
    {
        self::requireAuth($db, false);
        self::sendJson(Prestamo::activeAll($db));
    }

    public static function create(PDO $db, array $body): void
    {
        $user = self::requireAuth($db, false);
        if (empty($body['libro_id'])) {
            self::sendJson(['error' => 'El campo libro_id es obligatorio'], 400);
        }

        $libro = Libro::find($db, (int)$body['libro_id']);
        if (!$libro) {
            self::sendJson(['error' => 'Libro no encontrado'], 404);
        }
        if (!$libro['disponible']) {
            self::sendJson(['error' => 'El libro no está disponible'], 400);
        }

        $usuarioId = (int)$user['id'];
        if ($user['role'] === 'bibliotecario' && !empty($body['usuario_id'])) {
            $stmt = $db->prepare('SELECT id FROM usuarios WHERE id = :id');
            $stmt->execute([':id' => (int)$body['usuario_id']]);
            if (!$stmt->fetch()) {
                self::sendJson(['error' => 'El usuario especificado no existe'], 404);
            }
            $usuarioId = (int)$body['usuario_id'];
        }

        $id = Prestamo::create($db, (int)$body['libro_id'], $usuarioId);
        Libro::setAvailability($db, (int)$body['libro_id'], false);
        self::sendJson(['id' => $id], 201);
    }

    public static function returnLoan(PDO $db, int $id): void
    {
        $user = self::requireAuth($db, false);
        $prestamo = Prestamo::find($db, $id);
        if (!$prestamo) {
            self::sendJson(['error' => 'Préstamo no encontrado'], 404);
        }
        if ($prestamo['devolucion_fecha'] !== null) {
            self::sendJson(['error' => 'El préstamo ya fue devuelto'], 400);
        }
        if ($user['role'] !== 'bibliotecario' && $user['id'] != $prestamo['usuario_id']) {
            self::sendJson(['error' => 'No tiene permiso para devolver este préstamo'], 403);
        }

        Prestamo::returnLoan($db, $id);
        Libro::setAvailability($db, (int)$prestamo['libro_id'], true);
        self::sendJson(['success' => true]);
    }
}
