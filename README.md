# API de Gestión de Biblioteca Municipal 📚

API desarrollada con FastAPI y PostgreSQL para gestionar autores, categorías, libros, miembros y préstamos de una biblioteca municipal, incluyendo relaciones entre entidades y lógica de negocio básica.

La base de datos PostgreSQL se ejecuta dentro de un contenedor de Docker, mientras que la aplicación FastAPI se ejecuta localmente.

---
## ✅ Prerrequisitos

* Python 3.8+
* Docker Desktop (corriendo)
* Un cliente HTTP (Postman, Insomnia, Bruno)

---
## 🛠️ Cómo Correr el Proyecto (Primera Vez)

1.  **Clonar el Repositorio:**
    ```bash
    git clone <URL_DEL_REPOSITORIO>
    cd biblioteca_api
    ```

2.  **Levantar la Base de Datos:**
    ```bash
    docker compose up -d
    ```

3.  **Configurar Entorno Virtual:**
    ```bash
    python -m venv env
    # Windows PowerShell:
    .\env\Scripts\Activate
    # macOS/Linux:
    source env/bin/activate
    ```

4.  **Instalar Dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Poblar la Base de Datos (Opcional pero Recomendado):**
    Este script creará datos iniciales (autores, libros, etc.).
    ```bash
    python seed.py
    ```

6.  **Iniciar la Aplicación FastAPI:**
    ```bash
    uvicorn app.main:app --reload
    ```
    La API estará disponible en `http://127.0.0.1:8000` y la documentación interactiva en `http://127.0.0.1:8000/docs`.

---
## 🏃‍♂️ Cómo Correr el Proyecto (Subsecuentes Veces)

1.  **Iniciar Base de Datos:** `docker compose up -d`
2.  **Activar Entorno Virtual:** (Ver paso 3 arriba)
3.  **Iniciar Aplicación:** `uvicorn app.main:app --reload`

---
##  E-R Diagrama (ASCII)

```
+-----------+       +-----------+       +-----------+
|  authors  |       |   books   |       | categories|
+-----------+       +-----------+       +-----------+
| author_id (PK)|---<| author_id (FK)|   | category_id (PK)|
| first_name|       | book_id (PK)|---|>| category_id (FK)|
| last_name |       | isbn (UQ) |       | name (UQ) |
| ...       |       | title     |       | ...       |
+-----------+       | ...       |       +-----------+
                    +-----------+
                          |
                          |
                          v
+-----------+       +-----------+
|  members  |       |   loans   |
+-----------+       +-----------+
| member_id (PK)|---<| member_id (FK)|
| email (UQ)|       | loan_id (PK)|
| first_name|       | book_id (FK)|--> (Referencia a books)
| last_name |       | loan_date |
| ...       |       | due_date  |
+-----------+       | ...       |
                    +-----------+
```
*(PK = Primary Key, FK = Foreign Key, UQ = Unique)*

---
## 📝 Decisiones de Diseño

* **Relaciones con ForeignKey:** Se implementaron todas las relaciones (1:N) usando `ForeignKey` a nivel de base de datos para garantizar la integridad referencial. SQLAlchemy `relationship` se usó para facilitar la navegación en el código.
* **Actualización de Copias:** La lógica para decrementar/incrementar `available_copies` se incluyó directamente en las funciones CRUD `create_loan` y `return_loan` para asegurar que ocurra dentro de la misma transacción.
* **Fechas Automáticas:** Se usó `server_default=func.now()` o `func.current_date()` para campos como `created_at`, `membership_date`, y `loan_date` para que la base de datos gestione la hora/fecha de creación.
* **Validaciones:** Se añadieron validaciones básicas en los endpoints `POST` para verificar la existencia de FKs (autor, categoría) y condiciones de negocio (copias disponibles, miembro activo). También se añadieron validaciones de unicidad (ISBN, email, nombre de categoría).
* **Schemas Anidados:** Los schemas de lectura (`Book`, `Loan`) incluyen schemas anidados de sus relaciones (`Author`, `Category`, `Member`) para devolver información más completa en las respuestas GET. Se usó `joinedload` en CRUD para optimizar estas consultas.
* **Borrado Restringido (Bonus):** Se implementó una lógica simple en las funciones `delete_` para prevenir el borrado de autores/libros/miembros si tienen registros dependientes activos.
* **Cálculo de Multa (Bonus):** Se añadió un cálculo básico de multa en `return_loan` basado en los días de retraso.
* **Endpoints de Reportes (Bonus):** Se implementaron consultas básicas para los reportes solicitados, usando `join`, `group_by`, `count`, y `distinct` de SQLAlchemy.

---
## 🧪 Cómo Probar la API

1.  Abre Postman (o tu cliente HTTP preferido).
2.  Importa la colección `Biblioteca.postman_collection.json`.
3.  Asegúrate de que la API y la base de datos estén corriendo.
4.  Ejecuta las peticiones siguiendo un orden lógico (ej. crear autor/categoría -> crear libro -> crear miembro -> crear préstamo -> devolver préstamo -> probar endpoints relacionales y de reportes). Usa IDs devueltos por las peticiones POST para las peticiones GET/PUT/DELETE subsiguientes.
