/**
 * Skill badge with weight indicator.
 * Props: skill (string | {skill, weight}), type ("matched" | "missing" | "neutral")
 */
import { motion } from "framer-motion";

const TYPE_STYLES = {
  matched: "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30",
  missing: "bg-red-500/15 text-red-300 border border-red-500/30",
  neutral: "bg-slate-700/60 text-slate-300 border border-slate-600/40",
};

const WEIGHT_DOT = {
  high: "bg-yellow-400",    // weight >= 8
  medium: "bg-blue-400",   // weight 5-7
  low: "bg-slate-500",     // weight < 5
};

const SkillBadge = ({ skill, type = "neutral", index = 0 }) => {
  const name = typeof skill === "object" ? skill.skill : skill;
  const weight = typeof skill === "object" ? skill.weight : null;

  const dotClass =
    weight >= 8 ? WEIGHT_DOT.high
    : weight >= 5 ? WEIGHT_DOT.medium
    : WEIGHT_DOT.low;

  return (
    <motion.span
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ delay: index * 0.03, duration: 0.2 }}
      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium ${TYPE_STYLES[type]}`}
    >
      {weight !== null && (
        <span className={`w-1.5 h-1.5 rounded-full ${dotClass}`} />
      )}
      {name}
    </motion.span>
  );
};

export default SkillBadge;
