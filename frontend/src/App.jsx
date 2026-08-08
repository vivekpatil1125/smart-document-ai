import React, { useState, useRef, useEffect } from 'react';
import { FileText, Upload, Send, Bot, User, CheckCircle, Sparkles, FileSearch, ArrowRight, ShieldCheck } from 'lucide-react';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [metadata, setMetadata] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputQuery, setInputQuery] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, chatLoading]);

  const handleFileChange = (e) => {
    if (e.target.files[0]) {
      setFile(e.target.files[0]);
    }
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
        setMessages([
          { role: 'assistant', content: `Successfully parsed and indexed "${data.filename}". What would you like to know about it?` }
        ]);
      } else {
        alert('Error uploading file to backend.');
      }
    } catch (err) {
      console.error(err);
      alert('Error connecting to backend.');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputQuery.trim() || !metadata) return;

    const userMsgContent = inputQuery;
    const newMessages = [...messages, { role: 'user', content: userMsgContent }];
    setMessages(newMessages);
    setInputQuery('');
    setChatLoading(true);

    try {
      const response = await fetch('http://localhost:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          filename: metadata.filename,
          question: userMsgContent,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setMessages([...newMessages, { role: 'assistant', content: data.answer }]);
      } else {
        setMessages([...newMessages, { role: 'assistant', content: 'Error getting response from server.' }]);
      }
    } catch (err) {
      console.error(err);
      setMessages([...newMessages, { role: 'assistant', content: 'Connection failed.' }]);
    } finally {
      setChatLoading(false);
    }
  };

  const getCategoryTheme = (cat) => {
    switch (cat?.toLowerCase()) {
      case 'resume': return { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200' };
      case 'invoice': return { bg: 'bg-emerald-50', text: 'text-emerald-700', border: 'border-emerald-200' };
      case 'legal': return { bg: 'bg-amber-50', text: 'text-amber-700', border: 'border-amber-200' };
      case 'medical': return { bg: 'bg-rose-50', text: 'text-rose-700', border: 'border-rose-200' };
      default: return { bg: 'bg-indigo-50', text: 'text-indigo-700', border: 'border-indigo-200' };
    }
  };

  const currentTheme = getCategoryTheme(metadata?.predicted_category);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col items-center justify-between p-6 sm:p-12 font-sans selection:bg-indigo-500 selection:text-white">
      
      {/* Main Container */}
      <div className="w-full max-w-3xl mx-auto flex flex-col gap-8 my-auto">
        
        {/* Header */}
        <header className="flex flex-col items-center text-center space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-100 text-xs font-semibold text-indigo-600 shadow-xs">
            <Sparkles className="w-3.5 h-3.5" /> AI Document Assistant & Classifier
          </div>
          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900">
            Smart Document <span className="text-indigo-600">AI</span>
          </h1>
          <p className="text-slate-500 text-sm sm:text-base max-w-md">
            Upload your PDF documents for automated ML classification and intelligent RAG chat.
          </p>
        </header>

        {/* Upload Card */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 sm:p-8 shadow-sm hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
              <Upload className="w-4 h-4 text-indigo-600" /> Document Ingestion
            </h2>
            {metadata && (
              <span className="inline-flex items-center gap-1.5 text-xs text-emerald-600 font-semibold bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
                <ShieldCheck className="w-3.5 h-3.5" /> Indexed
              </span>
            )}
          </div>

          <form onSubmit={handleUpload} className="flex flex-col sm:flex-row gap-3 items-center">
            <label className="w-full flex-1 flex items-center justify-between px-4 py-3.5 border border-slate-200 rounded-xl hover:border-indigo-400 bg-slate-50/50 cursor-pointer transition group">
              <div className="flex items-center gap-3 truncate">
                <div className="p-2 rounded-lg bg-indigo-50 text-indigo-600 border border-indigo-100">
                  <FileText className="w-4 h-4" />
                </div>
                <span className="text-sm font-medium text-slate-600 group-hover:text-slate-900 truncate">
                  {file ? file.name : "Choose PDF document..."}
                </span>
              </div>
              <span className="text-xs font-medium text-indigo-600 bg-white px-3 py-1.5 rounded-lg border border-slate-200 shadow-2xs flex-shrink-0">
                Browse
              </span>
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileChange}
                className="hidden"
              />
            </label>

            <button
              type="submit"
              disabled={loading || !file}
              className="w-full sm:w-auto px-6 py-3.5 bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-100 disabled:text-slate-400 text-white font-medium text-sm rounded-xl transition shadow-xs cursor-pointer disabled:cursor-not-allowed flex items-center justify-center gap-2 flex-shrink-0"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <span>Upload & Classify</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>
        </div>

        {/* Classification Results Summary */}
        {metadata && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            
            <div className="bg-white border border-slate-200/80 rounded-2xl p-5 shadow-sm flex flex-col justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">Category</span>
              <span className={`inline-flex items-center px-3 py-1 rounded-lg text-xs font-bold border w-fit ${currentTheme.bg} ${currentTheme.text} ${currentTheme.border}`}>
                {metadata.predicted_category}
              </span>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-5 shadow-sm flex flex-col justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">Confidence</span>
              <div className="flex items-baseline gap-2">
                <span className="text-xl font-bold text-slate-800">{(metadata.confidence * 100).toFixed(1)}%</span>
                <span className="text-xs text-emerald-600 font-semibold">High match</span>
              </div>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-5 shadow-sm flex flex-col justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">File Details</span>
              <span className="text-sm font-semibold text-slate-800 truncate" title={metadata.filename}>
                {metadata.filename}
              </span>
            </div>

          </div>
        )}

        {/* ChatGPT / Gemini Style Chat Window */}
        {metadata && (
          <div className="bg-white border border-slate-200/80 rounded-2xl shadow-sm flex flex-col h-[480px]">
            
            {/* Chat Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-100 bg-slate-50/50 rounded-t-2xl">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-indigo-50 text-indigo-600 border border-indigo-100">
                  <Bot className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-slate-800">Document Assistant</h3>
                  <p className="text-xs text-slate-500">Ask questions about your uploaded file</p>
                </div>
              </div>
              <span className="text-xs font-medium px-2.5 py-1 rounded-md bg-slate-200/60 text-slate-600">
                Gemini RAG Active
              </span>
            </div>

            {/* Chat Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-5">
              {messages.map((msg, idx) => (
                <div key={idx} className={`flex items-start gap-3.5 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  {msg.role === 'assistant' && (
                    <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white flex items-center justify-center flex-shrink-0 shadow-xs mt-0.5">
                      <Bot className="w-4 h-4" />
                    </div>
                  )}
                  <div className={`p-4 rounded-2xl text-sm max-w-[80%] leading-relaxed ${
                    msg.role === 'user' 
                      ? 'bg-indigo-600 text-white rounded-tr-xs' 
                      : 'bg-slate-100 text-slate-800 rounded-tl-xs border border-slate-200/60'
                  }`}>
                    {msg.content}
                  </div>
                  {msg.role === 'user' && (
                    <div className="w-8 h-8 rounded-lg bg-slate-200 text-slate-700 flex items-center justify-center flex-shrink-0 shadow-xs mt-0.5">
                      <User className="w-4 h-4" />
                    </div>
                  )}
                </div>
              ))}
              {chatLoading && (
                <div className="flex items-center gap-3.5">
                  <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white flex items-center justify-center flex-shrink-0 shadow-xs">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="bg-slate-100 border border-slate-200/60 p-3.5 rounded-2xl rounded-tl-xs flex items-center gap-1.5">
                    <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce [animation-delay:0.2s]" />
                    <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce [animation-delay:0.4s]" />
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Chat Input Footer */}
            <div className="p-4 border-t border-slate-100 bg-white rounded-b-2xl">
              <form onSubmit={handleSendMessage} className="flex gap-2 relative">
                <input
                  type="text"
                  value={inputQuery}
                  onChange={(e) => setInputQuery(e.target.value)}
                  placeholder="Ask a question about the document..."
                  className="flex-1 bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-800 placeholder-slate-400 focus:outline-none focus:border-indigo-500 focus:bg-white transition"
                />
                <button
                  type="submit"
                  disabled={chatLoading || !inputQuery.trim()}
                  className="px-4 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-100 disabled:text-slate-400 text-white rounded-xl transition shadow-xs flex items-center justify-center cursor-pointer disabled:cursor-not-allowed"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </div>

          </div>
        )}

      </div>

      {/* Footer */}
      <footer className="mt-10 text-center text-xs text-slate-400">
        Smart Document AI &bull; Production-Ready Portfolio Project
      </footer>

    </div>
  );
}

export default App;