import React, { useState } from 'react';
import { 
  FolderOpen, 
  Settings as SettingsIcon, 
  Trash2, 
  Database, 
  Cpu, 
  FileText, 
  Image as ImageIcon,
  Activity,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

export default function Sidebar({ 
  documents, 
  healthStatus, 
  ollamaConfig, 
  setOllamaConfig, 
  onClearDatabase,
  isClearing 
}) {
  const [showSettings, setShowSettings] = useState(false);
  const [tempModel, setTempModel] = useState(ollamaConfig.model);
  const [tempUrl, setTempUrl] = useState(ollamaConfig.baseUrl);
  const [tempMode, setTempMode] = useState(ollamaConfig.mode || 'hybrid');

  const formatSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const handleSaveSettings = (e) => {
    e.preventDefault();
    setOllamaConfig(prev => ({
      ...prev,
      baseUrl: tempUrl,
      model: tempModel,
      mode: tempMode
    }));
    alert('Ollama settings saved successfully!');
  };

  return (
    <aside className="w-80 h-screen glass border-r border-gray-800 flex flex-col justify-between select-none">
      {/* Sidebar Header */}
      <div className="p-6 border-b border-gray-800 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-blue-600 glow-brand">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg tracking-wider bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent">
              DocuMind AI
            </h1>
            <p className="text-[10px] text-gray-500 font-medium">OCR + RAG Assistant</p>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-6">
        
        {/* System Health */}
        <div className="bg-gray-900/50 rounded-xl p-3 border border-gray-800/80 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-400 font-medium flex items-center gap-2">
              <Activity className="w-3.5 h-3.5 text-gray-400" /> System Health
            </span>
            <span className={`px-2 py-0.5 rounded-full font-bold text-[9px] ${
              healthStatus.connected ? 'bg-green-500/10 text-green-400 border border-green-500/20' : 'bg-red-500/10 text-red-400 border border-red-500/20'
            }`}>
              {healthStatus.connected ? 'ONLINE' : 'OFFLINE'}
            </span>
          </div>

          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-500">Ollama API</span>
            <span className={`flex items-center gap-1.5 font-semibold ${
              healthStatus.ollama ? 'text-cyan-400' : 'text-amber-500'
            }`}>
              <span className={`w-2 h-2 rounded-full ${healthStatus.ollama ? 'bg-cyan-400 animate-pulse' : 'bg-amber-500'}`} />
              {healthStatus.ollama ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>

        {/* Uploaded Documents List */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider flex items-center gap-2">
            <FolderOpen className="w-4 h-4 text-blue-400" />
            Uploaded Files ({documents.length})
          </h3>
          
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {documents.length === 0 ? (
              <div className="text-center py-6 border border-dashed border-gray-800 rounded-xl bg-gray-950/20">
                <FileText className="w-8 h-8 text-gray-700 mx-auto mb-2" />
                <p className="text-xs text-gray-500">No indexed documents yet.</p>
              </div>
            ) : (
              documents.map((doc) => {
                const isPdf = doc.filename.toLowerCase().endsWith('.pdf');
                return (
                  <div 
                    key={doc.filename}
                    className="p-3 bg-gray-900/40 hover:bg-gray-900/80 border border-gray-850 rounded-xl transition duration-150 flex gap-3 items-start"
                  >
                    <div className={`p-2 rounded-lg mt-0.5 ${isPdf ? 'bg-red-500/10 text-red-400' : 'bg-cyan-500/10 text-cyan-400'}`}>
                      {isPdf ? <FileText className="w-4 h-4" /> : <ImageIcon className="w-4 h-4" />}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-semibold text-gray-250 truncate" title={doc.filename}>
                        {doc.filename}
                      </p>
                      <div className="flex items-center gap-2 text-[10px] text-gray-500 mt-1">
                        <span>{formatSize(doc.size_bytes)}</span>
                        <span>•</span>
                        <span>{doc.page_count} {doc.page_count === 1 ? 'page' : 'pages'}</span>
                      </div>
                      <div className="flex items-center gap-2 text-[10px] mt-1.5">
                        <span className="text-gray-500">OCR Conf:</span>
                        <span className={`font-bold ${
                          doc.avg_confidence > 0.85 ? 'text-green-400' :
                          doc.avg_confidence > 0.7 ? 'text-yellow-400' : 'text-red-400'
                        }`}>
                          {doc.avg_confidence === 1.0 ? 'Native (100%)' : `${(doc.avg_confidence * 100).toFixed(1)}%`}
                        </span>
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* LLM & Ollama Configuration */}
        <div className="border-t border-gray-850 pt-4">
          <button 
            onClick={() => setShowSettings(!showSettings)}
            className="w-full flex items-center justify-between text-xs font-bold text-gray-400 uppercase tracking-wider hover:text-white transition py-1"
          >
            <span className="flex items-center gap-2">
              <SettingsIcon className="w-4 h-4 text-indigo-400" />
              LLM Config Settings
            </span>
            {showSettings ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>

          {showSettings && (
            <form onSubmit={handleSaveSettings} className="mt-3 space-y-3 bg-gray-950/40 p-3 rounded-xl border border-gray-850/60">
              <div className="space-y-1">
                <label className="text-[10px] font-medium text-gray-500 uppercase">Ollama Endpoint</label>
                <input 
                  type="text" 
                  value={tempUrl} 
                  onChange={(e) => setTempUrl(e.target.value)}
                  className="w-full text-xs bg-gray-900 border border-gray-800 rounded-lg px-2.5 py-1.5 text-gray-250 focus:outline-none focus:border-blue-500 transition"
                  placeholder="e.g. http://localhost:11434"
                  required
                />
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-medium text-gray-500 uppercase">Model Name</label>
                <input 
                  type="text" 
                  value={tempModel} 
                  onChange={(e) => setTempModel(e.target.value)}
                  className="w-full text-xs bg-gray-900 border border-gray-800 rounded-lg px-2.5 py-1.5 text-gray-250 focus:outline-none focus:border-blue-500 transition"
                  placeholder="e.g. llama3.1"
                  required
                />
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-medium text-gray-500 uppercase">Chat Mode</label>
                <select
                  value={tempMode}
                  onChange={(e) => setTempMode(e.target.value)}
                  className="w-full text-xs bg-gray-900 border border-gray-800 rounded-lg px-2.5 py-1.5 text-gray-300 focus:outline-none focus:border-blue-500 transition"
                >
                  <option value="hybrid">Hybrid (Auto-detect)</option>
                  <option value="grounded">Grounded (Document only)</option>
                  <option value="conversational">Conversational</option>
                </select>
              </div>

              <button 
                type="submit"
                className="w-full bg-blue-600/25 hover:bg-blue-600/40 border border-blue-500/30 text-blue-400 font-semibold text-xs py-1.5 rounded-lg transition"
              >
                Apply Configuration
              </button>
            </form>
          )}
        </div>

      </div>

      {/* Sidebar Footer */}
      <div className="p-4 border-t border-gray-800 bg-gray-950/20">
        <button 
          onClick={onClearDatabase}
          disabled={isClearing || documents.length === 0}
          className="w-full bg-red-950/30 hover:bg-red-950/60 border border-red-500/20 disabled:border-gray-800/40 disabled:bg-transparent disabled:text-gray-600 text-red-400 font-bold text-xs py-2.5 rounded-xl transition duration-150 flex items-center justify-center gap-2 cursor-pointer disabled:cursor-not-allowed"
        >
          <Trash2 className="w-4 h-4" />
          {isClearing ? 'Clearing Index...' : 'Clear Knowledge Base'}
        </button>
      </div>
    </aside>
  );
}
