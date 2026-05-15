/**
 * AI Resume Screening — Main Application
 *
 * Layout:
 *   Header (nav + auth)
 *   Upload Panel (left) + Results Dashboard (right)
 *   History Panel (authenticated users)
 */
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  FiFileText, FiDownload, FiLogOut, FiUser,
  FiClock, FiSearch, FiTrash2, FiChevronRight,
} from "react-icons/fi";

import { analyzeResume, downloadReport, getHistory, deleteRecord } from "./services/api";
import { useAuth } from "./context/AuthContext";

import UploadZone from "./components/UploadZone";
import LoadingSpinner from "./components/LoadingSpinner";
import CandidateCard from "./components/CandidateCard";
import ATSScoreCard from "./components/ATSScoreCard";
import PredictionCard from "./components/PredictionCard";
import InsightsCard from "./components/InsightsCard";
import AuthModal from "./components/AuthModal";
import ThemeToggle from "./components/ThemeToggle";
import SkillBadge from "./components/SkillBadge";

// ── Helpers ──────────────────────────────────────────────────────────────────
const scoreColor = (s) =>
  s >= 75 ? "text-emerald-400" : s >= 50 ? "text-amber-400" : "text-red-400";

const scoreBg = (s) =>
  s >= 75 ? "bg-emerald-500/15 border-emerald-500/30"
  : s >= 50 ? "bg-amber-500/15 border-amber-500/30"
  : "bg-red-500/15 border-red-500/30";

// ── Main App ─────────────────────────────────────────────────────────────────
export default function App() {
  const { user, logout } = useAuth();

  // Upload state
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Results state
  const [result, setResult] = useState(null);
  const [reportLoading, setReportLoading] = useState(false);

  // UI state
  const [isDark, setIsDark] = useState(true);
  const [showAuth, setShowAuth] = useState(false);
  const [activeTab, setActiveTab] = useState("analyze"); // "analyze" | "history"

  // History state
  const [history, setHistory] = useState([]);
  const [historySearch, setHistorySearch] = useState("");
  const [historyLoading, setHistoryLoading] = useState(false);

  // Apply theme to body
  useEffect(() => {
    document.body.style.background = isDark ? "#0f172a" : "#f1f5f9";
    document.body.style.color = isDark ? "#f1f5f9" : "#1e293b";
  }, [isDark]);

  // Load history when tab switches
  useEffect(() => {
    if (activeTab === "history" && user) {
      loadHistory();
    }
  }, [activeTab, user]);

  const loadHistory = async (search = "") => {
    setHistoryLoading(true);
    try {
      const res = await getHistory(1, search);
      setHistory(res.data.records || []);
    } catch {
      // silently fail
    } finally {
      setHistoryLoading(false);
    }
  };

  // ── Analyze ────────────────────────────────────────────────────────────────
  const handleAnalyze = async () => {
    if (!file) {
      setError("Please upload a PDF resume first.");
      return;
    }
    setError("");
    setLoading(true);
    setResult(null);

    try {
      const res = await analyzeResume(file, jobDescription);
      setResult(res.data);
    } catch (err) {
      const msg = err.response?.data?.error || "Failed to analyze resume. Please try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  // ── Download PDF ───────────────────────────────────────────────────────────
  const handleDownloadReport = async () => {
    if (!result) return;
    setReportLoading(true);
    try {
      await downloadReport(result);
    } catch {
      setError("Failed to generate PDF report.");
    } finally {
      setReportLoading(false);
    }
  };

  // ── Delete history record ──────────────────────────────────────────────────
  const handleDeleteRecord = async (id) => {
    try {
      await deleteRecord(id);
      setHistory((h) => h.filter((r) => r.id !== id));
    } catch {
      // silently fail
    }
  };

  // ── Theme classes ──────────────────────────────────────────────────────────
  const bg = isDark ? "bg-slate-900" : "bg-slate-100";
  const cardBg = isDark ? "bg-slate-800/60 border-slate-700/50" : "bg-white border-slate-200";
  const textPrimary = isDark ? "text-white" : "text-slate-900";
  const textMuted = isDark ? "text-slate-400" : "text-slate-500";
  const inputBg = isDark
    ? "bg-slate-700/50 border-slate-600/50 text-white placeholder-slate-500"
    : "bg-white border-slate-300 text-slate-900 placeholder-slate-400";

  return (
    <div className={`min-h-screen ${bg} transition-colors duration-300`}>
      <LoadingSpinner visible={loading} />

      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <header className={`sticky top-0 z-40 border-b ${isDark ? "bg-slate-900/90 border-slate-800" : "bg-white/90 border-slate-200"} backdrop-blur-md`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
          {/* Logo */}
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg gradient-border flex items-center justify-center">
              <FiFileText className="text-white text-sm" />
            </div>
            <span className={`font-bold text-base ${textPrimary}`}>
              ResumeAI <span className="text-blue-400 font-normal text-xs ml-1">ATS</span>
            </span>
          </div>

          {/* Nav tabs */}
          <div className={`hidden sm:flex items-center gap-1 p-1 rounded-xl ${isDark ? "bg-slate-800/60" : "bg-slate-100"}`}>
            {["analyze", "history"].map((tab) => (
              <button
                key={tab}
                onClick={() => {
                  if (tab === "history" && !user) { setShowAuth(true); return; }
                  setActiveTab(tab);
                }}
                className={`px-4 py-1.5 rounded-lg text-sm font-medium capitalize transition-all ${
                  activeTab === tab
                    ? "bg-blue-600 text-white shadow-sm"
                    : `${textMuted} hover:${textPrimary}`
                }`}
              >
                {tab === "history" ? "History" : "Analyze"}
              </button>
            ))}
          </div>

          {/* Right actions */}
          <div className="flex items-center gap-2">
            <ThemeToggle isDark={isDark} onToggle={() => setIsDark(!isDark)} />
            {user ? (
              <div className="flex items-center gap-2">
                <div className={`hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-xl ${isDark ? "bg-slate-800/60" : "bg-slate-100"}`}>
                  <FiUser className="text-blue-400 text-xs" />
                  <span className={`text-xs font-medium ${textPrimary}`}>{user.username}</span>
                </div>
                <button
                  onClick={logout}
                  className={`w-9 h-9 rounded-xl ${isDark ? "bg-slate-800/60 hover:bg-slate-700/60" : "bg-slate-100 hover:bg-slate-200"} border ${isDark ? "border-slate-700/40" : "border-slate-200"} flex items-center justify-center transition-colors`}
                  title="Sign out"
                >
                  <FiLogOut className={`text-sm ${textMuted}`} />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setShowAuth(true)}
                className="px-4 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium rounded-xl transition-colors"
              >
                Sign In
              </button>
            )}
          </div>
        </div>
      </header>

      {/* ── Main content ───────────────────────────────────────────────────── */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        <AnimatePresence mode="wait">

          {/* ── ANALYZE TAB ─────────────────────────────────────────────────── */}
          {activeTab === "analyze" && (
            <motion.div
              key="analyze"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.3 }}
            >
              {/* Hero */}
              {!result && (
                <div className="text-center mb-10">
                  <motion.h1
                    initial={{ opacity: 0, y: -12 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`text-3xl sm:text-4xl font-bold ${textPrimary} mb-3`}
                  >
                    AI Resume Screening
                  </motion.h1>
                  <motion.p
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.1 }}
                    className={`${textMuted} text-base max-w-xl mx-auto`}
                  >
                    Upload your resume and get an instant ATS score, role prediction,
                    skill gap analysis, and AI-powered improvement tips.
                  </motion.p>
                </div>
              )}

              <div className={`grid gap-6 ${result ? "lg:grid-cols-5" : "max-w-2xl mx-auto"}`}>

                {/* ── Upload panel ──────────────────────────────────────────── */}
                <div className={result ? "lg:col-span-2" : ""}>
                  <div className={`border rounded-2xl p-5 ${cardBg}`}>
                    <h2 className={`font-semibold ${textPrimary} mb-4 text-sm uppercase tracking-wide`}>
                      Upload Resume
                    </h2>

                    <UploadZone onFileSelect={setFile} file={file} />

                    <div className="mt-4">
                      <label className={`text-xs font-medium ${textMuted} block mb-2`}>
                        Job Description <span className="text-slate-600">(optional — improves prediction)</span>
                      </label>
                      <textarea
                        placeholder="Paste the job description here..."
                        value={jobDescription}
                        onChange={(e) => setJobDescription(e.target.value)}
                        rows={5}
                        className={`w-full rounded-xl border px-4 py-3 text-sm resize-none focus:outline-none focus:border-blue-500/60 transition-all ${inputBg}`}
                      />
                    </div>

                    {error && (
                      <motion.div
                        initial={{ opacity: 0, y: 4 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="mt-3 p-3 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-xs"
                      >
                        {error}
                      </motion.div>
                    )}

                    <motion.button
                      onClick={handleAnalyze}
                      disabled={loading || !file}
                      whileTap={{ scale: 0.97 }}
                      className="mt-4 w-full bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold py-3 rounded-xl text-sm transition-colors flex items-center justify-center gap-2"
                    >
                      <FiFileText className="text-sm" />
                      {loading ? "Analyzing..." : "Analyze Resume"}
                    </motion.button>

                    {result && (
                      <motion.button
                        onClick={handleDownloadReport}
                        disabled={reportLoading}
                        whileTap={{ scale: 0.97 }}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="mt-2 w-full bg-slate-700/60 hover:bg-slate-600/60 border border-slate-600/40 text-slate-200 font-medium py-2.5 rounded-xl text-sm transition-colors flex items-center justify-center gap-2"
                      >
                        <FiDownload className="text-sm" />
                        {reportLoading ? "Generating PDF..." : "Download ATS Report"}
                      </motion.button>
                    )}
                  </div>

                  {/* Quick stats when result is available */}
                  {result && (
                    <motion.div
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.2 }}
                      className={`mt-4 border rounded-2xl p-4 ${cardBg}`}
                    >
                      <h3 className={`text-xs font-semibold ${textMuted} uppercase tracking-wide mb-3`}>
                        Quick Stats
                      </h3>
                      <div className="grid grid-cols-2 gap-3">
                        {[
                          { label: "ATS Score", value: `${result.ats_score}%`, color: scoreColor(result.ats_score) },
                          { label: "Confidence", value: `${result.confidence}%`, color: "text-blue-400" },
                          { label: "Matched", value: result.matched_skills?.length || 0, color: "text-emerald-400" },
                          { label: "Missing", value: result.missing_skills?.length || 0, color: "text-red-400" },
                        ].map(({ label, value, color }) => (
                          <div key={label} className={`p-3 rounded-xl ${isDark ? "bg-slate-700/40" : "bg-slate-50"}`}>
                            <p className={`text-xs ${textMuted}`}>{label}</p>
                            <p className={`text-xl font-bold ${color}`}>{value}</p>
                          </div>
                        ))}
                      </div>
                    </motion.div>
                  )}
                </div>

                {/* ── Results dashboard ──────────────────────────────────────── */}
                {result && (
                  <div className="lg:col-span-3 space-y-5">
                    <CandidateCard data={result} />
                    <PredictionCard
                      predictedRole={result.predicted_role}
                      confidence={result.confidence}
                      roleProbabilities={result.role_probabilities || {}}
                    />
                    <ATSScoreCard
                      atsScore={result.ats_score}
                      matchedSkills={result.matched_skills || []}
                      missingSkills={result.missing_skills || []}
                    />
                    <InsightsCard
                      strengths={result.strengths || []}
                      weaknesses={result.weaknesses || []}
                      suggestions={result.suggestions || []}
                    />

                    {/* Extracted skills from resume */}
                    {result.skills?.length > 0 && (
                      <motion.div
                        initial={{ opacity: 0, y: 16 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 }}
                        className={`border rounded-2xl p-5 ${cardBg}`}
                      >
                        <h3 className={`font-semibold ${textPrimary} mb-4`}>
                          All Skills Detected in Resume
                        </h3>
                        <div className="flex flex-wrap gap-2">
                          {result.skills.map((skill, i) => (
                            <SkillBadge key={i} skill={skill} type="neutral" index={i} />
                          ))}
                        </div>
                      </motion.div>
                    )}

                    {/* Education & Certifications */}
                    {(result.education?.length > 0 || result.certifications?.length > 0) && (
                      <motion.div
                        initial={{ opacity: 0, y: 16 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.35 }}
                        className={`border rounded-2xl p-5 ${cardBg}`}
                      >
                        {result.education?.length > 0 && (
                          <div className="mb-4">
                            <h3 className={`font-semibold ${textPrimary} mb-3`}>Education</h3>
                            <ul className="space-y-1.5">
                              {result.education.map((edu, i) => (
                                <li key={i} className={`text-sm ${textMuted} flex items-start gap-2`}>
                                  <FiChevronRight className="text-blue-400 mt-0.5 flex-shrink-0" />
                                  {edu}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                        {result.certifications?.length > 0 && (
                          <div>
                            <h3 className={`font-semibold ${textPrimary} mb-3`}>Certifications</h3>
                            <ul className="space-y-1.5">
                              {result.certifications.map((cert, i) => (
                                <li key={i} className={`text-sm ${textMuted} flex items-start gap-2`}>
                                  <FiChevronRight className="text-emerald-400 mt-0.5 flex-shrink-0" />
                                  {cert}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </motion.div>
                    )}
                  </div>
                )}
              </div>
            </motion.div>
          )}

          {/* ── HISTORY TAB ─────────────────────────────────────────────────── */}
          {activeTab === "history" && user && (
            <motion.div
              key="history"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.3 }}
            >
              <div className="flex items-center justify-between mb-6">
                <div>
                  <h2 className={`text-xl font-bold ${textPrimary}`}>Resume History</h2>
                  <p className={`text-sm ${textMuted} mt-0.5`}>
                    Your past ATS analyses
                  </p>
                </div>
                {/* Search */}
                <div className="relative">
                  <FiSearch className={`absolute left-3 top-1/2 -translate-y-1/2 text-sm ${textMuted}`} />
                  <input
                    type="text"
                    placeholder="Search..."
                    value={historySearch}
                    onChange={(e) => {
                      setHistorySearch(e.target.value);
                      loadHistory(e.target.value);
                    }}
                    className={`pl-9 pr-4 py-2 rounded-xl border text-sm focus:outline-none focus:border-blue-500/60 transition-all ${inputBg}`}
                  />
                </div>
              </div>

              {historyLoading ? (
                <div className="flex items-center justify-center py-20">
                  <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
                </div>
              ) : history.length === 0 ? (
                <div className={`text-center py-20 border rounded-2xl ${cardBg}`}>
                  <FiClock className={`text-4xl ${textMuted} mx-auto mb-3`} />
                  <p className={`font-medium ${textPrimary}`}>No analyses yet</p>
                  <p className={`text-sm ${textMuted} mt-1`}>
                    Analyze a resume to see it here
                  </p>
                  <button
                    onClick={() => setActiveTab("analyze")}
                    className="mt-4 px-5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium rounded-xl transition-colors"
                  >
                    Analyze Resume
                  </button>
                </div>
              ) : (
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {history.map((record, i) => (
                    <motion.div
                      key={record.id}
                      initial={{ opacity: 0, y: 12 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className={`border rounded-2xl p-4 ${cardBg} group`}
                    >
                      <div className="flex items-start justify-between mb-3">
                        <div className="min-w-0">
                          <p className={`font-semibold text-sm ${textPrimary} truncate`}>
                            {record.candidate_name || "Unknown"}
                          </p>
                          <p className={`text-xs ${textMuted} truncate`}>
                            {record.candidate_email || "—"}
                          </p>
                        </div>
                        <button
                          onClick={() => handleDeleteRecord(record.id)}
                          className={`opacity-0 group-hover:opacity-100 w-7 h-7 rounded-lg ${isDark ? "bg-red-500/10 hover:bg-red-500/20" : "bg-red-50 hover:bg-red-100"} flex items-center justify-center transition-all`}
                        >
                          <FiTrash2 className="text-red-400 text-xs" />
                        </button>
                      </div>

                      <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium mb-3 ${isDark ? "bg-blue-500/15 text-blue-300" : "bg-blue-50 text-blue-700"}`}>
                        {record.predicted_role}
                      </div>

                      <div className={`flex items-center gap-2 p-2.5 rounded-xl ${isDark ? "bg-slate-700/40" : "bg-slate-50"}`}>
                        <div className="flex-1">
                          <p className={`text-xs ${textMuted}`}>ATS Score</p>
                          <p className={`text-lg font-bold ${scoreColor(record.ats_score)}`}>
                            {record.ats_score}%
                          </p>
                        </div>
                        <div className={`w-px h-8 ${isDark ? "bg-slate-600" : "bg-slate-200"}`} />
                        <div className="flex-1">
                          <p className={`text-xs ${textMuted}`}>Confidence</p>
                          <p className="text-lg font-bold text-blue-400">
                            {record.confidence?.toFixed(0)}%
                          </p>
                        </div>
                      </div>

                      <p className={`text-xs ${textMuted} mt-3`}>
                        {new Date(record.created_at).toLocaleDateString("en-IN", {
                          day: "numeric", month: "short", year: "numeric",
                        })}
                      </p>
                    </motion.div>
                  ))}
                </div>
              )}
            </motion.div>
          )}

        </AnimatePresence>
      </main>

      {/* Auth modal */}
      <AuthModal isOpen={showAuth} onClose={() => setShowAuth(false)} />
    </div>
  );
}
