import os
from google import genai
from google.genai import types
import chromadb

class RAGService:
    def __init__(self):
        # Initialize Gemini Client (reads GEMINI_API_KEY from environment)
        self.client = genai.Client()
        
        # Initialize persistent ChromaDB client
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.chroma_client.get_or_create_collection(name="documents")

    def index_document(self, filename: str, text: str, chunk_size: int = 1000):
        """Splits document text into chunks and stores them in ChromaDB."""
        # Simple character-based chunking
        chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
        
        # Clear existing entries for this file if re-uploaded
        existing = self.collection.get(where={"filename": filename})
        if existing and existing["ids"]:
            self.collection.delete(ids=existing["ids"])

        ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"filename": filename, "chunk_index": i} for i in range(len(chunks))]
        
        # Add chunks to ChromaDB collection
        self.collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )

    def query_document(self, filename: str, question: str) -> str:
        """Retrieves relevant chunks for a document and queries Gemini for an answer."""
        # Query ChromaDB filtering by filename
        results = self.collection.query(
            query_texts=[question],
            n_results=3,
            where={"filename": filename}
        )

        retrieved_chunks = results.get("documents", [[]])[0]
        
        if not retrieved_chunks:
            return "No relevant context found in the document to answer your question."

        context = "\n\n".join(retrieved_chunks)

        prompt = f"""
You are a helpful AI assistant. Answer the user's question accurately using ONLY the provided document context below. If the answer cannot be found in the context, say "I cannot find the answer in the provided document."

Context:
{context}

Question:
{question}
"""

        # Generate response using Gemini API
        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        
        return response.text