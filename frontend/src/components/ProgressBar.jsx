/**
 * Animated horizontal progress bar.
 * Props: value (0-100), label, color ("green"|"blue"|"yellow"|"red")
 */
import { motion } from "framer-motion";

const COLOR_MAP = {
  green: "bg-emerald-500",
  blue: "bg-blue-500",
  yellow: "bg-amber-500",
  red: "bg-red-500",
};

const ProgressBar = ({ value = 0, label = "", color = "blue", showValue = true }) => {
  const barColor = COLOR_MAP[color] || COLOR_MAP.blue;

  return (
    <div className="w-full">
      {(label || showValue) && (
        <div className="flex justify-between items-center mb-1.5">
          {label && <span className="text-sm text-slate-300">{label}</span>}
          {showValue && (
            <span className="text-sm font-semibold text-white">{value}%</span>
          )}
        </div>
      )}
      <div className="w-full bg-slate-700/60 rounded-full h-2.5 overflow-hidden">
        <motion.div
          className={`h-2.5 rounded-full ${barColor}`}
          initial={{ width: 0 }}
          animate={{ width: `${value}%` }}
          transition={{ duration: 1, ease: "easeOut" }}
        />
      </div>
    </div>
  );
};

export default ProgressBar;
