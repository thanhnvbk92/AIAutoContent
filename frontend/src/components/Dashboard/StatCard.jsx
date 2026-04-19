import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown } from 'lucide-react';
import { cn } from '../../lib/utils';

export default function StatCard({ title, value, icon: Icon, trend, color }) {
  const colors = {
    blue: "from-blue-500/20 to-indigo-600/20 text-blue-400 border-blue-500/20",
    green: "from-emerald-500/20 to-teal-600/20 text-emerald-400 border-emerald-500/20",
    yellow: "from-amber-500/20 to-orange-600/20 text-amber-400 border-amber-500/20",
    purple: "from-violet-500/20 to-purple-600/20 text-violet-400 border-violet-500/20",
  };

  return (
    <motion.div
      whileHover={{ y: -5 }}
      className={cn(
        "relative overflow-hidden p-6 rounded-3xl border bg-white/5 backdrop-blur-xl",
        colors[color] || colors.blue
      )}
    >
      <div className="flex justify-between items-start mb-4">
        <div className={cn(
          "p-3 rounded-2xl bg-gradient-to-br shadow-inner",
          color === 'blue' ? "from-blue-500 to-indigo-600" :
          color === 'green' ? "from-emerald-500 to-teal-600" :
          color === 'yellow' ? "from-amber-500 to-orange-600" :
          "from-violet-500 to-purple-600"
        )}>
          <Icon className="text-white" size={24} />
        </div>
        {trend && (
          <div className={cn(
            "flex items-center gap-1 px-2 py-1 rounded-full text-xs font-bold",
            trend > 0 ? "bg-emerald-500/10 text-emerald-400" : "bg-red-500/10 text-red-400"
          )}>
            {trend > 0 ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
            {Math.abs(trend)}%
          </div>
        )}
      </div>
      <div>
        <p className="text-slate-400 text-sm font-medium mb-1 uppercase tracking-wider">{title}</p>
        <h3 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400">
          {value}
        </h3>
      </div>
      
      {/* Decorative accent */}
      <div className="absolute -right-4 -bottom-4 w-24 h-24 bg-current opacity-5 blur-3xl pointer-events-none" />
    </motion.div>
  );
}
