import sqlite3
import json
from datetime import datetime
from typing import Optional
from supabase import create_client, Client
from app.core.config import Config


class Database:
    """Database wrapper supporting both SQLite (local) and Supabase (production)."""

    _sqlite_conn = None
    _supabase_client: Client = None

    @classmethod
    def _get_sqlite_connection(cls):
        """Get or create SQLite connection."""
        if cls._sqlite_conn is None:
            cls._sqlite_conn = sqlite3.connect(Config.SQLITE_DB_PATH, check_same_thread=False)
            cls._sqlite_conn.row_factory = sqlite3.Row
            cls._init_sqlite_schema()
        return cls._sqlite_conn

    @classmethod
    def _init_sqlite_schema(cls):
        """Initialize SQLite database schema."""
        conn = cls._sqlite_conn
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                raw_text TEXT NOT NULL,
                parsed_data TEXT NOT NULL,
                embedding TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()

    @classmethod
    def _get_supabase_client(cls) -> Client:
        """Get or create Supabase client."""
        if cls._supabase_client is None:
            cls._supabase_client = create_client(
                Config.SUPABASE_URL,
                Config.SUPABASE_KEY
            )
        return cls._supabase_client

    @classmethod
    def save_resume(cls, filename: str, raw_text: str, parsed_data: dict, embedding: list[float]) -> dict:
        """
        Store a parsed resume with embedding.

        Args:
            filename: Original uploaded filename
            raw_text: Extracted raw text
            parsed_data: Structured JSON from AI parsing
            embedding: Vector embedding of the resume

        Returns:
            The inserted record
        """
        if Config.DATABASE_MODE == "local":
            return cls._save_resume_sqlite(filename, raw_text, parsed_data, embedding)
        else:
            return cls._save_resume_supabase(filename, raw_text, parsed_data, embedding)

    @classmethod
    def _save_resume_sqlite(cls, filename: str, raw_text: str, parsed_data: dict, embedding: list[float]) -> dict:
        """Save resume to SQLite."""
        import uuid
        conn = cls._get_sqlite_connection()
        cursor = conn.cursor()

        record_id = str(uuid.uuid4())
        created_at = datetime.utcnow().isoformat()

        cursor.execute("""
            INSERT INTO resumes (id, filename, raw_text, parsed_data, embedding, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            record_id,
            filename,
            raw_text,
            json.dumps(parsed_data),
            json.dumps(embedding),
            created_at
        ))

        conn.commit()

        return {
            "id": record_id,
            "filename": filename,
            "raw_text": raw_text,
            "parsed_data": parsed_data,
            "embedding": embedding,
            "created_at": created_at
        }

    @classmethod
    def _save_resume_supabase(cls, filename: str, raw_text: str, parsed_data: dict, embedding: list[float]) -> dict:
        """Save resume to Supabase."""
        client = cls._get_supabase_client()

        record = {
            "filename": filename,
            "raw_text": raw_text,
            "parsed_data": parsed_data,
            "embedding": embedding,
        }

        result = client.table("resumes").insert(record).execute()
        return result.data[0] if result.data else None

    @classmethod
    def get_resume(cls, resume_id: str) -> Optional[dict]:
        """Fetch a resume by its ID."""
        if Config.DATABASE_MODE == "local":
            return cls._get_resume_sqlite(resume_id)
        else:
            return cls._get_resume_supabase(resume_id)

    @classmethod
    def _get_resume_sqlite(cls, resume_id: str) -> Optional[dict]:
        """Get resume from SQLite."""
        conn = cls._get_sqlite_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
        row = cursor.fetchone()

        if not row:
            return None

        return {
            "id": row["id"],
            "filename": row["filename"],
            "raw_text": row["raw_text"],
            "parsed_data": json.loads(row["parsed_data"]),
            "embedding": json.loads(row["embedding"]),
            "created_at": row["created_at"]
        }

    @classmethod
    def _get_resume_supabase(cls, resume_id: str) -> Optional[dict]:
        """Get resume from Supabase."""
        client = cls._get_supabase_client()
        result = client.table("resumes").select("*").eq("id", resume_id).execute()
        return result.data[0] if result.data else None

    @classmethod
    def get_all_resumes(cls, limit: int = 50) -> list:
        """Fetch all resumes, most recent first."""
        if Config.DATABASE_MODE == "local":
            return cls._get_all_resumes_sqlite(limit)
        else:
            return cls._get_all_resumes_supabase(limit)

    @classmethod
    def _get_all_resumes_sqlite(cls, limit: int = 50) -> list:
        """Get all resumes from SQLite."""
        conn = cls._get_sqlite_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, filename, created_at, parsed_data
            FROM resumes
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        return [
            {
                "id": row["id"],
                "filename": row["filename"],
                "created_at": row["created_at"],
                "parsed_data": json.loads(row["parsed_data"])
            }
            for row in rows
        ]

    @classmethod
    def _get_all_resumes_supabase(cls, limit: int = 50) -> list:
        """Get all resumes from Supabase."""
        client = cls._get_supabase_client()
        result = (
            client.table("resumes")
            .select("id, filename, created_at, parsed_data")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return result.data

    @classmethod
    def get_all_resume_embeddings(cls) -> list[tuple[str, list[float]]]:
        """Get all resume IDs and their embeddings for similarity search."""
        if Config.DATABASE_MODE == "local":
            return cls._get_all_embeddings_sqlite()
        else:
            return cls._get_all_embeddings_supabase()

    @classmethod
    def _get_all_embeddings_sqlite(cls) -> list[tuple[str, list[float]]]:
        """Get all embeddings from SQLite."""
        conn = cls._get_sqlite_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, embedding FROM resumes")
        rows = cursor.fetchall()

        return [(row["id"], json.loads(row["embedding"])) for row in rows]

    @classmethod
    def _get_all_embeddings_supabase(cls) -> list[tuple[str, list[float]]]:
        """Get all embeddings from Supabase."""
        client = cls._get_supabase_client()
        result = client.table("resumes").select("id, embedding").execute()
        return [(r["id"], r["embedding"]) for r in result.data]
