import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, AlertCircle, CheckCircle, Loader } from 'lucide-react';

export default function UploadZone({ onUploadComplete, apiUrl }) {
  const [isDragActive, setIsDragActive] = useState(false);
  const [uploadingFiles, setUploadingFiles] = useState([]); // Array of { name, status, progress, error }
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setIsDragActive(true);
    } else if (e.type === "dragleave") {
      setIsDragActive(false);
    }
  };

  const processFiles = async (filesList) => {
    const files = Array.from(filesList).filter(file => {
      const ext = file.name.split('.').pop().toLowerCase();
      return ['pdf', 'jpg', 'jpeg', 'png'].includes(ext);
    });

    if (files.length === 0) {
      alert("Please upload valid files (PDF, JPG, JPEG, PNG).");
      return;
    }

    // Add files to local state
    const newUploads = files.map(f => ({
      name: f.name,
      status: 'processing', // 'processing' | 'success' | 'failed'
      error: null
    }));
    
    setUploadingFiles(prev => [...newUploads, ...prev]);

    // Upload each file
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const formData = new FormData();
      formData.append("files", file);

      try {
        const response = await fetch(`${apiUrl}/api/upload`, {
          method: "POST",
          body: formData,
        });

        const data = await response.json();
        
        if (response.ok) {
          const fileResult = data.results[0];
          
          setUploadingFiles(prev => prev.map(item => {
            if (item.name === file.name) {
              return {
                ...item,
                status: fileResult.status === 'success' ? 'success' : 'failed',
                error: fileResult.status === 'success' ? null : fileResult.message
              };
            }
            return item;
          }));
        } else {
          throw new Error(data.detail || "Server error occurred during OCR.");
        }
      } catch (err) {
        setUploadingFiles(prev => prev.map(item => {
          if (item.name === file.name) {
            return {
              ...item,
              status: 'failed',
              error: err.message || "Failed to connect to server."
            };
          }
          return item;
        }));
      }
    }

    // Notify parent to refresh document list
    onUploadComplete();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFiles(e.dataTransfer.files);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      processFiles(e.target.files);
    }
  };

  const onButtonClick = () => {
    fileInputRef.current.click();
  };

  return (
    <div className="space-y-4">
      {/* Drag & Drop Area */}
      <div 
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={onButtonClick}
        className={`w-full py-8 px-6 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center cursor-pointer transition duration-250 ${
          isDragActive 
            ? 'border-blue-500 bg-blue-500/5 glow-cyan' 
            : 'border-gray-800 hover:border-gray-700 bg-gray-950/20'
        }`}
      >
        <input 
          ref={fileInputRef}
          type="file" 
          multiple
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={handleChange}
          className="hidden" 
        />
        
        <div className={`p-3 rounded-2xl mb-3 transition duration-300 ${
          isDragActive ? 'bg-blue-600/20 text-blue-400' : 'bg-gray-900/50 text-gray-400'
        }`}>
          <UploadCloud className="w-8 h-8" />
        </div>
        
        <p className="text-sm font-semibold text-gray-200 text-center">
          Drag & drop your files here or <span className="text-blue-400 hover:underline">browse</span>
        </p>
        <p className="text-[10px] text-gray-500 mt-1 text-center font-medium">
          Supports scanned PDFs, JPG, JPEG, PNG • Up to 20MB
        </p>
      </div>

      {/* Uploading File Queue */}
      {uploadingFiles.length > 0 && (
        <div className="bg-gray-950/40 border border-gray-850 rounded-2xl p-4 max-h-48 overflow-y-auto space-y-3">
          <h4 className="text-[10px] font-bold text-gray-500 uppercase tracking-widest">Processing OCR Queue</h4>
          
          <div className="space-y-2">
            {uploadingFiles.map((file, idx) => (
              <div 
                key={file.name + idx}
                className="flex items-center justify-between text-xs p-2 bg-gray-900/30 border border-gray-850/50 rounded-xl"
              >
                <div className="flex items-center gap-2.5 min-w-0 flex-1">
                  <FileText className="w-4 h-4 text-gray-400 flex-shrink-0" />
                  <span className="font-medium text-gray-300 truncate" title={file.name}>
                    {file.name}
                  </span>
                </div>
                
                <div className="flex items-center gap-2 pl-4">
                  {file.status === 'processing' && (
                    <span className="flex items-center gap-1.5 text-blue-400 font-semibold text-[10px] bg-blue-500/10 border border-blue-500/20 px-2 py-0.5 rounded-full">
                      <Loader className="w-3 h-3 animate-spin" />
                      OCR Processing
                    </span>
                  )}
                  {file.status === 'success' && (
                    <span className="flex items-center gap-1.5 text-green-400 font-semibold text-[10px] bg-green-500/10 border border-green-500/20 px-2 py-0.5 rounded-full">
                      <CheckCircle className="w-3 h-3" />
                      Ready
                    </span>
                  )}
                  {file.status === 'failed' && (
                    <span 
                      className="flex items-center gap-1.5 text-red-400 font-semibold text-[10px] bg-red-500/10 border border-red-500/20 px-2 py-0.5 rounded-full"
                      title={file.error}
                    >
                      <AlertCircle className="w-3.5 h-3.5" />
                      Failed
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
