import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { Download, Eye, Calendar, Sparkles, FileText, Search } from 'lucide-react';
import ContentModal from './ContentModal';

export default function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [viewedTopicId, setViewedTopicId] = useState(null);

  useEffect(() => {
    fetchHistory();
    const interval = setInterval(fetchHistory, 10000); // Tự động cập nhật 10s một lần
    return () => clearInterval(interval);
  }, []);

  const fetchHistory = async () => {
    try {
      const res = await axios.get('http://localhost:8000/api/history');
      setHistory(res.data);
    } catch (error) {
      console.error("Error fetching history:", error);
    } finally {
      setLoading(false);
    }
  };

  const filteredHistory = history.filter(item => 
    item.title.toLowerCase().includes(search.toLowerCase()) || 
    (item.summary && item.summary.toLowerCase().includes(search.toLowerCase()))
  );

  if (loading && history.length === 0) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-fuchsia-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-20">
      {/* Header & Search */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white/5 p-6 rounded-3xl border border-white/10 backdrop-blur-xl">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Sparkles className="text-fuchsia-400" />
            Nội dung Đã xuất bản
          </h2>
          <p className="text-slate-400 text-sm mt-1">Quản lý và tải xuống các bài viết đã hoàn thiện</p>
        </div>
        
        <div className="relative w-full md:w-auto">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
          <input 
            type="text" 
            placeholder="Tìm kiếm nội dung..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full md:w-72 pl-10 pr-4 py-3 md:py-2.5 bg-slate-800/50 border border-white/10 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-fuchsia-500 focus:ring-1 focus:ring-fuchsia-500 transition-all"
          />
        </div>
      </div>

      {/* Grid Layout */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <AnimatePresence>
          {filteredHistory.map((item, idx) => (
            <motion.div 
              key={item.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9 }}
              transition={{ delay: (idx % 10) * 0.05 }}
              className="bg-white/5 border border-white/10 rounded-3xl p-6 flex flex-col hover:bg-white/10 hover:border-white/20 transition-all group relative overflow-hidden h-[280px]"
            >
              {/* Background Glow */}
              <div className="absolute top-0 right-0 w-32 h-32 bg-fuchsia-500/10 rounded-full blur-[40px] group-hover:bg-fuchsia-500/20 transition-all pointer-events-none" />

              <div className="flex-1 relative z-10 flex flex-col">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex flex-col gap-1 text-[10px] text-slate-400">
                    <div className="flex items-center gap-1.5">
                      <Calendar size={10} className="text-slate-500" />
                      <span>{item.published_at ? new Date(item.published_at).toLocaleString('vi-VN') : 'Vừa xong'}</span>
                    </div>
                    {(item.created_at || item.completed_at) && (
                      <div className="flex items-center gap-3 text-[9px] text-slate-500">
                         <span>Tạo: {item.created_at ? new Date(item.created_at).toLocaleDateString('vi-VN') : '--'}</span>
                         <span>Xong: {item.completed_at ? new Date(item.completed_at).toLocaleDateString('vi-VN') : '--'}</span>
                      </div>
                    )}
                  </div>
                  <span className="px-2 py-1 rounded-md bg-white/5 border border-white/10 font-mono text-xs text-slate-500">#{item.id}</span>
                </div>
                
                <h3 className="text-lg font-bold text-white mb-2 line-clamp-2 group-hover:text-fuchsia-400 transition-colors">
                  {item.title}
                </h3>
                
                <p className="text-sm text-slate-400 line-clamp-3 mb-6 flex-1">
                  {item.summary || "Không có tóm tắt. Mở xem chi tiết nội dung đầy đủ."}
                </p>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-white/5 relative z-10 mt-auto">
                <button 
                  onClick={() => setViewedTopicId(item.topic_id)}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl text-indigo-400 hover:bg-indigo-500/10 font-medium transition-all text-sm"
                >
                  <Eye size={16} /> Đọc ngay
                </button>
                
                {item.url && (
                  <a 
                    href={`http://localhost:8000${item.url}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-2 px-4 py-2 rounded-xl bg-fuchsia-500/10 text-fuchsia-400 hover:bg-fuchsia-500/20 font-medium transition-all text-sm shadow-lg shadow-fuchsia-500/10"
                  >
                    <Download size={16} /> File .md
                  </a>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filteredHistory.length === 0 && !loading && (
        <div className="flex flex-col items-center justify-center p-20 bg-white/5 rounded-3xl border border-white/10">
          <FileText size={48} className="text-slate-500 mb-4" />
          <h3 className="text-xl font-bold text-white mb-2">Không tìm thấy bài viết</h3>
          <p className="text-slate-400">Chưa có bài viết nào hoàn tất hoặc từ khóa không khớp.</p>
        </div>
      )}

      {/* Re-use ContentModal */}
      <ContentModal 
        isOpen={!!viewedTopicId} 
        topicId={viewedTopicId} 
        onClose={() => setViewedTopicId(null)} 
      />
    </div>
  );
}
