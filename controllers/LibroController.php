<?php

class LibroController extends BaseController
{
    public static function list(PDO $db): void
    {
        self::sendJson(Libro::all($db));
    }

    public static function create(PDO $db, array $body): void
    {
        self::requireAuth($db, true);
        self::validateLibroData($body);
        $id = Libro::create($db, $body);
        self::sendJson(['id' => $id], 201);
    }

    public static function update(PDO $db, array $body, int $id): void
    {
        self::requireAuth($db, true);
        self::validateLibroData($body, false);
        if (!Libro::find($db, $id)) {
            self::sendJson(['error' => 'Libro no encontrado'], 404);
        }
        Libro::update($db, $id, $body);
        self::sendJson(['success' => true]);
    }

    public static function delete(PDO $db, int $id): void
    {
        self::requireAuth($db, true);
        if (!Libro::delete($db, $id)) {
            self::sendJson(['error' => 'Libro no encontrado'], 404);
        }
        self::sendJson(['success' => true]);
    }
}
