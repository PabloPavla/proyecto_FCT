<?php

class Libro
{
    public static function all(PDO $db)
    {
        $stmt = $db->query('SELECT id, titulo, autor, anio, disponible FROM libros ORDER BY id');
        $libros = $stmt->fetchAll(PDO::FETCH_ASSOC);
        foreach ($libros as &$libro) {
            $libro['disponible'] = boolval($libro['disponible']);
        }
        return $libros;
    }

    public static function find(PDO $db, int $id)
    {
        $stmt = $db->prepare('SELECT id, titulo, autor, anio, disponible FROM libros WHERE id = :id');
        $stmt->execute([':id' => $id]);
        $libro = $stmt->fetch(PDO::FETCH_ASSOC);
        if ($libro) {
            $libro['disponible'] = boolval($libro['disponible']);
        }
        return $libro;
    }

    public static function create(PDO $db, array $data)
    {
        $stmt = $db->prepare('INSERT INTO libros (titulo, autor, anio, disponible) VALUES (:titulo, :autor, :anio, :disponible)');
        $stmt->execute([
            ':titulo' => $data['titulo'],
            ':autor' => $data['autor'],
            ':anio' => intval($data['anio']),
            ':disponible' => (!isset($data['disponible']) || $data['disponible']) ? 1 : 0,
        ]);
        return (int)$db->lastInsertId();
    }

    public static function update(PDO $db, int $id, array $data)
    {
        $currentLibro = self::find($db, $id);
        if (!$currentLibro) {
            return false;
        }
        $titulo = isset($data['titulo']) ? $data['titulo'] : $currentLibro['titulo'];
        $autor = isset($data['autor']) ? $data['autor'] : $currentLibro['autor'];
        $anio = isset($data['anio']) ? intval($data['anio']) : intval($currentLibro['anio']);
        $disponible = isset($data['disponible']) 
            ? ($data['disponible'] ? 1 : 0) 
            : ($currentLibro['disponible'] ? 1 : 0);

        $stmt = $db->prepare('UPDATE libros SET titulo = :titulo, autor = :autor, anio = :anio, disponible = :disponible WHERE id = :id');
        $stmt->execute([
            ':titulo' => $titulo,
            ':autor' => $autor,
            ':anio' => $anio,
            ':disponible' => $disponible,
            ':id' => $id,
        ]);
        return $stmt->rowCount() > 0;
    }

    public static function delete(PDO $db, int $id)
    {
        $stmt = $db->prepare('DELETE FROM libros WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->rowCount() > 0;
    }

    public static function setAvailability(PDO $db, int $id, bool $available)
    {
        $stmt = $db->prepare('UPDATE libros SET disponible = :disponible WHERE id = :id');
        $stmt->execute([':disponible' => $available ? 1 : 0, ':id' => $id]);
    }
}
