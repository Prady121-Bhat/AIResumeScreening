/**
 * Strengths, weaknesses, and suggestions panel.
 */
import { motion } from "framer-motion";
import { FiCheckCircle, FiAlertCircle, FiZap } from "react-icons/fi";

const Section = ({ icon: Icon, title, items, iconClass, bgClass }) => {
  if (!items?.length) return null;
  return (
    <div className="mb-5 last:mb-0">
      <div className="flex items-center gap-2 mb-3">
        <Icon className={`text-base ${iconClass}`} />
        <h4 className="text-sm font-semibold text-slate-200">{title}</h4>
      </div>
      <div className="space-y-2">
        {items.map((item, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.06 }}
            className={`text-xs text-slate-300 px-3 py-2.5 rounded-xl leading-relaxed ${bgClass}`}
          >
            {item}
          </motion.div>
        ))}
      </div>
    </div>
  );
};

const InsightsCard = ({ strengths = [], weaknesses = [], suggestions = [] }) => (
  <motion.div
    initial={{ opacity: 0, y: 16 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.4, delay: 0.2 }}
    className="bg-slate-800/60 border border-slate-700/50 rounded-2xl p-5"
  >
    <h3 className="text-white font-semibold mb-5">AI Insights</h3>

    <Section
      icon={FiCheckCircle}
      title="Strengths"
      items={strengths}
      iconClass="text-emerald-400"
      bgClass="bg-emerald-500/10 border border-emerald-500/20"
    />
    <Section
      icon={FiAlertCircle}
      title="Areas for Improvement"
      items={weaknesses}
      iconClass="text-red-400"
      bgClass="bg-red-500/10 border border-red-500/20"
    />
    <Section
      icon={FiZap}
      title="Recommendations"
      items={suggestions}
      iconClass="text-amber-400"
      bgClass="bg-amber-500/10 border border-amber-500/20"
    />
  </motion.div>
);

export default InsightsCard;
