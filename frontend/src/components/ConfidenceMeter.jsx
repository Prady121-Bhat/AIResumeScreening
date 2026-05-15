/**
 * Semicircular confidence gauge.
 * Props: confidence (0-100)
 */
import { motion } from "framer-motion";

const ConfidenceMeter = ({ confidence = 0 }) => {
  // Semicircle: 180 degrees
  const radius = 60;
  const circumference = Math.PI * radius; // half circle
  const offset = circumference - (confidence / 100) * circumference;

  const color =
    confidence >= 80 ? "#10b981"
    : confidence >= 60 ? "#3b82f6"
    : confidence >= 40 ? "#f59e0b"
    : "#ef4444";

  return (
    <div className="flex flex-col items-center">
      <svg width="160" height="90" viewBox="0 0 160 90">
        {/* Track */}
        <path
          d="M 10 80 A 70 70 0 0 1 150 80"
          fill="none"
          stroke="#1e293b"
          strokeWidth="12"
          strokeLinecap="round"
        />
        {/* Animated fill */}
        <motion.path
          d="M 10 80 A 70 70 0 0 1 150 80"
          fill="none"
          stroke={color}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.2, ease: "easeOut" }}
        />
        {/* Center value */}
        <text x="80" y="72" textAnchor="middle" fill="white" fontSize="20" fontWeight="bold">
          {confidence}%
        </text>
      </svg>
      <p className="text-xs text-slate-400 -mt-1">Model Confidence</p>
    </div>
  );
};

export default ConfidenceMeter;
