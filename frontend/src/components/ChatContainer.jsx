import React, { useRef, useEffect } from 'react';
import { Send, Cpu, User, Loader, Sparkles } from 'lucide-react';
import CitationsList from './CitationsList';

// A lightweight, secure, regex-based Markdown-to-HTML parser for React
function Markdown({ text }) {
  if (!text) return null;
  
  // Escape basic HTML to avoid injection
  let html = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Bold markdown
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  
  // Italic markdown
  html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

  // Code blocks `code`
  html = html.replace(/`(.*?)`/g, '<code class="bg-gray-950/80 px-1.5 py-0.5 border border-gray-800/80 rounded font-mono text-[11px] text-cyan-400">$1</code>');
  
  // Clean custom line breaks
  html = html.replace(/\n\n/g, '<div class="my-2.5"></div>');
  html = html.replace(/\n/g, '<br />');

  return (
    <div 
      className="text-xs leading-relaxed text-gray-250 select-text"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}

export default function ChatContainer({ 
  messages, 
  inputValue, 
  setInputValue, 
  onSendMessage, 
  isLoading,
  selectedModel 
}) {
  const chatEndRef = useRef(null);

  // Auto-scroll to bottom of chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;
    onSendMessage();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-dark-900 overflow-hidden">
      {/* Chat Header */}
      <div className="px-8 py-4 border-b border-gray-850 bg-gray-950/10 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-gray-200">Interactive Q&A Session</h2>
        </div>
        <span className="text-[10px] text-gray-500 font-semibold bg-gray-900 border border-gray-800 px-3 py-1 rounded-full flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
          Model: {selectedModel}
        </span>
      </div>

      {/* Message Flow Area */}
      <div className="flex-1 overflow-y-auto min-h-0 px-8 py-6 space-y-6">
        {messages.length === 0 ? (
          /* Empty Chat / Welcome Panel */
          <div className="h-full flex flex-col items-center justify-center max-w-xl mx-auto text-center space-y-6 select-none">
            <div className="p-4 rounded-3xl bg-blue-600/10 text-blue-400 border border-blue-500/20 glow-brand">
              <Cpu className="w-10 h-10" />
            </div>
            <div className="space-y-2">
              <h2 className="text-xl font-bold text-gray-200">Welcome to DocuMind AI</h2>
              <p className="text-xs text-gray-400 leading-relaxed">
                Upload your files in the sidebar and ask document-grounded questions. The assistant will extract content via OCR, search for context matches, and construct answers using local LLMs.
              </p>
            </div>
            
            <div className="grid grid-cols-2 gap-4 w-full text-left">
              <div className="p-4 bg-gray-900/30 border border-gray-850 rounded-2xl">
                <span className="text-xs font-semibold text-blue-400">OCR Layer</span>
                <p className="text-[11px] text-gray-500 mt-1 leading-relaxed">Runs scanned files through PaddleOCR (primary) and EasyOCR (fallback).</p>
              </div>
              <div className="p-4 bg-gray-900/30 border border-gray-850 rounded-2xl">
                <span className="text-xs font-semibold text-cyan-400">FAISS Indexing</span>
                <p className="text-[11px] text-gray-500 mt-1 leading-relaxed">Generates MiniLM vector embeddings and ranks relevant chunks for retrieval.</p>
              </div>
            </div>
          </div>
        ) : (
          /* Message List */
          <div className="space-y-6">
            {messages.map((msg, index) => {
              const isUser = msg.role === 'user';
              return (
                <div 
                  key={index} 
                  className={`flex gap-4 ${isUser ? 'justify-end' : 'justify-start'}`}
                >
                  {/* Left Avatar for AI */}
                  {!isUser && (
                    <div className="w-8 h-8 rounded-xl bg-blue-600/10 border border-blue-500/20 text-blue-400 flex items-center justify-center flex-shrink-0">
                      <Cpu className="w-4 h-4" />
                    </div>
                  )}

                  {/* Message Bubble */}
                  <div className="max-w-[70%] space-y-2">
                    <div 
                      className={`p-4 rounded-2xl leading-relaxed text-xs border ${
                        isUser 
                          ? 'bg-gradient-to-br from-blue-600 to-indigo-600 text-white border-blue-500/20 shadow-lg' 
                          : 'bg-gray-900/50 text-gray-200 border-gray-850'
                      }`}
                    >
                      <Markdown text={msg.content} />
                    </div>

                    {/* Citations for AI Message */}
                    {!isUser && msg.chunks && msg.chunks.length > 0 && (
                      <CitationsList chunks={msg.chunks} />
                    )}
                  </div>

                  {/* Right Avatar for User */}
                  {isUser && (
                    <div className="w-8 h-8 rounded-xl bg-gray-850 text-gray-400 border border-gray-800 flex items-center justify-center flex-shrink-0">
                      <User className="w-4 h-4" />
                    </div>
                  )}
                </div>
              );
            })}

            {/* AI Generation State */}
            {isLoading && (
              <div className="flex gap-4 justify-start">
                <div className="w-8 h-8 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center flex-shrink-0">
                  <Loader className="w-4 h-4 animate-spin" />
                </div>
                <div className="p-4 bg-gray-900/30 border border-gray-850 rounded-2xl max-w-[70%] flex items-center gap-3">
                  <span className="text-xs text-gray-400 font-medium">DocuMind AI is thinking</span>
                  <div className="flex gap-1">
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full dot-animation" style={{animationDelay: '0s'}}></span>
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full dot-animation" style={{animationDelay: '0.2s'}}></span>
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full dot-animation" style={{animationDelay: '0.4s'}}></span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={chatEndRef} />
          </div>
        )}
      </div>

      {/* Input panel at bottom */}
      <div className="px-8 py-6 border-t border-gray-850 bg-gray-950/10">
        <form onSubmit={handleSubmit} className="flex gap-3 relative">
          <textarea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              messages.length === 0 
                ? "Index files first, then ask questions here..." 
                : "Ask a question about the uploaded documents..."
            }
            className="flex-1 bg-gray-900/60 border border-gray-800 rounded-2xl px-4 py-3.5 pr-14 text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition resize-none h-[48px] max-h-32"
          />
          <button 
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="absolute right-3.5 top-2.5 p-2 rounded-xl bg-blue-600 disabled:bg-gray-850 text-white disabled:text-gray-600 transition flex items-center justify-center cursor-pointer disabled:cursor-not-allowed"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
        <p className="text-[10px] text-gray-500 text-center mt-2.5 font-medium">
          Context matched automatically from FAISS. Low LLM temperature applied for high citation accuracy.
        </p>
      </div>
    </div>
  );
}
