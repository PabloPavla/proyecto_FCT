<?php

class User
{
    public static function findByUsername(PDO $db, string $username)
    {
        $stmt = $db->prepare('SELECT id, username, password_hash, role, token FROM usuarios WHERE username = :username');
        $stmt->execute([':username' => $username]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public static function findByToken(PDO $db, string $token)
    {
        $stmt = $db->prepare('SELECT id, username, role FROM usuarios WHERE token = :token');
        $stmt->execute([':token' => $token]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public static function findById(PDO $db, int $id)
    {
        $stmt = $db->prepare('SELECT id, username, role FROM usuarios WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public static function create(PDO $db, string $username, string $password, string $role = 'lector')
    {
        $hash = password_hash($password, PASSWORD_DEFAULT);
        $token = bin2hex(random_bytes(16));
        $stmt = $db->prepare('INSERT INTO usuarios (username, password_hash, role, token) VALUES (:username, :hash, :role, :token)');
        $stmt->execute([':username' => $username, ':hash' => $hash, ':role' => $role, ':token' => $token]);
        return ['id' => $db->lastInsertId(), 'username' => $username, 'role' => $role, 'token' => $token];
    }

    public static function updateToken(PDO $db, int $id, string $token)
    {
        $stmt = $db->prepare('UPDATE usuarios SET token = :token WHERE id = :id');
        $stmt->execute([':token' => $token, ':id' => $id]);
    }

    public static function delete(PDO $db, int $id)
    {
        $stmt = $db->prepare('DELETE FROM usuarios WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->rowCount() > 0;
    }

    public static function listAll(PDO $db)
    {
        $stmt = $db->query('SELECT id, username, role FROM usuarios ORDER BY id');
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }
}
