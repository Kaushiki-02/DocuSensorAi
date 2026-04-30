import React, { useState } from 'react';
import { UploadCloud, FileText, Send, Loader2, Bot, Sparkles } from 'lucide-react';

// Define the exact shape of our chat messages for TypeScript
interface ChatMessage {
  role: 'user' | 'ai';
  content: string;
}

function App() {
  // Strongly typed state variables
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [uploadStatus, setUploadStatus] = useState<string>('');
  
  const [question, setQuestion] = useState<string>('');
  const [isAsking, setIsAsking] = useState<boolean>(false);
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);

  // Handle File Selection & Upload with ChangeEvent type
  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (!selectedFile) return;
    
    setFile(selectedFile);
    setIsUploading(true);
    setUploadStatus('Uploading and analyzing document...');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await fetch('http://127.0.0.1:8000/upload', {
        method: 'POST',
        body: formData,
      });
      
      if (response.ok) {
        setUploadStatus('Document embedded successfully. Ready for questions.');
      } else {
        setUploadStatus('Failed to process document.');
      }
    } catch (error) {
      console.error(error);
      setUploadStatus('Server error. Is the backend running?');
    } finally {
      setIsUploading(false);
    }
  };

  // Handle Asking Questions with FormEvent type
  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;

    const userQuestion = question;
    setQuestion('');
    setIsAsking(true);
    
    // Add user question to chat instantly
    setChatHistory(prev => [...prev, { role: 'user', content: userQuestion }]);

    try {
      const response = await fetch('http://127.0.0.1:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: userQuestion, k: 3 }),
      });
      
      const data = await response.json();
      
      if (response.ok) {
        setChatHistory(prev => [...prev, { role: 'ai', content: data.answer }]);
      } else {
        setChatHistory(prev => [...prev, { role: 'ai', content: 'Error: Could not retrieve answer.' }]);
      }
    } catch (error) {
      setChatHistory(prev => [...prev, { role: 'ai', content: 'Server connection failed.' }]);
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <div className="min-h-screen p-8 relative">
      {/* Background ambient glow */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-indigo-600/20 blur-[120px] pointer-events-none animate-pulse-slow"></div>
      
      <div className="max-w-6xl mx-auto space-y-8 relative z-10">
        
        {/* Header */}
        <header className="flex items-center justify-between glass-panel px-8 py-6 rounded-2xl">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-indigo-500/20 rounded-xl border border-indigo-400/30">
              <Bot className="text-indigo-400" size={32} />
            </div>
            <div>
              <h1 className="text-3xl font-bold tracking-tight text-white flex items-center gap-2">
                DocuSensor AI <Sparkles size={20} className="text-indigo-400" />
              </h1>
              <p className="text-slate-400 text-sm tracking-wide">Enterprise Document Intelligence</p>
            </div>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Left Column: Upload Area */}
          <div className="lg:col-span-1 space-y-6">
            <div className="glass-panel rounded-2xl p-8 flex flex-col items-center justify-center text-center border-dashed border-2 border-slate-600/50 hover:border-indigo-500/50 transition-colors duration-300 relative overflow-hidden group">
              <input 
                type="file" 
                accept=".pdf"
                onChange={handleFileUpload}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-20"
              />
              <div className="z-10 flex flex-col items-center">
                <div className="bg-slate-800/50 p-4 rounded-full mb-4 group-hover:scale-110 transition-transform duration-300">
                  {isUploading ? <Loader2 className="animate-spin text-indigo-400" size={36} /> : <UploadCloud className="text-indigo-400" size={36} />}
                </div>
                <h3 className="text-lg font-medium text-white mb-2">Upload Document</h3>
                <p className="text-sm text-slate-400 mb-4">Drag and drop or click to select a PDF</p>
                {file && (
                  <div className="flex items-center gap-2 text-indigo-300 text-sm bg-indigo-500/10 px-4 py-2 rounded-full border border-indigo-500/20">
                    <FileText size={16} />
                    <span className="truncate max-w-[150px]">{file.name}</span>
                  </div>
                )}
              </div>
            </div>
            {uploadStatus && (
              <div className="glass-panel rounded-xl p-4 text-sm text-slate-300 flex items-center gap-3">
                <div className={`w-2 h-2 rounded-full ${isUploading ? 'bg-yellow-400 animate-pulse' : 'bg-emerald-400'}`}></div>
                {uploadStatus}
              </div>
            )}
          </div>

          {/* Right Column: Chat Interface */}
          <div className="lg:col-span-2 glass-panel rounded-2xl flex flex-col h-[600px] overflow-hidden">
            
            {/* Chat History */}
            <div className="flex-1 p-6 overflow-y-auto space-y-6 scroll-smooth">
              {chatHistory.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-slate-500">
                  <Bot size={48} className="mb-4 opacity-20" />
                  <p>Upload a document and ask a question to begin.</p>
                </div>
              ) : (
                chatHistory.map((msg, idx) => (
                  <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[80%] rounded-2xl px-6 py-4 ${
                      msg.role === 'user' 
                        ? 'bg-indigo-600 text-white rounded-tr-sm shadow-lg shadow-indigo-900/20' 
                        : 'bg-white/5 border border-white/10 text-slate-200 rounded-tl-sm'
                    }`}>
                      <p className="whitespace-pre-wrap leading-relaxed text-sm">{msg.content}</p>
                    </div>
                  </div>
                ))
              )}
              {isAsking && (
                <div className="flex justify-start">
                  <div className="bg-white/5 border border-white/10 rounded-2xl rounded-tl-sm px-6 py-4 flex items-center gap-3">
                    <Loader2 className="animate-spin text-indigo-400" size={20} />
                    <span className="text-slate-400 text-sm">Analyzing vectors...</span>
                  </div>
                </div>
              )}
            </div>

            {/* Input Area */}
            <div className="p-4 bg-black/20 border-t border-white/10">
              <form onSubmit={handleAsk} className="relative flex items-center">
                <input
                  type="text"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask anything about the document..."
                  className="w-full bg-white/5 border border-white/10 rounded-xl pl-6 pr-14 py-4 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/50 transition-all"
                  disabled={!file || isUploading}
                />
                <button 
                  type="submit"
                  disabled={!file || isUploading || !question.trim()}
                  className="absolute right-2 p-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg disabled:opacity-50 disabled:hover:bg-indigo-600 transition-colors"
                >
                  <Send size={20} className={isAsking ? 'opacity-0' : 'opacity-100'} />
                </button>
              </form>
            </div>

          </div>
        </div>
      </div>
    </div>
  );
}

export default App;