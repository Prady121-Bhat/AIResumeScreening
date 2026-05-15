/**
 * Horizontal bar chart showing role prediction probabilities.
 * Props: probabilities ({ [role]: percent })
 */
import { motion } from "framer-motion";

const COLORS = [
  "#3b82f6", "#8b5cf6", "#10b981", "#f59e0b",
  "#ef4444", "#06b6d4", "#ec4899", "#84cc16",
  "#f97316", "#6366f1",
];

const RoleChart = ({ probabilities = {} }) => {
  const sorted = Object.entries(probabilities)
    .sort(([, a], [, b]) => b - a)
    .slice(0, 6); // top 6 roles

  if (!sorted.length) return null;

  return (
    <div className="space-y-3">
      {sorted.map(([role, prob], i) => (
        <div key={role} className="flex items-center gap-3">
          <span className="text-xs text-slate-400 w-36 truncate text-right">{role}</span>
          <div className="flex-1 bg-slate-700/50 rounded-full h-2 overflow-hidden">
            <motion.div
              className="h-2 rounded-full"
              style={{ backgroundColor: COLORS[i % COLORS.length] }}
              initial={{ width: 0 }}
              animate={{ width: `${prob}%` }}
              transition={{ duration: 0.8, delay: i * 0.1, ease: "easeOut" }}
            />
          </div>
          <span className="text-xs font-semibold text-slate-300 w-10 text-right">
            {prob.toFixed(1)}%
          </span>
        </div>
      ))}
    </div>
  );
};

export default RoleChart;
