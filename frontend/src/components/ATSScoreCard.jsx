/**
 * ATS Score card with ring, progress bar, and skill breakdown.
 */
import { motion } from "framer-motion";
import SkillBadge from "./SkillBadge";
import ProgressBar from "./ProgressBar";

const ATSScoreCard = ({ atsScore, matchedSkills = [], missingSkills = [] }) => {
  const scoreColor =
    atsScore >= 75 ? "text-emerald-400"
    : atsScore >= 50 ? "text-amber-400"
    : "text-red-400";

  const barColor =
    atsScore >= 75 ? "green" : atsScore >= 50 ? "yellow" : "red";

  const total = matchedSkills.length + missingSkills.length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.1 }}
      className="bg-slate-800/60 border border-slate-700/50 rounded-2xl p-5"
    >
      {/* Score header */}
      <div className="flex items-center justify-between mb-5">
        <div>
          <h3 className="text-white font-semibold">ATS Score</h3>
          <p className="text-xs text-slate-500 mt-0.5">
            {matchedSkills.length} / {total} skills matched
          </p>
        </div>
        <div className="text-right">
          <span className={`text-4xl font-bold ${scoreColor}`}>{atsScore}%</span>
        </div>
      </div>

      <ProgressBar value={atsScore} color={barColor} showValue={false} />

      {/* Matched skills */}
      {matchedSkills.length > 0 && (
        <div className="mt-5">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-2 h-2 rounded-full bg-emerald-400" />
            <h4 className="text-sm font-medium text-slate-300">
              Matched Skills ({matchedSkills.length})
            </h4>
          </div>
          <div className="flex flex-wrap gap-2">
            {matchedSkills.map((skill, i) => (
              <SkillBadge key={i} skill={skill} type="matched" index={i} />
            ))}
          </div>
        </div>
      )}

      {/* Missing skills */}
      {missingSkills.length > 0 && (
        <div className="mt-5">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-2 h-2 rounded-full bg-red-400" />
            <h4 className="text-sm font-medium text-slate-300">
              Missing Skills ({missingSkills.length})
            </h4>
          </div>
          <div className="flex flex-wrap gap-2">
            {missingSkills.map((skill, i) => (
              <SkillBadge key={i} skill={skill} type="missing" index={i} />
            ))}
          </div>
        </div>
      )}
    </motion.div>
  );
};

export default ATSScoreCard;
