# Bookstore Inventory API

API REST construida con Django y Django REST Framework para gestionar libros en memoria (sin persistencia en base de datos).

## Requisitos

- Python 3.11+
- pip
- Entorno virtual (recomendado)
- Acceso a internet para el endpoint de calculo de precio (consulta tipo de cambio)

## Instalación

1. Clonar el repositorio y entrar al proyecto.
2. Crear y activar entorno virtual.
3. Instalar dependencias.

### Windows (PowerShell)

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux / macOS

```bash
python -m venv env
source env/bin/activate
pip install -r requirements.txt
```

## Ejecucion

Iniciar servidor de desarrollo:

```bash
python manage.py runserver
```

Base URL local:

```text
http://127.0.0.1:8000/api
```

## Docker

Construir la imagen:

```bash
docker build -t bookstore-inventory-api .
```

Ejecutar el contenedor con nombre fijo:

```bash
docker run --rm --name bookstore-inventory-api -p 8000:8000 bookstore-inventory-api
```

La API quedara disponible en:

```text
http://localhost:8000/api
```

Si ya existe un contenedor con ese nombre, eliminarlo antes de iniciar:

```bash
docker rm -f bookstore-inventory-api
```

## Notas importantes

- La capa de datos es en memoria (repositorio volatil).
- Los cambios se pierden al reiniciar el proceso.
- Existe un libro semilla al iniciar la app.
- Si falla la API externa de tasas de cambio, el calculo usa tasa por defecto = 1.

## Modelo Book

Campos principales:

- id
- title
- author
- isbn
- cost_usd
- selling_price_local
- stock_quantity
- category
- supplier_country
- created_at
- updated_at

Reglas de negocio (serializer):

- cost_usd > 0
- stock_quantity >= 0
- isbn con formato valido de 10 o 13 digitos (acepta guiones/espacios)

## Endpoints y ejemplos

### 1) Listar libros

GET /api/books/

Filtros y paginacion disponibles por query params:

- page
- page_size
- category
- threshold (stock_quantity maximo)

Ejemplo:

```bash
curl "http://127.0.0.1:8000/api/books/?page=1&page_size=5&category=Literatura%20Clasica&threshold=30"
```

### 2) Crear libro

POST /api/books/

```bash
curl -X POST "http://127.0.0.1:8000/api/books/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Cien anios de soledad",
    "author": "Gabriel Garcia Marquez",
    "isbn": "9780307474728",
    "cost_usd": 20.50,
    "selling_price_local": null,
    "stock_quantity": 12,
    "category": "Realismo Magico",
    "supplier_country": "CO"
  }'
```

### 3) Obtener libro por id

GET /api/books/{id}/

```bash
curl "http://127.0.0.1:8000/api/books/1/"
```

### 4) Actualizar libro completo

PUT /api/books/{id}/

```bash
curl -X PUT "http://127.0.0.1:8000/api/books/1/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "El Quijote",
    "author": "Miguel de Cervantes",
    "isbn": "9788437604947",
    "cost_usd": 18.00,
    "selling_price_local": null,
    "stock_quantity": 20,
    "category": "Literatura Clasica",
    "supplier_country": "ES"
  }'
```

### 5) Actualizar libro parcial

PATCH /api/books/{id}/

```bash
curl -X PATCH "http://127.0.0.1:8000/api/books/1/" \
  -H "Content-Type: application/json" \
  -d '{
    "stock_quantity": 8
  }'
```

### 6) Eliminar libro

DELETE /api/books/{id}/

```bash
curl -X DELETE "http://127.0.0.1:8000/api/books/1/"
```

### 7) Calcular precio local

POST /api/books/{id}/calculate-price/

Body esperado:

- local_currency: codigo de moneda de 3 letras (por ejemplo VES, EUR, COP)
- margin_percentage: porcentaje de margen (numero >= 0)

```bash
curl -X POST "http://127.0.0.1:8000/api/books/1/calculate-price/" \
  -H "Content-Type: application/json" \
  -d '{
    "local_currency": "VES",
    "margin_percentage": 40
  }'
```

Respuesta (un solo nivel JSON):

```json
{
  "id": 1,
  "title": "El Quijote",
  "author": "Miguel de Cervantes",
  "isbn": "978-84-376-0494-7",
  "cost_usd": 15.99,
  "selling_price_local": 805.12,
  "stock_quantity": 25,
  "category": "Literatura Clasica",
  "supplier_country": "ES",
  "created_at": "2025-01-15T10:30:00Z",
  "updated_at": "2026-03-31T15:00:00Z",
  "local_currency": "VES",
  "margin_percentage": 40.0,
  "exchange_rate": 36.0
}
```

## Errores comunes

- 400: datos invalidos (por ejemplo threshold invalido o margin_percentage negativo)
- 404: libro no encontrado
- 502: moneda no disponible en la respuesta de tasas de cambio

## Verificacion rapida

```bash
python manage.py check
```
