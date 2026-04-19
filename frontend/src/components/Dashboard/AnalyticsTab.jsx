import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart2, Eye, MousePointerClick, TrendingUp, Zap, Target } from 'lucide-react';
import StatCard from './StatCard';

export default function AnalyticsTab() {
  const [analytics, setAnalytics] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const res = await axios.get('http://localhost:8000/api/analytics');
      setAnalytics(res.data);
    } catch (error) {
      console.error("Error fetching analytics:", error);
    } finally {
      setLoading(false);
    }
  };

  const totals = analytics.reduce((acc, curr) => {
    acc.views += curr.views;
    acc.clicks += curr.clicks;
    acc.conversions += curr.conversions;
    return acc;
  }, { views: 0, clicks: 0, conversions: 0 });

  const ctr = totals.views > 0 ? ((totals.clicks / totals.views) * 100).toFixed(2) : 0;

  const simulateTraffic = async () => {
    if (analytics.length === 0) {
      alert("Cần có ít nhất 1 bài viết được xuất bản để chạy Simulate Traffic.");
      return;
    }
    
    // Pick random content
    const randomContent = analytics[Math.floor(Math.random() * analytics.length)];
    const simViews = Math.floor(Math.random() * 50) + 10;
    const simClicks = Math.floor(Math.random() * 10);
    
    try {
      await axios.post(`http://localhost:8000/api/analytics/track/${randomContent.content_id}?views=${simViews}&clicks=${simClicks}`);
      fetchAnalytics();
    } catch (error) {
      console.error("Traffic sim error", error);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-teal-500"></div>
      </div>
    );
  }

  // Sort by views descending
  const sortedAnalytics = [...analytics].sort((a, b) => b.views - a.views);

  return (
    <div className="space-y-6 pb-20">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white/5 p-6 rounded-3xl border border-white/10 backdrop-blur-xl">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <BarChart2 className="text-teal-400" />
            Phân tích & Tối ưu (Analytics)
          </h2>
          <p className="text-slate-400 text-sm mt-1">Đo lường hiệu quả nội dung để tìm ra "Công thức mỏ vàng"</p>
        </div>
        
        <button 
          onClick={simulateTraffic}
          className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-orange-500/10 text-orange-400 border border-orange-500/20 hover:bg-orange-500/20 hover:text-orange-300 font-bold transition-all whitespace-nowrap"
        >
          <Zap size={18} className="fill-current" /> Bơm Traffic Test
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard title="Tổng Lượt Xem" value={totals.views} icon={Eye} color="blue" />
        <StatCard title="Tổng Click Link" value={totals.clicks} icon={MousePointerClick} color="green" />
        <StatCard title="Tỉ lệ CTR" value={`${ctr}%`} icon={TrendingUp} color="purple" trend={totals.views > 0 ? 1 : 0} />
        <StatCard title="Chuyển đổi" value={totals.conversions} icon={Target} color="orange" />
      </div>

      <div className="bg-white/5 backdrop-blur-xl rounded-3xl border border-white/10 overflow-hidden">
        <div className="p-6 border-b border-white/5 bg-white/[0.02]">
          <h3 className="text-lg font-bold text-white">Bảng Xếp Hạng Bài Viết (Top Performing)</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="border-b border-white/5 bg-black/20">
                <th className="p-4 text-slate-400 text-xs font-bold uppercase tracking-widest pl-6">ID Bài viết</th>
                <th className="p-4 text-slate-400 text-xs font-bold uppercase tracking-widest">Tiêu đề (Content Title)</th>
                <th className="p-4 text-slate-400 text-xs font-bold uppercase tracking-widest text-center">Lượt xem (Views)</th>
                <th className="p-4 text-slate-400 text-xs font-bold uppercase tracking-widest text-center">Lượt Click</th>
                <th className="p-4 text-slate-400 text-xs font-bold uppercase tracking-widest text-right pr-6">CTR</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              <AnimatePresence>
                {sortedAnalytics.map((item, idx) => {
                  const itemCtr = item.views > 0 ? ((item.clicks / item.views) * 100).toFixed(1) : 0;
                  return (
                    <motion.tr
                      key={item.content_id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.05 }}
                      className="hover:bg-white/[0.03] transition-colors group"
                    >
                      <td className="p-4 pl-6 text-slate-500 font-mono text-sm">#{item.content_id}</td>
                      <td className="p-4 font-semibold text-slate-200 line-clamp-1 max-w-[300px]" title={item.title}>
                        {item.title}
                      </td>
                      <td className="p-4 text-center">
                        <span className="inline-flex items-center justify-center px-3 py-1 rounded-lg bg-blue-500/10 text-blue-400 font-bold min-w-[3rem]">
                          {item.views}
                        </span>
                      </td>
                      <td className="p-4 text-center">
                        <span className="inline-flex items-center justify-center px-3 py-1 rounded-lg bg-green-500/10 text-green-400 font-bold min-w-[3rem]">
                          {item.clicks}
                        </span>
                      </td>
                      <td className="p-4 pr-6 text-right font-mono text-fuchsia-400">
                        {itemCtr}%
                      </td>
                    </motion.tr>
                  );
                })}
              </AnimatePresence>
              
              {sortedAnalytics.length === 0 && (
                <tr>
                  <td colSpan="5" className="p-12 text-center text-slate-500">
                    Chưa có bài viết nào được xuất bản hoặc có dữ liệu Analytics. Hãy xuất bản nội dung và thử bấm bơm Traffic.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
