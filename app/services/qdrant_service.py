from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from app.core.config import settings

class VectorDBClient:
    def __init__(self):
        self.client = AsyncQdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
        )
        # BAAI/bge-large-en-v1.5 outputs 1024-dimensional vectors
        self.vector_size = 1024 

    async def initialize_collections(self):
        """Creates the core collections defined in the Master Document."""
        collections = [
            "study_material",
            "pyq_prelims",
            "pyq_mains",
            "optional_subjects",
            "current_affairs",
            "semantic_cache"
        ]
        
        for collection_name in collections:
            exists = await self.client.collection_exists(collection_name)
            if not exists:
                await self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=models.VectorParams(
                        size=self.vector_size,
                        distance=models.Distance.COSINE
                    )
                )
                print(f"Created Qdrant collection: {collection_name}")
            else:
                print(f"Qdrant collection ready: {collection_name}")

vector_db = VectorDBClient()