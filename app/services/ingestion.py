import asyncio
import tempfile
import os
from typing import Optional

import httpx
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.services.qdrant_service import VectorDBClient
from app.services.storage import R2StorageClient


class IngestionPipeline:

    def __init__(self):
        self.storage = R2StorageClient()
        self.vector_db = VectorDBClient()

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        print("Loading BGE embedding model...")
        self.embedding_model = SentenceTransformer(
            "BAAI/bge-large-en-v1.5",
            device="cpu",
        )
        print("Embedding model ready")

    async def process_pdf(
        self,
        r2_object_key: str,
        collection_name: str = "study_material",
        metadata: Optional[dict] = None,
    ) -> dict:
        metadata = metadata or {}

        # Step 1: Get presigned download URL from R2
        presigned_url = self.storage.get_pdf_download_url(r2_object_key)

        # Step 2: Download PDF to a temp file
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as tmp:
                tmp_path = tmp.name

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.get(presigned_url)
                response.raise_for_status()
                with open(tmp_path, "wb") as f:
                    f.write(response.content)

            print(f"PDF downloaded to temp file: {tmp_path}")

            # Step 3: Parse PDF with LlamaParse
            parser = LlamaParse(
                api_key=settings.LLAMA_PARSE_API_KEY,
                result_type="markdown",
                verbose=False,
            )

            print("Sending to LlamaParse...")
            documents = await parser.aload_data(tmp_path)

            if not documents:
                return {
                    "chunks_created": 0,
                    "vectors_stored": 0,
                    "error": "LlamaParse returned no content",
                }

            full_text = "\n\n".join(doc.text for doc in documents)
            print(f"LlamaParse extracted {len(full_text)} characters")

            # Step 4: Split into chunks
            chunks = self.text_splitter.split_text(full_text)
            print(f"Created {len(chunks)} chunks")

            if not chunks:
                return {
                    "chunks_created": 0,
                    "vectors_stored": 0,
                    "error": "No chunks generated from text",
                }

            # Step 5: Generate embeddings
            print("Generating embeddings...")
            vectors = self.embedding_model.encode(
                chunks,
                normalize_embeddings=True,
                batch_size=16,
                show_progress_bar=True,
            )
            print(f"Generated {len(vectors)} embedding vectors")

            # Step 6: Build Qdrant PointStructs
            points = []
            for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
                points.append(
                    PointStruct(
                        id=i,
                        vector=vector.tolist(),
                        payload={
                            "text": chunk,
                            "source": r2_object_key,
                            "chunk_index": i,
                            "subject": metadata.get("subject", "General"),
                            "material_type": metadata.get(
                                "material_type", "ncert"
                            ),
                            "collection": collection_name,
                        },
                    )
                )

            # Step 7: Upsert to Qdrant in batches of 50
            qdrant_client = QdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.QDRANT_API_KEY or None,
            )

            batch_size = 50
            stored = 0
            for start in range(0, len(points), batch_size):
                batch = points[start : start + batch_size]
                qdrant_client.upsert(
                    collection_name=collection_name,
                    points=batch,
                )
                stored += len(batch)
                print(f"Upserted batch {start // batch_size + 1} — {stored} vectors stored so far")

            print(f"Pipeline complete: {len(chunks)} chunks, {stored} vectors")
            return {
                "chunks_created": len(chunks),
                "vectors_stored": stored,
                "source": r2_object_key,
                "collection": collection_name,
            }

        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)
                print("Temp file cleaned up")