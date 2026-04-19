import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Layers, ListTodo, CircleCheck, Play, Bell, Sparkles } from 'lucide-react';
import Sidebar from './components/Dashboard/Sidebar';
import StatCard from './components/Dashboard/StatCard';
import TopicTable from './components/Dashboard/TopicTable';
import TopicForm from './components/Dashboard/TopicForm';
import ContentModal from './components/Dashboard/ContentModal';
import Settings from './components/Dashboard/Settings';
import History from './components/Dashboard/History';
import AnalyticsTab from './components/Dashboard/AnalyticsTab';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [topics, setTopics] = useState([]);
  const [stats, setStats] = useState({ total_topics: 0, pending: 0, completed: 0 });
  const [loading, setLoading] = useState(false);
  const [isInitializing, setIsInitializing] = useState(true);
  const [viewedTopicId, setViewedTopicId] = useState(null);

  const fetchData = async () => {
    try {
      const [statsRes, topicsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/stats`),
        axios.get(`${API_BASE_URL}/topics`)
      ]);
      setStats(statsRes.data);
      setTopics(topicsRes.data);
    } catch (error) {
      console.error("Error fetching data:", error);
    } finally {
      setIsInitializing(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Auto refresh every 5 seconds to get updates
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleAddTopic = async (topicData) => {
    try {
      await axios.post(`${API_BASE_URL}/topics`, topicData);
      fetchData(); // Refresh list
    } catch (error) {
      alert("Lỗi khi thêm Topic. Vui lòng kiểm tra console hoặc backend.");
    }
  };

  const handleRunPipeline = async () => {
    setLoading(true);
    try {
      await axios.post(`${API_BASE_URL}/run-pipeline`);
      // It runs in background, refresh data slightly later
      setTimeout(fetchData, 1000);
    } catch (error) {
      alert("Lỗi khi chạy Pipeline.");
    } finally {
      setLoading(false);
    }
  };

  if (isInitializing) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#070b14]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-[#070b14] overflow-hidden">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="flex-1 ml-64 p-8 relative overflow-y-auto h-screen">
        {/* Background Gradients */}
        <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-indigo-600/10 rounded-full blur-[120px] pointer-events-none" />
        <div className="absolute bottom-0 right-1/4 w-[400px] h-[400px] bg-purple-600/10 rounded-full blur-[100px] pointer-events-none" />

        <div className="relative z-10 max-w-6xl mx-auto space-y-8">
          {/* Header */}
          <header className="flex justify-between items-center bg-white/5 backdrop-blur-xl border border-white/10 p-4 rounded-3xl">
            <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400 pl-4">
              {activeTab === 'dashboard' ? 'Tổng quan Hệ thống' : 
               activeTab === 'history' ? 'Lịch sử Nội dung' : 
               activeTab === 'analytics' ? 'Phân tích & Tối ưu' :
               activeTab === 'settings' ? 'Cấu hình AI' : ''}
            </h1>
            <div className="flex items-center gap-4 pr-2">

              <button className="relative p-3 rounded-full bg-slate-800 border border-white/5 text-slate-300 hover:text-white hover:bg-slate-700 transition-all">
                <Bell size={20} />
                <span className="absolute top-2 right-2.5 w-2 h-2 bg-rose-500 rounded-full border border-slate-800" />
              </button>
            </div>
          </header>

          {activeTab === 'dashboard' && (
            <>
              {/* Stats Grid */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                <StatCard 
                  title="Tổng Chủ Đề" 
                  value={stats.total_topics} 
                  icon={Layers} 
                  color="blue" 
                />
                <StatCard 
                  title="Đang Chờ Xử Lý" 
                  value={stats.pending} 
                  icon={ListTodo} 
                  color="yellow" 
                  trend={0}
                />
                <StatCard 
                  title="Đã Hoàn Thành" 
                  value={stats.completed} 
                  icon={CircleCheck} 
                  color="green" 
                  trend={0}
                />
                <StatCard 
                  title="Đã Xuất Bản" 
                  value={stats.published || 0} 
                  icon={Sparkles} 
                  color="purple" 
                  trend={0}
                />
              </div>

              {/* Main Content Area */}
              <div className="space-y-6">
                <div className="flex justify-between items-end">
                  <div>
                    <h2 className="text-xl font-bold text-white mb-2">Danh sách Chủ đề (Topics)</h2>
                    <p className="text-sm text-slate-400">Quản lý và theo dõi tiến trình tạo nội dung tự động</p>
                  </div>
                  <TopicForm onAdd={handleAddTopic} />
                </div>

                <TopicTable topics={topics} onViewContent={setViewedTopicId} />
              </div>
            </>
          )}

          {activeTab === 'settings' && (
            <Settings />
          )}

          {activeTab === 'history' && (
            <History />
          )}

          {activeTab === 'analytics' && (
            <AnalyticsTab />
          )}

          {activeTab !== 'dashboard' && activeTab !== 'settings' && activeTab !== 'history' && activeTab !== 'analytics' && (
            <div className="flex flex-col items-center justify-center p-20 bg-white/5 backdrop-blur-xl border border-white/10 rounded-3xl">
              <div className="w-20 h-20 bg-indigo-500/20 rounded-full flex items-center justify-center mb-6">
                <Layers className="text-indigo-400" size={32} />
              </div>
              <h2 className="text-2xl font-bold text-white mb-2">Tính năng đang xây dựng</h2>
              <p className="text-slate-400 text-center max-w-md">
                Phần Trợ giúp sẽ sớm được cập nhật trong phiên bản tiếp theo.
              </p>
            </div>
          )}
        </div>

        {/* Modal Xem Nội dung */}
        <ContentModal 
          isOpen={!!viewedTopicId} 
          topicId={viewedTopicId} 
          onClose={() => setViewedTopicId(null)} 
        />
      </main>
    </div>
  );
}

export default App;
