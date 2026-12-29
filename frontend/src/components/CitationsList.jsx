import React, { useState } from 'react';
import { Quote, Search, Percent, CheckCircle, FileText, ChevronDown, ChevronUp } from 'lucide-react';

export default function CitationsList({ chunks }) {
  const [isOpen, setIsOpen] = useState(false);

  if (!chunks || chunks.length === 0) return null;

  return (
    <div className="mt-3 border border-gray-800 bg-gray-950/20 rounded-xl overflow-hidden">
      {/* Header / Toggle Button */}
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-2.5 bg-gray-900/50 hover:bg-gray-900 transition flex items-center justify-between text-xs font-semibold text-gray-400"
      >
        <span className="flex items-center gap-2 text-cyan-400">
          <Search className="w-4 h-4" />
          Retrieved Context Citations ({chunks.length})
        </span>
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500 font-medium">Click to inspect</span>
          {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </div>
      </button>

      {/* Citations Drawer */}
      {isOpen && (
        <div className="p-3 divide-y divide-gray-850 max-h-80 overflow-y-auto space-y-3">
          {chunks.map((chunk, idx) => {
            const isPdf = chunk.source.toLowerCase().endsWith('.pdf');
            return (
              <div key={idx} className="pt-3 first:pt-0 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2 text-[10px]">
                  
                  {/* File & Page Citation */}
                  <div className="flex items-center gap-1.5 text-gray-300 font-semibold bg-gray-900 px-2 py-0.5 rounded-lg border border-gray-800">
                    <FileText className="w-3 h-3 text-blue-400" />
                    <span className="truncate max-w-[140px]">{chunk.source}</span>
                    <span className="text-gray-500 font-normal">p. {chunk.page}</span>
                  </div>

                  {/* Similarity Score and Confidence */}
                  <div className="flex items-center gap-2">
                    
                    {/* Similarity */}
                    <span className="flex items-center gap-1 text-cyan-400 font-bold bg-cyan-500/10 border border-cyan-500/25 px-1.5 py-0.5 rounded-lg">
                      <Percent className="w-2.5 h-2.5" />
                      Match: {(chunk.similarity_score * 100).toFixed(1)}%
                    </span>

                    {/* OCR Info */}
                    <span className="text-gray-500 bg-gray-900 px-2 py-0.5 rounded-lg border border-gray-850">
                      {chunk.method}
                    </span>

                  </div>
                </div>

                {/* Text Block Content */}
                <div className="p-3 bg-gray-950 border border-gray-850/60 rounded-xl">
                  <p className="text-[11px] text-gray-400 leading-relaxed font-mono whitespace-pre-wrap">
                    {chunk.content}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
