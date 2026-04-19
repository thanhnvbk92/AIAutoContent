import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Settings as SettingsIcon, Database, Cpu, MessageSquare, Save, Globe, Clock, Zap } from 'lucide-react';
import { motion } from 'framer-motion';

const API_BASE_URL = 'http://localhost:8000/api';

export default function Settings() {
  const [templates, setTemplates] = useState([]);
  const [automationSettings, setAutomationSettings] = useState({ 
    auto_pilot_interval: 120, 
    batch_limit: 10,
    ai_model_pool: '' 
  });
  const [newModel, setNewModel] = useState('');
  const [loading, setLoading] = useState(true);
  const [savingId, setSavingId] = useState(null);
  const [isSavingAutomation, setIsSavingAutomation] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [templatesRes, settingsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/templates`),
        axios.get(`${API_BASE_URL}/settings`)
      ]);
      setTemplates(templatesRes.data);
      setAutomationSettings(settingsRes.data);
    } catch (err) {
      console.error("Error fetching settings:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddModel = () => {
    if (!newModel.trim()) return;
    const currentPool = automationSettings.ai_model_pool ? automationSettings.ai_model_pool.split(',') : [];
    if (!currentPool.includes(newModel.trim())) {
      const updatedPool = [...currentPool, newModel.trim()].join(',');
      setAutomationSettings({ ...automationSettings, ai_model_pool: updatedPool });
    }
    setNewModel('');
  };

  const removeModel = (modelToRemove) => {
    const updatedPool = automationSettings.ai_model_pool
      .split(',')
      .filter(m => m !== modelToRemove)
      .join(',');
    setAutomationSettings({ ...automationSettings, ai_model_pool: updatedPool });
  };

  const updateCategoryId = async (templateId, newId) => {
    setSavingId(templateId);
    try {
      await axios.post(`${API_BASE_URL}/templates/${templateId}/category?wp_category_id=${newId}`);
      // Simple refresh
    } catch (err) {
      console.error("Lỗi cập nhật Category ID", err);
      alert("Không thể cập nhật Category ID");
    } finally {
      setSavingId(null);
    }
  };

  const handleSaveAutomation = async () => {
    setIsSavingAutomation(true);
    try {
      await axios.post(`${API_BASE_URL}/settings`, automationSettings);
      alert("Đã cập nhật cấu hình Tự động hóa thành công!");
    } catch (err) {
      console.error("Error saving automation settings:", err);
      alert("Lỗi khi lưu cấu hình.");
    } finally {
      setIsSavingAutomation(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Automation Config Block */}
        <div className="bg-white/5 backdrop-blur-xl rounded-3xl p-8 border border-white/10 md:col-span-2">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="p-3 bg-amber-500/20 text-amber-400 rounded-2xl">
                <Zap size={24} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-white">Cấu hình Hệ thống (Full Auto-Pilot)</h2>
                <p className="text-sm text-slate-400">Điều chỉnh chu kỳ vận hành, quy mô nội dung và Model AI dự phòng</p>
              </div>
            </div>
            
            <button 
              onClick={handleSaveAutomation}
              disabled={isSavingAutomation}
              className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-amber-500 to-orange-600 text-white font-bold rounded-2xl hover:shadow-[0_0_20px_rgba(245,158,11,0.3)] transition-all disabled:opacity-50"
            >
              {isSavingAutomation ? <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" /> : <Save size={20} />}
              Lưu cấu hình
            </button>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
            <div className="space-y-2">
              <label className="flex items-center gap-2 text-sm font-bold text-slate-300">
                <Clock size={16} className="text-amber-400" />
                Chu kỳ chạy lại (phút)
              </label>
              <input 
                type="number"
                value={automationSettings.auto_pilot_interval}
                onChange={(e) => setAutomationSettings({...automationSettings, auto_pilot_interval: parseInt(e.target.value)})}
                className="w-full bg-slate-800 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-amber-500 transition-all"
                placeholder="Ví dụ: 120"
              />
            </div>

            <div className="space-y-2">
              <label className="flex items-center gap-2 text-sm font-bold text-slate-300">
                <Database size={16} className="text-amber-400" />
                Giới hạn bài mỗi lượt
              </label>
              <input 
                type="number"
                value={automationSettings.batch_limit}
                onChange={(e) => setAutomationSettings({...automationSettings, batch_limit: parseInt(e.target.value)})}
                className="w-full bg-slate-800 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-amber-500 transition-all"
                placeholder="Ví dụ: 10"
              />
            </div>

            <div className="space-y-3">
              <label className="flex items-center gap-2 text-sm font-bold text-slate-300">
                <Cpu size={16} className="text-amber-400" />
                Model AI Hiện tại (Ưu tiên)
              </label>
              <div className="px-4 py-3 bg-emerald-500/10 border border-emerald-500/20 rounded-xl">
                 <span className="text-emerald-400 font-mono text-xs">{automationSettings.ai_model_pool.split(',')[0] || 'Chưa cấu hình'}</span>
              </div>
            </div>
          </div>

          {/* AI Model Pool Manager */}
          <div className="pt-6 border-t border-white/5 space-y-4">
            <h3 className="text-sm font-bold text-slate-300 flex items-center gap-2">
              <Cpu size={16} className="text-amber-500" />
              AI Model Pool (Tự động Failover khi lỗi 429)
            </h3>
            
            <div className="flex flex-wrap gap-2 mb-4">
              {automationSettings.ai_model_pool.split(',').filter(m => m).map((model, idx) => (
                <div key={idx} className="flex items-center gap-2 px-3 py-1.5 bg-white/5 border border-white/10 rounded-full group">
                  <span className="text-xs text-slate-300">{model}</span>
                  <button 
                    onClick={() => removeModel(model)}
                    className="text-slate-500 hover:text-red-400 transition-colors"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>

            <div className="flex gap-2">
              <input 
                type="text"
                value={newModel}
                onChange={(e) => setNewModel(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleAddModel()}
                className="flex-1 bg-slate-800/50 border border-white/10 rounded-xl px-4 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                placeholder="Nhập tên model OpenRouter (ví dụ: meta-llama/llama-3-8b-instruct:free)"
              />
              <button 
                onClick={handleAddModel}
                className="px-4 py-2 bg-white/10 hover:bg-white/20 text-white text-xs font-bold rounded-xl transition-all"
              >
                Thêm Model
              </button>
            </div>
            <p className="text-[10px] text-slate-500 italic">Thêm nhiều model để hệ thống tự động chuyển đổi nếu model chính bị giới hạn yêu cầu (Rate Limit).</p>
          </div>
        </div>

        {/* WordPress Config Block */}
        <div className="bg-white/5 backdrop-blur-xl rounded-3xl p-8 border border-white/10">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-blue-500/20 text-blue-400 rounded-2xl">
              <Globe size={24} />
            </div>
            <h2 className="text-xl font-bold text-white">Kết nối WordPress</h2>
          </div>
          
          <div className="space-y-4">
            <p className="text-sm text-slate-400 mb-2">Thông tin kết nối được lấy từ file .env. Hãy chắc chắn bạn đã cấu hình chính xác.</p>
            <div className="grid grid-cols-1 gap-3">
              <div className="px-4 py-3 bg-white/5 border border-white/5 rounded-xl">
                <span className="block text-[10px] uppercase font-bold text-slate-500 mb-1">Trạng thái Site</span>
                <span className="text-emerald-400 font-medium text-sm flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" /> Sẵn sàng kết nối
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Templates Mapping */}
        <div className="bg-white/5 backdrop-blur-xl rounded-3xl p-8 border border-white/10">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-3 bg-purple-500/20 text-purple-400 rounded-2xl">
              <MessageSquare size={24} />
            </div>
            <h2 className="text-xl font-bold text-white">Mapping Danh mục (Categories)</h2>
          </div>
          
          <p className="text-sm text-slate-400 mb-6">
            Nhập ID Category của WordPress tương ứng cho từng mẫu nội dung.
          </p>

          <div className="space-y-4 max-h-[400px] overflow-y-auto custom-scrollbar pr-2">
            {loading ? (
              <div className="text-slate-500 text-center py-4">Đang tải...</div>
            ) : (
              templates.map((t, i) => (
                <motion.div 
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  key={t.id} 
                  className="p-5 rounded-2xl bg-white/5 border border-white/10 group hover:border-purple-500/30 transition-all"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <h3 className="text-white font-bold mb-1">{t.name}</h3>
                      <p className="text-xs text-slate-400 line-clamp-1">{t.description}</p>
                    </div>
                    
                    <div className="w-24 shrink-0">
                      <label className="block text-[10px] text-slate-500 font-bold uppercase mb-1">WP CAT ID</label>
                      <div className="relative">
                        <input 
                          type="number"
                          defaultValue={t.wp_category_id || ''}
                          onBlur={(e) => {
                            if (e.target.value != t.wp_category_id) {
                              updateCategoryId(t.id, e.target.value)
                            }
                          }}
                          className="w-full bg-slate-800 border border-white/10 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-purple-500"
                          placeholder="ID"
                        />
                        {savingId === t.id && (
                          <div className="absolute right-2 top-2.5">
                            <div className="w-4 h-4 border-2 border-purple-500 border-t-transparent rounded-full animate-spin"></div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </motion.div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
