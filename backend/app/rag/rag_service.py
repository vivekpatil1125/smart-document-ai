import os
from pathlib import Path
import chromadb
from google import genai
from google.genai import types

class RAGService:
    def __init__(self):
        # Initialize ChromaDB client (persistent or in-memory)
        self.chroma_client = chromadb.Client()
        self.collection = self.chroma_client.get_or_create_collection(name="document_rag")
        
        # Initialize Gemini API client (ensure GEMINI_API_KEY is in your environment variables)
        self.gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
        """Split extracted PDF text into overlapping chunks for precise retrieval."""
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if len(chunk.strip()) > 50:
                chunks.append(chunk)
        return chunks

    def index_document(self, doc_id: str, text: str):
        """Chunk text and store embeddings/chunks in ChromaDB."""
        chunks = self.chunk_text(text)
        if not chunks:
            return
            
        ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        
        # Add to ChromaDB (Chroma handles embeddings automatically or via default sentence-transformers)
        self.collection.add(
            documents=chunks,
            ids=ids
        )

    def query_document(self, query: str, n_results: int = 3) -> str:
        """Retrieve relevant chunks and generate an answer using Gemini."""
        # Retrieve top matching chunks
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        retrieved_chunks = results.get("documents", [[]])[0]
        context = "\n\n".join(retrieved_chunks)
        
        # Construct strict prompt for RAG
        prompt = f"""
        You are an intelligent document assistant. Answer the user's question accurately using ONLY the provided document context below. If the answer cannot be found in the context, state that you don't know based on the document.

        Document Context:
        {context}

        User Question: {query}
        """

        # Call Gemini API
        response = self.gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        return response.text