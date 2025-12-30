import logging
from typing import List
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

from .config import settings
from .document_processor import Chunk

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        self.client = self._initialize_qdrant()
        self.collection_name = settings.qdrant_collection_name
        
        # Initialize SentenceTransformer for embeddings
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        self.vector_size = self.embedding_model.get_sentence_embedding_dimension()
        logger.info(f"Embedding dimension: {self.vector_size}")
        
    def _initialize_qdrant(self) -> QdrantClient:
        """Initialize Qdrant client for cloud deployment"""
        logger.info(f"Connecting to Qdrant: {settings.qdrant_url}")
        return QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )
    
    def create_collection(self):
        """Create collection if it doesn't exist"""
        try:
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]

            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE),
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection already exists: {self.collection_name}")

        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            raise

    def get_embedding(self, text: str) -> List[float]:
        """Get embedding for text using SentenceTransformer"""
        try:
            embedding = self.embedding_model.encode(text, normalize_embeddings=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error getting embedding: {e}")
            raise

    def add_chunks(self, chunks: List[Chunk]) -> bool:
        """Add document chunks to the vector store"""
        try:
            if not chunks:
                logger.warning("No chunks to add")
                return True

            points = []

            for chunk in chunks:
                try:
                    embedding = self.get_embedding(chunk.content)

                    point = PointStruct(
                        id=str(uuid4()),
                        vector=embedding,
                        payload={
                            "text": chunk.content,
                            "chunk_id": chunk.chunk_id,
                            "metadata": chunk.metadata
                        }
                    )
                    points.append(point)

                except Exception as e:
                    logger.error(f"Error processing chunk: {e}")
                    continue

            if not points:
                logger.error("No valid points to insert")
                return False

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(f"Successfully added {len(points)} chunks to vector store")
            return True

        except Exception as e:
            logger.error(f"Error adding chunks to vector store: {e}")
            return False

    def search(self, query: str, limit: int = 3) -> List[str]:
        """Search for similar content in the vector store"""
        cleaned_query = (query or "").strip()
        if not cleaned_query:
            logger.warning("Empty query received by vector store search")
            return []

        safe_limit = max(1, int(limit))

        try:
            query_embedding = self.get_embedding(cleaned_query)

            search_result = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=safe_limit,
                with_payload=True
            )
        except Exception as exc:
            logger.error("Error searching vector store", exc_info=True)
            raise

        points = getattr(search_result, "points", None) or []
        if not points:
            logger.info(f"No results found for query: '{cleaned_query[:50]}...'")
            return []

        retrieved_texts: List[str] = []
        for hit in points:
            payload = getattr(hit, "payload", None) or {}
            text = payload.get("text")
            if isinstance(text, str):
                trimmed_text = text.strip()
                if trimmed_text:
                    retrieved_texts.append(trimmed_text)

        if not retrieved_texts:
            logger.info("Query returned points but no valid text payloads")
            return []

        logger.info(f"Retrieved {len(retrieved_texts)} chunks for query: '{cleaned_query[:50]}...'")
        logger.info(f"First chunk sanity check (200 chars): {retrieved_texts[0][:200]}")

        return retrieved_texts

    def get_collection_info(self):
        """Get collection information"""
        try:
            collection = self.client.get_collection(collection_name=self.collection_name)
            return {
                "collection_name": self.collection_name,
                "points_count": collection.points_count,
                "vectors_count": collection.vectors_count,
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {"error": str(e)}

    def clear_collection(self):
        """Clear all points from the collection"""
        try:
            self.client.delete_collection(collection_name=self.collection_name)
            logger.info(f"Cleared collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise