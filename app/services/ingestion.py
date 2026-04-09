import os
import tempfile
import uuid
import httpx
from llama_parse import LlamaParse
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastembed import TextEmbedding
from qdrant_client.http import models

from app.core.config import settings
from app.services.qdrant_service import vector_db
from app.services.storage import storage_client

class IngestionPipeline:
    def __init__(self):
        # 1. Initialize the exact open-source embedding model from your Master Doc
        # FastEmbed runs this locally, saving you thousands in API costs
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-large-en-v1.5")
        
        # 2. Initialize the AI PDF Parser
        self.parser = LlamaParse(
            api_key=settings.LLAMA_CLOUD_API_KEY,
            result_type="markdown",
            verbose=True
        )
        
        # 3. Setup the Chunker (400-600 tokens as specified in your Master Doc)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
        )

    async def process_pdf(self, r2_object_key: str, collection_name: str = "study_material"):
        """Downloads a PDF from R2, parses it, chunks it, embeds it, and stores it in Qdrant."""
        print(f"\n🚀 Starting AI Pipeline for: {r2_object_key}")
        
        # Step 1: Generate secure download link from Cloudflare R2
        download_url = storage_client.get_pdf_download_url(r2_object_key)
        
        # Download the file to a secure temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
            async with httpx.AsyncClient() as client:
                response = await client.get(download_url)
                temp_pdf.write(response.content)
            temp_path = temp_pdf.name

        try:
            # Step 2: Parse PDF to clean Markdown using LlamaParse
            print("🧠 Parsing PDF with LlamaParse (extracting text & tables)...")
            documents = await self.parser.aload_data(temp_path)
            full_text = "\n".join([doc.text for doc in documents])

            # Step 3: Chunk the Text
            print("✂️ Splitting text into 500-token chunks...")
            chunks = self.text_splitter.split_text(full_text)
            
            # Step 4: Generate BGE Embeddings
            print(f"⚡ Generating BGE vectors for {len(chunks)} chunks...")
            # FastEmbed generates a generator, we convert it to a list
            embeddings = list(self.embedding_model.embed(chunks))

            # Step 5: Upload to Qdrant Vector Database
            print("💾 Uploading vectors to Qdrant...")
            points = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                points.append(
                    models.PointStruct(
                        id=str(uuid.uuid4()),
                        vector=embedding.tolist(),
                        payload={
                            "text": chunk,
                            "source_file": r2_object_key,
                            "chunk_index": i
                        }
                    )
                )
            
            # Push the data to the cloud
            await vector_db.client.upsert(
                collection_name=collection_name,
                points=points
            )
            print(f"✅ Pipeline complete! {len(chunks)} chunks permanently stored in Qdrant memory.")
            return len(chunks)

        finally:
            # Always clean up the temporary file so your server hard drive doesn't fill up
            os.remove(temp_path)

# Create a singleton instance to use anywhere in your app
ingestion_pipeline = IngestionPipeline()