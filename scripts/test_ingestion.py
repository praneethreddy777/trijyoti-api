import asyncio
import tempfile
import fitz  # PyMuPDF
import os
from typing import Optional

import httpx
from langchain_text_splitters import RecursiveCharacterTextSplitter
from llama_parse import LlamaParse
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.services.storage import R2StorageClient


class IngestionPipeline:

    def __init__(self):
        self.storage = R2StorageClient()

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer(
            "BAAI/bge-small-en-v1.5",  # ⚡ faster & efficient
            device="cpu"
        )
        print("Embedding model ready ✅")

    async def process_pdf(
        self,
        r2_object_key: str,
        collection_name: str = "study_material",
        metadata: Optional[dict] = None,
    ) -> dict:

        metadata = metadata or {}

        # ── Step 1: Get presigned URL ────────────────────────
        presigned_url = self.storage.get_pdf_download_url(r2_object_key)

        print("\n📄 Object key:", r2_object_key)
        print("🔗 Presigned URL:", presigned_url)

        # ── Step 2: Download PDF ─────────────────────────────
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.get(presigned_url)
                response.raise_for_status()

                with open(tmp_path, "wb") as f:
                    f.write(response.content)

            print(f"✅ PDF downloaded: {tmp_path}")

            # ── Step 3: Parse PDF ────────────────────────────
            parser = LlamaParse(
                api_key=settings.LLAMA_PARSE_API_KEY,
                result_type="markdown",
                verbose=False,
            )

            print("📑 Parsing PDF with LlamaParse...")
            documents = await parser.aload_data(tmp_path)

            if not documents:
                return {
                    "chunks_created": 0,
                    "vectors_stored": 0,
                    "error": "No content extracted",
                }

            full_text = "\n\n".join(doc.text for doc in documents)
            print(f"🧠 Extracted {len(full_text)} characters")

            # ── Step 4: Chunk text ───────────────────────────
            chunks = self.text_splitter.split_text(full_text)
            print(f"✂️ Created {len(chunks)} chunks")

            if not chunks:
                return {
                    "chunks_created": 0,
                    "vectors_stored": 0,
                    "error": "Chunking failed",
                }

            # ── Step 5: Generate embeddings ──────────────────
            print("⚡ Generating embeddings...")
            vectors = self.embedding_model.encode(
                chunks,
                normalize_embeddings=True,
                batch_size=16,
                show_progress_bar=True,
            )

            # ── Step 6: Store in Qdrant ──────────────────────
            client = QdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.QDRANT_API_KEY or None,
            )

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
                            "material_type": metadata.get("material_type", "ncert"),
                            "collection": collection_name,
                        },
                    )
                )

            print("📦 Uploading to Qdrant...")

            batch_size = 50
            stored = 0

            for start in range(0, len(points), batch_size):
                batch = points[start:start + batch_size]

                client.upsert(
                    collection_name=collection_name,
                    points=batch,
                )

                stored += len(batch)
                print(f"⬆️ Stored {stored}/{len(points)} vectors")

            return {
                "chunks_created": len(chunks),
                "vectors_stored": stored,
                "source": r2_object_key,
                "collection": collection_name,
            }

        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                print("🧹 Temp file cleaned up")


# ────────────────────────────────────────────────────────────────
# ENTRY POINT
# ────────────────────────────────────────────────────────────────

async def main():
    pipeline = IngestionPipeline()

    result = await pipeline.process_pdf(
        r2_object_key="study-materials/NCERT-Class-12-Political-Science-Part-1.pdf",  # ✅ FIXED
        collection_name="study_material",
        metadata={
            "subject": "Political Science",
            "material_type": "ncert",
        }
    )

    print("\n🎯 FINAL RESULT:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())