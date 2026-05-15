/**
 * Login / Register modal.
 * Props: isOpen, onClose
 */
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiX, FiMail, FiLock, FiUser, FiLogIn } from "react-icons/fi";
import { useAuth } from "../context/AuthContext";

const InputField = ({ icon: Icon, type, placeholder, value, onChange }) => (
  <div className="relative">
    <Icon className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm" />
    <input
      type={type}
      placeholder={placeholder}
      value={value}
      onChange={onChange}
      className="w-full bg-slate-700/50 border border-slate-600/50 rounded-xl pl-9 pr-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500/60 focus:bg-slate-700/80 transition-all"
    />
  </div>
);

const AuthModal = ({ isOpen, onClose }) => {
  const { login, register } = useAuth();
  const [mode, setMode] = useState("login"); // "login" | "register"
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (field) => (e) => setForm((f) => ({ ...f, [field]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "login") {
        await login(form.email, form.password);
      } else {
        await register(form.username, form.email, form.password);
      }
      onClose();
    } catch (err) {
      setError(err.response?.data?.error || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4"
          onClick={onClose}
        >
          <motion.div
            initial={{ scale: 0.9, opacity: 0, y: 20 }}
            animate={{ scale: 1, opacity: 1, y: 0 }}
            exit={{ scale: 0.9, opacity: 0, y: 20 }}
            onClick={(e) => e.stopPropagation()}
            className="bg-slate-800 border border-slate-700/60 rounded-2xl p-6 w-full max-w-sm"
          >
            {/* Header */}
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-white font-bold text-lg">
                {mode === "login" ? "Welcome back" : "Create account"}
              </h2>
              <button
                onClick={onClose}
                className="w-8 h-8 rounded-lg bg-slate-700/60 hover:bg-slate-600/60 flex items-center justify-center transition-colors"
              >
                <FiX className="text-slate-400 text-sm" />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-3">
              {mode === "register" && (
                <InputField
                  icon={FiUser}
                  type="text"
                  placeholder="Username"
                  value={form.username}
                  onChange={set("username")}
                />
              )}
              <InputField
                icon={FiMail}
                type="email"
                placeholder="Email address"
                value={form.email}
                onChange={set("email")}
              />
              <InputField
                icon={FiLock}
                type="password"
                placeholder="Password"
                value={form.password}
                onChange={set("password")}
              />

              {error && (
                <p className="text-red-400 text-xs bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
                  {error}
                </p>
              )}

              <motion.button
                type="submit"
                disabled={loading}
                whileTap={{ scale: 0.97 }}
                className="w-full bg-blue-600 hover:bg-blue-500 disabled:opacity-60 text-white font-semibold py-2.5 rounded-xl text-sm transition-colors flex items-center justify-center gap-2 mt-2"
              >
                <FiLogIn className="text-sm" />
                {loading ? "Please wait..." : mode === "login" ? "Sign In" : "Create Account"}
              </motion.button>
            </form>

            <p className="text-center text-xs text-slate-500 mt-4">
              {mode === "login" ? "Don't have an account? " : "Already have an account? "}
              <button
                onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}
                className="text-blue-400 hover:text-blue-300 transition-colors"
              >
                {mode === "login" ? "Sign up" : "Sign in"}
              </button>
            </p>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default AuthModal;
