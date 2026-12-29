import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatContainer from './components/ChatContainer';
import UploadZone from './components/UploadZone';
import { Database, AlertTriangle, FileText, Sparkles } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [healthStatus, setHealthStatus] = useState({
    connected: false,
    ollama: false,
    defaultModel: ''
  });
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isClearing, setIsClearing] = useState(false);

  // Load Ollama config from localStorage or default
  const [ollamaConfig, setOllamaConfig] = useState(() => {
    const saved = localStorage.getItem('documind_ollama_config');
    return saved ? JSON.parse(saved) : {
      baseUrl: 'http://localhost:11434',
      model: 'llama3.1',
      mode: 'hybrid'
    };
  });

  // Persist Ollama config changes
  useEffect(() => {
    localStorage.setItem('documind_ollama_config', JSON.stringify(ollamaConfig));
  }, [ollamaConfig]);

  const fetchDocuments = async () => {
    try {
      const response = await fetch(`${API_URL}/api/documents`);
      if (response.ok) {
        const data = await response.json();
        setDocuments(data);
      }
    } catch (err) {
      console.error('Error fetching document list:', err);
    }
  };

  const checkHealth = async () => {
    try {
      const response = await fetch(`${API_URL}/api/health`);
      if (response.ok) {
        const data = await response.json();
        setHealthStatus({
          connected: true,
          ollama: data.ollama_connected,
          defaultModel: data.default_model
        });
        
        // If system default model differs, use it if user hasn't modified theirs
        if (data.default_model && !localStorage.getItem('documind_ollama_config')) {
          setOllamaConfig(prev => ({
            ...prev,
            model: data.default_model
          }));
        }
      } else {
        setHealthStatus(prev => ({ ...prev, connected: false }));
      }
    } catch (err) {
      setHealthStatus({
        connected: false,
        ollama: false,
        defaultModel: ''
      });
    }
  };

  useEffect(() => {
    // Initial fetch
    fetchDocuments();
    checkHealth();

    // Regular health ping
    const interval = setInterval(checkHealth, 8000);
    return () => clearInterval(interval);
  }, []);

  const handleSendMessage = async () => {
    const query = inputValue.trim();
    if (!query) return;

    // Add user message to chat log
    const updatedMessages = [...messages, { role: 'user', content: query }];
    setMessages(updatedMessages);
    setInputValue('');
    setIsLoading(true);

    try {
      // Map history for API schema
      const historyPayload = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: query,
          history: historyPayload,
          model: ollamaConfig.model,
          mode: ollamaConfig.mode || 'hybrid'
        })
      });

      if (response.ok) {
        const data = await response.json();
        
        // Append response to history
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: data.answer,
          chunks: data.chunks
        }]);
      } else {
        const errorText = await response.text();
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `An error occurred: ${errorText}`,
          chunks: []
        }]);
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Connection Failure: Could not reach backend API server at ${API_URL}.`,
        chunks: []
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearDatabase = async () => {
    if (!window.confirm('Are you sure you want to clear the entire knowledge base? This action will wipe all vector indexes and uploaded documents.')) {
      return;
    }
    
    setIsClearing(true);
    try {
      const response = await fetch(`${API_URL}/api/clear`, {
        method: 'POST'
      });
      if (response.ok) {
        setDocuments([]);
        setMessages([]);
        alert('Knowledge base cleared successfully.');
      } else {
        alert('Failed to clear database.');
      }
    } catch (err) {
      alert('Error connecting to backend to clear database.');
    } finally {
      setIsClearing(false);
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-dark-900 text-gray-200">
      
      {/* Sidebar Section */}
      <Sidebar 
        documents={documents}
        healthStatus={healthStatus}
        ollamaConfig={ollamaConfig}
        setOllamaConfig={setOllamaConfig}
        onClearDatabase={handleClearDatabase}
        isClearing={isClearing}
      />

      {/* Main Panel Content */}
      <main className="flex-1 flex flex-col relative overflow-hidden">
        
        {/* Connection Offline Banner */}
        {!healthStatus.connected && (
          <div className="bg-red-950/45 border-b border-red-500/20 px-8 py-2 text-[10px] font-semibold text-red-400 flex items-center gap-2">
            <AlertTriangle className="w-3.5 h-3.5" />
            Backend API offline. Please start the FastAPI server at {API_URL} to process documents and chat.
          </div>
        )}

        {/* Ollama Offline Banner */}
        {healthStatus.connected && !healthStatus.ollama && (
          <div className="bg-amber-950/45 border-b border-amber-500/20 px-8 py-2 text-[10px] font-semibold text-amber-400 flex items-center gap-2">
            <AlertTriangle className="w-3.5 h-3.5" />
            Ollama unreachable. Make sure Ollama is running at {ollamaConfig.baseUrl} and model &quot;{ollamaConfig.model}&quot; is pulled.
          </div>
        )}

        <div className="flex-1 flex overflow-hidden">
          {/* Chat pane */}
          <div className="flex-1 flex flex-col overflow-hidden">
            <ChatContainer 
              messages={messages}
              inputValue={inputValue}
              setInputValue={setInputValue}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              selectedModel={ollamaConfig.model}
            />
          </div>

          {/* Side Drawer for Uploading — shown when chat has messages, xl+ screens */}
          {messages.length > 0 && (
            <div className="w-80 border-l border-gray-850 p-6 space-y-6 bg-dark-900/60 overflow-y-auto hidden xl:block select-none">
              <div className="space-y-1">
                <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider flex items-center gap-2">
                  <Database className="w-4 h-4 text-blue-400" />
                  Knowledge Store
                </h3>
                <p className="text-[10px] text-gray-500">Inject additional documents into the RAG environment at any time.</p>
              </div>
              <UploadZone 
                onUploadComplete={fetchDocuments}
                apiUrl={API_URL}
              />
            </div>
          )}
        </div>

        {/* Welcome State Upload Block — rendered inside ChatContainer's empty state via prop */}
        {messages.length === 0 && (
          <div className="absolute bottom-28 left-1/2 -translate-x-1/2 w-full max-w-lg px-8 pointer-events-auto z-10">
            <UploadZone 
              onUploadComplete={fetchDocuments}
              apiUrl={API_URL}
            />
          </div>
        )}

      </main>
    </div>
  );
}
