import google.generativeai as genai
from app.core.config import Config


class EmbeddingService:
    """Generates vector embeddings using Google's Gemini API."""

    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)

    def generate_embedding(self, text: str) -> list[float]:
        """
        Generate embedding vector for given text.

        Args:
            text: Text to embed

        Returns:
            List of floats representing the embedding vector
        """
        result = genai.embed_content(
            model="models/gemini-embedding-001",
            content=text,
            task_type="retrieval_document"
        )
        return result['embedding']

    def generate_query_embedding(self, text: str) -> list[float]:
        """
        Generate embedding for a query/search text.

        Args:
            text: Query text

        Returns:
            List of floats representing the embedding vector
        """
        result = genai.embed_content(
            model="models/gemini-embedding-001",
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']
