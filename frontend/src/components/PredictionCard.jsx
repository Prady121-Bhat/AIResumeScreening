/**
 * Role prediction card with confidence meter and probability chart.
 */
import { motion } from "framer-motion";
import { FiBriefcase } from "react-icons/fi";
import ConfidenceMeter from "./ConfidenceMeter";
import RoleChart from "./RoleChart";

const ROLE_ICONS = {
  "Frontend Developer": "🎨",
  "Backend Developer": "⚙️",
  "Full Stack Developer": "🔧",
  "QA Engineer": "🧪",
  "AI Engineer": "🤖",
  "DevOps Engineer": "🚀",
  "Cyber Security": "🔒",
  "Blockchain Developer": "⛓️",
  "Mobile App Developer": "📱",
  "Data Analyst": "📊",
};

const PredictionCard = ({ predictedRole, confidence, roleProbabilities = {} }) => (
  <motion.div
    initial={{ opacity: 0, y: 16 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.4, delay: 0.15 }}
    className="bg-slate-800/60 border border-slate-700/50 rounded-2xl p-5"
  >
    <div className="flex items-center gap-3 mb-5">
      <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
        <FiBriefcase className="text-blue-400 text-base" />
      </div>
      <h3 className="text-white font-semibold">Role Prediction</h3>
    </div>

    {/* Predicted role */}
    <div className="text-center mb-5 p-4 bg-slate-700/30 rounded-xl">
      <div className="text-3xl mb-2">
        {ROLE_ICONS[predictedRole] || "💼"}
      </div>
      <h2 className="text-xl font-bold text-white">{predictedRole}</h2>
      <p className="text-xs text-slate-400 mt-1">Best matched role</p>
    </div>

    {/* Confidence meter */}
    <div className="flex justify-center mb-5">
      <ConfidenceMeter confidence={confidence} />
    </div>

    {/* Role probability chart */}
    {Object.keys(roleProbabilities).length > 0 && (
      <div>
        <p className="text-xs text-slate-500 mb-3 font-medium uppercase tracking-wide">
          All Role Probabilities
        </p>
        <RoleChart probabilities={roleProbabilities} />
      </div>
    )}
  </motion.div>
);

export default PredictionCard;
