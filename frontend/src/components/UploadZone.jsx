/**
 * Drag-and-drop file upload zone.
 * Props: onFileSelect(file), file (current file)
 */
import { useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiUploadCloud, FiFile, FiX } from "react-icons/fi";

const UploadZone = ({ onFileSelect, file }) => {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files[0];
    if (dropped && dropped.type === "application/pdf") {
      onFileSelect(dropped);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => setIsDragging(false);

  const handleClick = () => inputRef.current?.click();

  const handleChange = (e) => {
    const selected = e.target.files[0];
    if (selected) onFileSelect(selected);
  };

  const clearFile = (e) => {
    e.stopPropagation();
    onFileSelect(null);
    if (inputRef.current) inputRef.current.value = "";
  };

  return (
    <motion.div
      onClick={handleClick}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      whileHover={{ scale: 1.005 }}
      className={`
        relative cursor-pointer rounded-2xl border-2 border-dashed p-8
        transition-all duration-200 text-center
        ${isDragging
          ? "border-blue-400 bg-blue-500/10"
          : file
          ? "border-emerald-500/50 bg-emerald-500/5"
          : "border-slate-600 bg-slate-800/40 hover:border-slate-500 hover:bg-slate-800/60"
        }
      `}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf"
        onChange={handleChange}
        className="hidden"
      />

      <AnimatePresence mode="wait">
        {file ? (
          <motion.div
            key="file"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="flex flex-col items-center gap-3"
          >
            <div className="w-14 h-14 rounded-2xl bg-emerald-500/20 flex items-center justify-center">
              <FiFile className="text-emerald-400 text-2xl" />
            </div>
            <div>
              <p className="text-emerald-300 font-semibold text-sm">{file.name}</p>
              <p className="text-slate-500 text-xs mt-0.5">
                {(file.size / 1024).toFixed(1)} KB
              </p>
            </div>
            <button
              onClick={clearFile}
              className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-red-400 transition-colors"
            >
              <FiX size={12} /> Remove file
            </button>
          </motion.div>
        ) : (
          <motion.div
            key="empty"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="flex flex-col items-center gap-3"
          >
            <div className={`w-14 h-14 rounded-2xl flex items-center justify-center transition-colors ${
              isDragging ? "bg-blue-500/20" : "bg-slate-700/60"
            }`}>
              <FiUploadCloud className={`text-2xl ${isDragging ? "text-blue-400" : "text-slate-400"}`} />
            </div>
            <div>
              <p className="text-slate-200 font-medium text-sm">
                {isDragging ? "Drop your PDF here" : "Drag & drop your resume"}
              </p>
              <p className="text-slate-500 text-xs mt-1">
                or <span className="text-blue-400 underline">browse files</span> · PDF only · Max 5 MB
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

export default UploadZone;
