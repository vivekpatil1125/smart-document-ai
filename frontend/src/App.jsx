import React, { useState } from 'react';
import { Upload, FileText, Send, CheckCircle, Bot, User } from 'lucide-react';

function App() {
  const [file, setFile] = useState(null);
  const [metadata, setMetadata] = useState(null);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputQuery, setInputQuery] = useState('');
  const [chatLoading, setChatLoading] = useState(false);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setMetadata(data);
        setMessages([]); // Reset chat for new doc
      } else {
        alert('Failed to process document');
      }
    } catch (err) {
      console.error(err);
      alert('Error connecting to backend');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputQuery.trim() || !metadata) return;

    const userMessage = { role: 'user', content: inputQuery };
    setMessages((prev) => [...prev, userMessage]);
    const currentQuery = inputQuery;
    setInputQuery('');
    setChatLoading(true);

    try {
      const response = await fetch('http://localhost:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          filename: metadata.filename,
          question: currentQuery,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setMessages((prev) => [...prev, [...prev, { role: 'assistant', content: data.answer }]]);
      } else {
        setMessages((prev) => [...prev, { role: 'assistant', content: 'Error getting response from server.' }]);
      }
    } catch (err) {
      console.error(err);
      setMessages((prev) => [...prev, { role: 'assistant', content: 'Connection failed.' }]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 flex flex-col">
      <header className="bg-gray-800 border-b border-gray-700 py-4 px-6 flex items-center justify-between">
        <h1 className="text-xl font-bold flex items-center gap-2">
          <FileText className="text-blue-400" /> Smart Document AI
        </h1>
        <span className="text-xs bg-blue-900 text-blue-300 px-3 py-1 rounded-full border border-blue-700">
          FastAPI + React + Gemini RAG
        </span>
      </header>

      <main className="flex-1 flex flex-col md:flex-row p-6 gap-6 max-w-7xl mx-auto w-full">
        {/* Left Panel: Upload & Metadata */}
        <div className="w-full md:w-1/3 flex flex-col gap-6">
          <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-lg">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <Upload size={20} /> Upload Document
            </h2>
            <form onSubmit={handleUpload} className="flex flex-col gap-4">
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileChange}
                className="block w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700 cursor-pointer"
              />
              <button
                type="submit"
                disabled={loading || !file}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 text-white font-medium py-2 px-4 rounded-lg transition"
              >
                {loading ? 'Processing...' : 'Upload & Classify'}
              </button>
            </form>
          </div>

          {metadata && (
            <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-lg flex flex-col gap-3">
              <h3 className="text-md font-semibold text-gray-300 flex items-center gap-2">
                <CheckCircle className="text-green-400" size={18} /> Classification Results
              </h3>
              <div className="text-sm space-y-2">
                <p><span className="text-gray-400">File:</span> {metadata.filename}</p>
                <p><span className="text-gray-400">Category:</span> <span className="font-bold text-blue-400">{metadata.predicted_category}</span></p>
                <p><span className="text-gray-400">Confidence:</span> {(metadata.confidence * 100).toFixed(1)}%</p>
                <p><span className="text-gray-400">Extracted Length:</span> {metadata.text_length} chars</p>
              </div>
            </div>
          )}
        </div>

        {/* Right Panel: RAG Chat Interface */}
        <div className="flex-1 bg-gray-800 rounded-xl border border-gray-700 shadow-lg flex flex-col h-[70vh]">
          <div className="p-4 border-b border-gray-700 font-semibold flex items-center gap-2">
            <Bot size={20} className="text-blue-400" /> Document Assistant (RAG)
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4 flex flex-col">
            {!metadata ? (
              <div className="m-auto text-center text-gray-500">
                Upload and process a PDF document to start asking questions.
              </div>
            ) : messages.length === 0 ? (
              <div className="m-auto text-center text-gray-500">
                Ask anything about {metadata.filename}
              </div>
            ) : (
              messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex gap-3 max-w-[80%] ${
                    msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'
                  }`}
                >
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                    msg.role === 'user' ? 'bg-blue-600' : 'bg-gray-700'
                  }`}>
                    {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
                  </div>
                  <div className={`p-3 rounded-lg text-sm ${
                    msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-gray-700 text-gray-200'
                  }`}>
                    {msg.content}
                  </div>
                </div>
              ))
            )}
            {chatLoading && (
              <div className="text-gray-400 text-sm italic animate-pulse">Thinking...</div>
            )}
          </div>

          <form onSubmit={handleSendMessage} className="p-4 border-t border-gray-700 flex gap-2">
            <input
              type="text"
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              disabled={!metadata}
              placeholder={metadata ? "Ask a question about the document..." : "Upload a document first..."}
              className="flex-1 bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-blue-500 disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={!metadata || chatLoading}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 text-white p-2 rounded-lg transition"
            >
              <Send size={18} />
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

export default App;