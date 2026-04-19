import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, FileText, Loader2 } from 'lucide-react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { cn } from '../../lib/utils';

export default function ContentModal({ topicId, isOpen, onClose }) {
  const [content, setContent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (isOpen && topicId) {
      setLoading(true);
      setError(null);
      axios.get(`http://localhost:8000/api/topics/${topicId}/content`)
        .then(res => setContent(res.data))
        .catch(err => setError("Không thể tải nội dung. Có thể bài viết chưa được tạo hoặc bị lỗi."))
        .finally(() => setLoading(false));
    } else {
      setContent(null);
    }
  }, [isOpen, topicId]);

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center px-4 py-8">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-slate-950/80 backdrop-blur-sm"
          />
          
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="relative w-full max-w-4xl max-h-full flex flex-col bg-[#0b1120] border border-white/10 rounded-[32px] overflow-hidden shadow-2xl"
          >
            {/* Header */}
            <div className="px-8 py-6 border-b border-white/5 flex justify-between items-center bg-white/5 backdrop-blur-md shrink-0">
              <div className="flex items-center gap-3 truncate pr-4">
                <div className="p-3 rounded-xl bg-indigo-500/20 text-indigo-400 shrink-0">
                  <FileText size={24} />
                </div>
                <h2 className="text-xl font-bold text-white truncate max-w-xl">
                  {content?.title || "Nội dung bài viết"}
                </h2>
              </div>
              <button 
                onClick={onClose}
                className="p-2 rounded-xl text-slate-500 hover:bg-white/10 hover:text-white transition-all shrink-0"
              >
                <X size={24} />
              </button>
            </div>

            {/* Body */}
            <div className="flex-1 overflow-y-auto p-8 relative">
              {loading ? (
                <div className="flex flex-col items-center justify-center py-20 text-indigo-400">
                  <Loader2 size={40} className="animate-spin mb-4" />
                  <p>Đang tải nội dung...</p>
                </div>
              ) : error ? (
                <div className="text-center py-20 text-red-400 bg-red-500/10 rounded-2xl">
                  <p>{error}</p>
                </div>
              ) : (
                <div className="prose prose-invert prose-indigo max-w-none prose-img:rounded-xl prose-img:shadow-xl prose-headings:text-slate-100 prose-a:text-indigo-400 hover:prose-a:text-indigo-300">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {content?.body || "*Không có nội dung*"}
                  </ReactMarkdown>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
