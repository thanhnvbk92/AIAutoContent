import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MoreVertical, CheckCircle, Clock, Loader2, AlertCircle, Eye, Sparkles } from 'lucide-react';
import { cn } from '../../lib/utils';

export default function TopicTable({ topics, onViewContent }) {
  const getStatusBadge = (status) => {
    switch (status) {
      case 'published':
        return (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-fuchsia-500/10 text-fuchsia-400 border border-fuchsia-500/20 text-xs font-bold uppercase tracking-wider">
            <Sparkles size={14} /> Đã xuất bản
          </div>
        );
      case 'completed':
        return (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-bold uppercase tracking-wider">
            <CheckCircle size={14} /> Hoàn thành
          </div>
        );
      case 'processing':
        return (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20 text-xs font-bold uppercase tracking-wider">
            <Loader2 size={14} className="animate-spin" /> Đang chạy
          </div>
        );
      case 'failed':
        return (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-red-500/10 text-red-400 border border-red-500/20 text-xs font-bold uppercase tracking-wider">
            <AlertCircle size={14} /> Lỗi
          </div>
        );
      default:
        return (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-slate-500/10 text-slate-400 border border-slate-500/20 text-xs font-bold uppercase tracking-wider">
            <Clock size={14} /> Đang chờ
          </div>
        );
    }
  };

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-3xl border border-white/10 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr className="border-b border-white/5">
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest">ID</th>
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest">Từ khóa</th>
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest">Mô tả</th>
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest">Trạng thái</th>
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest">Thời gian</th>
              <th className="p-6 text-slate-400 text-xs font-bold uppercase tracking-widest"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            <AnimatePresence mode="popLayout">
              {topics.map((t, index) => (
                <motion.tr
                  key={t.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ delay: index * 0.05 }}
                  className="group hover:bg-white/[0.02] transition-colors"
                >
                  <td className="p-6 text-slate-500 font-mono text-sm">#{t.id}</td>
                  <td className="p-6">
                    <span className="text-white font-semibold group-hover:text-indigo-400 transition-colors">
                      {t.keyword}
                    </span>
                  </td>
                  <td className="p-6">
                    <p className="text-slate-400 text-sm truncate max-w-[200px]" title={t.description || 'Không có mô tả'}>
                      {t.description || '---'}
                    </p>
                  </td>
                  <td className="p-6">
                    {getStatusBadge(t.status)}
                  </td>
                  <td className="p-6">
                    <div className="flex flex-col gap-1 text-[10px] whitespace-nowrap">
                      <div className="flex items-center gap-1.5 text-slate-400">
                        <Clock size={10} className="text-slate-500" />
                        <span>Tạo: {t.created_at ? new Date(t.created_at).toLocaleString('vi-VN', {hour:'2-digit', minute:'2-digit', day:'2-digit', month:'2-digit'}) : '---'}</span>
                      </div>
                      {t.completed_at && (
                        <div className="flex items-center gap-1.5 text-emerald-400/80">
                          <CheckCircle size={10} />
                          <span>Xong: {new Date(t.completed_at).toLocaleString('vi-VN', {hour:'2-digit', minute:'2-digit', day:'2-digit', month:'2-digit'})}</span>
                        </div>
                      )}
                    </div>
                  </td>
                  <td className="p-6 text-right">
                    {t.status === 'completed' || t.status === 'published' ? (
                      <button 
                        onClick={() => onViewContent(t.id)}
                        className="flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500/20 hover:text-indigo-300 font-semibold transition-all ml-auto"
                      >
                        <Eye size={16} /> Xem
                      </button>
                    ) : (
                      <button className="p-2 rounded-lg hover:bg-white/10 text-slate-500 hover:text-white transition-all">
                        <MoreVertical size={18} />
                      </button>
                    )}
                  </td>
                </motion.tr>
              ))}
            </AnimatePresence>
            {topics.length === 0 && (
              <tr>
                <td colSpan="5" className="p-12 text-center">
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex flex-col items-center gap-4 text-slate-500"
                  >
                    <div className="w-16 h-16 rounded-3xl bg-white/5 flex items-center justify-center border border-white/10">
                      <Clock size={32} />
                    </div>
                    <div>
                      <p className="font-semibold text-white">Chưa có chủ đề nào</p>
                      <p className="text-sm">Hãy thêm từ khóa mới để bắt đầu tạo nội dung.</p>
                    </div>
                  </motion.div>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
