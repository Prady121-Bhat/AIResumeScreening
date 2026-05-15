/**
 * Candidate information card.
 */
import { motion } from "framer-motion";
import { FiUser, FiMail, FiPhone, FiLinkedin, FiGithub } from "react-icons/fi";

const InfoRow = ({ icon: Icon, label, value }) => {
  if (!value || value === "Not Found") return null;
  return (
    <div className="flex items-center gap-3 py-2.5 border-b border-slate-700/50 last:border-0">
      <div className="w-8 h-8 rounded-lg bg-slate-700/60 flex items-center justify-center flex-shrink-0">
        <Icon className="text-slate-400 text-sm" />
      </div>
      <div className="min-w-0">
        <p className="text-xs text-slate-500">{label}</p>
        <p className="text-sm text-slate-200 truncate">{value}</p>
      </div>
    </div>
  );
};

const CandidateCard = ({ data }) => (
  <motion.div
    initial={{ opacity: 0, y: 16 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.4 }}
    className="bg-slate-800/60 border border-slate-700/50 rounded-2xl p-5"
  >
    <div className="flex items-center gap-3 mb-4">
      <div className="w-10 h-10 rounded-xl gradient-border flex items-center justify-center">
        <FiUser className="text-white text-base" />
      </div>
      <h3 className="text-white font-semibold">Candidate Profile</h3>
    </div>

    <InfoRow icon={FiUser} label="Name" value={data.name} />
    <InfoRow icon={FiMail} label="Email" value={data.email} />
    <InfoRow icon={FiPhone} label="Phone" value={data.phone} />
    {data.linkedin && (
      <InfoRow icon={FiLinkedin} label="LinkedIn" value={data.linkedin} />
    )}
    {data.github && (
      <InfoRow icon={FiGithub} label="GitHub" value={data.github} />
    )}

    {data.resume_summary && (
      <div className="mt-4 p-3 bg-slate-700/30 rounded-xl">
        <p className="text-xs text-slate-500 mb-1">Summary</p>
        <p className="text-xs text-slate-300 leading-relaxed line-clamp-4">
          {data.resume_summary}
        </p>
      </div>
    )}
  </motion.div>
);

export default CandidateCard;
