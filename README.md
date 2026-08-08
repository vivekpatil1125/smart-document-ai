# Smart Document AI

An enterprise-grade, full-stack application that provides automated machine learning document classification and context-aware conversational querying (RAG) powered by FastAPI, React, ChromaDB, and Google Gemini.

---

## 🚀 Key Features

* **Automated Document Classification**: Uses a custom transformer-based embedding classifier (powered by `sentence-transformers` and logistic regression) to categorize documents into labels like *Invoice*, *Resume*, *Legal*, *Medical*, and *Research*.
* **Retrieval-Augmented Generation (RAG)**: Automatically chunks and indexes uploaded PDFs into **ChromaDB**, enabling deep conversational queries answered contextually by **Google Gemini**.
* **Modern ChatGPT/Gemini-Style UI**: A clean, responsive, light-theme interface built with React and Tailwind CSS featuring dynamic classification badges, confidence progress metrics, and real-time chat interactions.
* **Robust FastAPI Backend**: High-performance asynchronous Python backend handling secure file storage, PDF text extraction via PyMuPDF, and seamless API routing.

---

## 🛠️ Tech Stack

* **Frontend**: React, Vite, Tailwind CSS, Lucide Icons
* **Backend**: FastAPI, Uvicorn, Pydantic
* **AI & Machine Learning**: Google Gemini API (`google-genai`), Custom Transformer Embeddings (`sentence-transformers`)
* **Vector Database**: ChromaDB (Persistent client storage)
* **Document Processing**: PyMuPDF (`fitz`)

---

## 📁 Project Structure

```text
smart-document-ai/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route endpoints (/upload, /ask)
│   │   ├── ml/           # Classification models and logic
│   │   ├── services/     # PDF processing, Classifier service, and RAG service
│   │   └── utils/        # Utility helpers
│   ├── uploads/          # Temporary storage for uploaded documents
│   ├── chroma_db/        # Persistent vector store files
│   ├── main.py           # FastAPI application entry point
│   └── requirements.txt  # Python backend dependencies
└── frontend/
    ├── src/
    │   ├── App.jsx       # Main React UI component
    │   ├── main.jsx      # React entry point
    │   └── index.css     # Styling definitions
    ├── index.html        # HTML template with Tailwind CDN
    └── package.json      # Node.js dependencies
