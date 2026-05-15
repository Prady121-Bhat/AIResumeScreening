/**
 * Dark / Light mode toggle button.
 * Props: isDark (bool), onToggle (fn)
 */
import { motion } from "framer-motion";
import { FiSun, FiMoon } from "react-icons/fi";

const ThemeToggle = ({ isDark, onToggle }) => (
  <motion.button
    onClick={onToggle}
    whileTap={{ scale: 0.9 }}
    className="w-9 h-9 rounded-xl bg-slate-700/60 hover:bg-slate-600/60 border border-slate-600/40 flex items-center justify-center transition-colors"
    aria-label="Toggle theme"
  >
    <motion.div
      key={isDark ? "moon" : "sun"}
      initial={{ rotate: -90, opacity: 0 }}
      animate={{ rotate: 0, opacity: 1 }}
      exit={{ rotate: 90, opacity: 0 }}
      transition={{ duration: 0.2 }}
    >
      {isDark ? (
        <FiMoon className="text-slate-300 text-sm" />
      ) : (
        <FiSun className="text-amber-400 text-sm" />
      )}
    </motion.div>
  </motion.button>
);

export default ThemeToggle;
