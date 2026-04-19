import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, X, Send, Sparkles } from 'lucide-react';
import { cn } from '../../lib/utils';

export default function TopicForm({ onAdd }) {
  const [isOpen, setIsOpen] = useState(false);
  const [formData, setFormData] = useState({ keyword: '', description: '', template_id: '' });
  const [templates, setTemplates] = useState([]);

  useEffect(() => {
    if (isOpen) {
      axios.get('http://localhost:8000/api/templates')
        .then(res => {
          setTemplates(res.data);
          if (res.data.length > 0 && !formData.template_id) {
            setFormData(prev => ({ ...prev, template_id: res.data[0].id }));
          }
        })
        .catch(err => console.error("Error loading templates", err));
    }
  }, [isOpen]);

  const handleSubmit = (e) => {
    e.preventDefault();
    onAdd({
      ...formData, 
      template_id: formData.template_id ? parseInt(formData.template_id) : null
    });
    setFormData({ keyword: '', description: '', template_id: templates.length > 0 ? templates[0].id : '' });
    setIsOpen(false);
  };

  return (
    <>
      <button
        onClick={() => setIsOpen(true)}
        className="flex items-center gap-2 px-6 py-3 rounded-2xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold shadow-lg shadow-indigo-600/20 transition-all active:scale-95"
      >
        <Plus size={20} />
        Thêm Topic Mới
      </button>

      <AnimatePresence>
        {isOpen && (
          <div className="fixed inset-0 z-[100] flex items-center justify-center px-4">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsOpen(false)}
              className="absolute inset-0 bg-slate-950/80 backdrop-blur-sm"
            />
            
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 20 }}
              className="relative w-full max-w-lg bg-slate-900 border border-white/10 rounded-[32px] p-8 shadow-2xl overflow-hidden"
            >
              {/* Decorative background */}
              <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-600/20 blur-3xl -z-10" />
              <div className="absolute bottom-0 left-0 w-32 h-32 bg-purple-600/20 blur-3xl -z-10" />

              <div className="flex justify-between items-center mb-8">
                <div className="flex items-center gap-3">
                  <div className="p-3 rounded-2xl bg-indigo-600 shadow-lg">
                    <Sparkles className="text-white" size={20} />
                  </div>
                  <h2 className="text-2xl font-bold text-white">Thêm Topic Mới</h2>
                </div>
                <button 
                  onClick={() => setIsOpen(false)}
                  className="p-2 rounded-xl text-slate-500 hover:bg-white/5 hover:text-white transition-all"
                >
                  <X size={24} />
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="space-y-2">
                  <label className="text-slate-400 text-xs font-bold uppercase tracking-widest px-1">Từ khóa (Keyword)</label>
                  <input
                    type="text"
                    required
                    placeholder="Ví dụ: AI Content, ChatGPT, Marketing..."
                    className="w-full h-14 px-6 rounded-2xl bg-white/5 border border-white/10 text-white placeholder:text-slate-600 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all"
                    value={formData.keyword}
                    onChange={(e) => setFormData({...formData, keyword: e.target.value})}
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-slate-400 text-xs font-bold uppercase tracking-widest px-1">Mẫu bài viết (Template)</label>
                  <select
                    className="w-full h-14 px-6 rounded-2xl bg-slate-800 border border-white/10 text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all appearance-none cursor-pointer"
                    value={formData.template_id}
                    onChange={(e) => setFormData({...formData, template_id: e.target.value})}
                  >
                    <option value="">-- Mặc định (Không dùng mẫu) --</option>
                    {templates.map(t => (
                      <option key={t.id} value={t.id}>{t.name} - {t.description}</option>
                    ))}
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-slate-400 text-xs font-bold uppercase tracking-widest px-1">Mô tả chi tiết (Tùy chọn)</label>
                  <textarea
                    rows={4}
                    placeholder="Hướng dẫn thêm cho AI..."
                    className="w-full px-6 py-4 rounded-2xl bg-white/5 border border-white/10 text-white placeholder:text-slate-600 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all resize-none"
                    value={formData.description}
                    onChange={(e) => setFormData({...formData, description: e.target.value})}
                  />
                </div>

                <button
                  type="submit"
                  className="w-full h-14 flex items-center justify-center gap-2 rounded-2xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-lg shadow-lg shadow-indigo-600/20 transition-all active:scale-95"
                >
                  <Send size={20} />
                  Xác nhận thêm
                </button>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
}
