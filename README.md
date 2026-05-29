# Sistema de Gestión de Biblioteca

Este proyecto contiene el backend API REST en PHP para gestionar una biblioteca.

## Backend PHP

### Requisitos

- PHP 7.4+ con soporte SQLite.

### Estructura recomendada

- `backend/index.php`
- `backend/config/`
- `backend/models/`
- `backend/controllers/`
- `backend/data/`

### Ejecutar

1. Abrir una terminal en `backend/`.
2. Ejecutar:

```powershell
php -S localhost:8000
```
3. En otro terminal
   
```powershell
pythom app\main.py
```

### Credenciales administrador

- Usuario: `admin`
- Contraseña: `admin123`
- Rol: `bibliotecario`

### Credenciales usuario ejemplo

- Usuario: `Prueba1`
- Contraseña: `123`
- Rol: `lector`

## API REST

Endpoints disponibles:

- `POST /api/login`
- `POST /api/register`
- `GET /api/libros`
- `POST /api/libros`
- `PUT /api/libros/{id}`
- `DELETE /api/libros/{id}`
- `GET /api/usuarios`
- `POST /api/usuarios`
- `GET /api/prestamos`
- `POST /api/prestamos`
- `PUT /api/prestamos/{id}/devolver`

Formato: JSON.

## Base de datos

Tablas:

- `usuarios`
- `libros`
- `prestamo`
