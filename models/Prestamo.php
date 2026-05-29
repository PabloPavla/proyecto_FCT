<?php

class Prestamo
{
    public static function activeAll(PDO $db)
    {
        $query = 'SELECT p.id, p.libro_id, p.usuario_id, p.prestamo_fecha, u.username AS usuario, l.titulo AS libro
            FROM prestamos p
            JOIN usuarios u ON p.usuario_id = u.id
            JOIN libros l ON p.libro_id = l.id
            WHERE p.devolucion_fecha IS NULL
            ORDER BY p.id';
        $stmt = $db->query($query);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public static function find(PDO $db, int $id)
    {
        $stmt = $db->prepare('SELECT * FROM prestamos WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public static function findActiveByUser(PDO $db, int $usuarioId)
    {
        $stmt = $db->prepare('SELECT * FROM prestamos WHERE usuario_id = :usuario_id AND devolucion_fecha IS NULL');
        $stmt->execute([':usuario_id' => $usuarioId]);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public static function create(PDO $db, int $libroId, int $usuarioId)
    {
        $stmt = $db->prepare('INSERT INTO prestamos (libro_id, usuario_id, prestamo_fecha) VALUES (:libro_id, :usuario_id, :fecha)');
        $stmt->execute([':libro_id' => $libroId, ':usuario_id' => $usuarioId, ':fecha' => date('Y-m-d H:i:s')]);
        return (int)$db->lastInsertId();
    }

    public static function returnLoan(PDO $db, int $id)
    {
        $stmt = $db->prepare('UPDATE prestamos SET devolucion_fecha = :fecha WHERE id = :id');
        $stmt->execute([':fecha' => date('Y-m-d H:i:s'), ':id' => $id]);
        return $stmt->rowCount() > 0;
    }
}
