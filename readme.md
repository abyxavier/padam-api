# Padam Backend: AI Movie Recommender

A high-performance FastAPI backend that provides semantic movie recommendations based on plot, genre, and text analysis using vector embeddings and PostgreSQL `pgvector`.

---

## � Docker Setup (Recommended for Development)

For a streamlined development experience, it is highly recommended to use Docker Compose to manage both the PostgreSQL database and the FastAPI backend.

1.  **Ensure Docker Desktop is running.**
2.  **Navigate to the project root:** Open a terminal in the main `Padam` directory (e.g., `c:\Users\abyxa\Desktop\PersonalProject\Padam`).
3.  **Build and start services:**
    ```powershell
    docker compose up --build -d
    ```
    This command will build the backend Docker image, start the PostgreSQL database, and run the FastAPI backend in detached mode.
4.  **Run Database Migrations and Seed Data:** Once the containers are running, execute the following commands inside the `padam-backend-app` container to set up the database schema and populate it with initial data:
    ```powershell
    docker exec -it padam-backend-app alembic upgrade head
    docker exec -it padam-backend-app python scripts/seed_movies.py
    ```
5.  **Access the application:** The FastAPI backend will be accessible at `http://localhost:8000`.
6.  **Stop services:** To stop the containers, run:
    ```powershell
    docker compose down
    ```

---

## �🚀 Quick Start

### 1. Set Up Environment Variables
Create a `.env` file in the root folder with:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
OPEN_AI_KEY=your_optional_openai_key
HF_HUB_DISABLE_SYMLINKS_WARNING=1
```

### 2. Install Dependencies
Make sure your virtual environment is active and run:
```powershell
pip install -r requirements.txt
```

### 3. Run Database Migrations
Deploy the database schema using Alembic:
```powershell
alembic upgrade head
```

### 4. Seed Movie Data
Run the seeding script to populate the database with Malayalam movies and generate their vector embeddings:
```powershell
python scripts/seed_movies.py
```

### 5. Start the Server
Launch the FastAPI development server:
```powershell
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
You can view the interactive API documentation at: http://127.0.0.1:8000/docs

---

## 🛠️ Architecture and Layout

This project follows a streamlined, flat architecture directly under `src/` to minimize boilerplate code and enhance readability.

```
padam-backend/
├── alembic/            # Database schema migrations
├── scripts/            # Scrapers and seeding scripts
├── src/
│   ├── config.py       # Configuration and .env loading
│   ├── database.py     # SQLAlchemy models, engines, and session manager
│   ├── schemas.py      # Pydantic validation schemas
│   ├── services.py     # AI Embeddings and pgvector recommendation logic
│   └── router.py       # FastAPI router paths and controllers
└── main.py             # Server entrypoint
```

---

## 🔄 Request and Data Flow

The diagram below shows how a semantic movie recommendation request is validated, processed, queried via vector similarity search, and returned to the client:

```mermaid
graph TD
    Client[Client / Frontend] -->|1. HTTP request| Router[router.py]
    Router -->|2. Validate request payload| Schemas[schemas.py]
    Router -->|3. Open session context| DB_Session[database.py]
    Router -->|4. Forward request to service| Services[services.py: MovieRecommendationService]
    Services -->|5. Query nearest neighbors| DB_Table[(Postgres: MovieTable / pgvector)]
    Services -->|6. Generate explanation reasons| Explanation[services.py: ExplanationService]
    Services -->|7. Return result| Router
    Router -->|8. HTTP JSON response| Client
```

### Flow Walkthrough (POST `/api/v1/recommend/`):
1. **Validation**: The request comes in (e.g., `{"movie": "Neythukaran"}`). The router checks it against the `RecommendationRequest` schema in `schemas.py`.
2. **Context Creation**: The router opens an isolated database transaction using `get_db()` context in `database.py`.
3. **Database Vector Search**: The `MovieRecommendationService` in `services.py` fetches the input movie's embedding vector from the database. It then executes a high-performance vector search in PostgreSQL using **`pgvector`**'s `cosine_distance` operator to find the 5 closest movies directly:
   ```python
   similar_movies = (
       self.db.query(MovieTable)
       .filter(MovieTable.id != input_movie.id)
       .order_by(MovieTable.embedding.cosine_distance(input_movie.embedding))
       .limit(5)
       .all()
   )
   ```
4. **Explanation**: The `ExplanationService` generates a readable semantic reason for the recommendation.
5. **Response**: The results are packed into a `RecommendationResult` JSON response and returned to the client.

---

## ⚡ Key Technologies
* **FastAPI**: Async, high-performance web framework for APIs.
* **SQLAlchemy**: Python SQL Toolkit and Object-Relational Mapper (ORM).
* **PostgreSQL + pgvector**: Vector database extensions for fast index-based cosine similarity queries.
* **Sentence-Transformers**: Machine Learning models (specifically `all-MiniLM-L6-v2`) used to compute 384-dimensional embeddings from movie plot details.