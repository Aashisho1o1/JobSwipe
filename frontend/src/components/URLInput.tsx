"use client";

import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiPlus, FiLink, FiLoader, FiX, FiCheck } from "react-icons/fi";
import toast from "react-hot-toast";

interface Job {
  id: string;
  title: string;
  company: string;
  location: string;
  url: string;
  responsibilities: string[];
  qualifications: string[];
  full_description: string;
  salary?: string;
  job_type?: string;
  ai_confidence_score?: number;
}

interface URLInputProps {
  onJobAdded: (job: Job) => void;
}

const SUPPORTED_PLATFORMS = [
  { name: "LinkedIn", pattern: /linkedin\.com\/jobs/, example: "https://linkedin.com/jobs/view/..." },
  { name: "Indeed", pattern: /indeed\.com\/viewjob/, example: "https://indeed.com/viewjob?jk=..." },
  { name: "Handshake", pattern: /handshake\.com/, example: "https://handshake.com/..." },
  { name: "AngelList", pattern: /angel\.co|wellfound\.com/, example: "https://wellfound.com/..." },
  { name: "Glassdoor", pattern: /glassdoor\.com/, example: "https://glassdoor.com/..." },
];

export default function URLInput({ onJobAdded }: URLInputProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [url, setUrl] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isValidUrl, setIsValidUrl] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const validateUrl = (input: string) => {
    try {
      const urlObj = new URL(input);
      const isSupported = SUPPORTED_PLATFORMS.some(platform => 
        platform.pattern.test(input)
      );
      return isSupported && (urlObj.protocol === 'http:' || urlObj.protocol === 'https:');
    } catch {
      return false;
    }
  };

  const handleUrlChange = (input: string) => {
    setUrl(input);
    setIsValidUrl(validateUrl(input));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!isValidUrl) {
      toast.error("Please enter a valid job URL from supported platforms");
      return;
    }

    setIsLoading(true);
    
    try {
      const response = await fetch("http://localhost:8000/scrape", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Unknown error" }));
        throw new Error(errorData.detail || `HTTP ${response.status}`);
      }

      const jobData = await response.json();
      
      // Validate the response
      if (!jobData.id || !jobData.title || !jobData.company) {
        throw new Error("Invalid job data received");
      }

      onJobAdded(jobData);
      setUrl("");
      setIsValidUrl(false);
      setIsOpen(false);
      
      toast.success(`Added ${jobData.title} at ${jobData.company}! 🎉`);
      
    } catch (error) {
      console.error("Error scraping job:", error);
      const errorMessage = error instanceof Error ? error.message : "Failed to fetch job";
      
      if (errorMessage.includes("CORS") || errorMessage.includes("fetch")) {
        toast.error("Network error. Make sure the backend is running on port 8000");
      } else if (errorMessage.includes("Invalid job data")) {
        toast.error("Unable to extract job information from this URL");
      } else {
        toast.error(`Error: ${errorMessage}`);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleOpen = () => {
    setIsOpen(true);
    setTimeout(() => inputRef.current?.focus(), 100);
  };

  const handleClose = () => {
    setIsOpen(false);
    setUrl("");
    setIsValidUrl(false);
  };

  const getSupportedPlatform = (input: string) => {
    return SUPPORTED_PLATFORMS.find(platform => platform.pattern.test(input));
  };

  const supportedPlatform = getSupportedPlatform(url);

  return (
    <>
      {/* Floating Add Button */}
      <motion.button
        onClick={handleOpen}
        className="fixed bottom-6 right-6 w-14 h-14 bg-blue-600 hover:bg-blue-700 text-white rounded-full shadow-lg flex items-center justify-center z-50 transition-colors"
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
      >
        <FiPlus size={24} />
      </motion.button>

      {/* Modal Overlay */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={handleClose}
            className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              className="bg-white rounded-2xl p-6 w-full max-w-md shadow-2xl"
            >
              {/* Header */}
              <div className="flex items-center justify-between mb-6">
                <div>
                  <h3 className="text-xl font-bold text-gray-900">Add Job URL</h3>
                  <p className="text-gray-600 text-sm">
                    Paste a job URL from supported platforms
                  </p>
                </div>
                <button
                  onClick={handleClose}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  <FiX size={20} className="text-gray-500" />
                </button>
              </div>

              {/* Form */}
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="relative">
                  <div className="absolute left-3 top-1/2 transform -translate-y-1/2">
                    <FiLink className={`${isValidUrl ? 'text-green-500' : 'text-gray-400'} transition-colors`} size={18} />
                  </div>
                  <input
                    ref={inputRef}
                    type="url"
                    value={url}
                    onChange={(e) => handleUrlChange(e.target.value)}
                    placeholder="https://linkedin.com/jobs/view/..."
                    className={`w-full pl-10 pr-4 py-3 border rounded-xl focus:outline-none focus:ring-2 transition-all ${
                      isValidUrl
                        ? 'border-green-300 focus:ring-green-500 bg-green-50'
                        : url && !isValidUrl
                        ? 'border-red-300 focus:ring-red-500 bg-red-50'
                        : 'border-gray-300 focus:ring-blue-500'
                    }`}
                    disabled={isLoading}
                  />
                  {isValidUrl && (
                    <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                      <FiCheck className="text-green-500" size={18} />
                    </div>
                  )}
                </div>

                {/* Platform Detection */}
                {supportedPlatform && (
                  <div className="flex items-center space-x-2 text-sm text-green-700 bg-green-50 p-2 rounded-lg">
                    <FiCheck size={14} />
                    <span>Detected: {supportedPlatform.name}</span>
                  </div>
                )}

                {/* URL Validation Error */}
                {url && !isValidUrl && (
                  <div className="text-sm text-red-600">
                    Please enter a valid URL from supported platforms
                  </div>
                )}

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={!isValidUrl || isLoading}
                  className={`w-full py-3 rounded-xl font-medium transition-all flex items-center justify-center space-x-2 ${
                    isValidUrl && !isLoading
                      ? 'bg-blue-600 hover:bg-blue-700 text-white'
                      : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                  }`}
                >
                  {isLoading ? (
                    <>
                      <FiLoader className="animate-spin" size={18} />
                      <span>Analyzing Job...</span>
                    </>
                  ) : (
                    <>
                      <FiPlus size={18} />
                      <span>Add Job</span>
                    </>
                  )}
                </button>
              </form>

              {/* Supported Platforms */}
              <div className="mt-6 pt-4 border-t border-gray-200">
                <h4 className="text-sm font-medium text-gray-900 mb-3">Supported Platforms</h4>
                <div className="grid grid-cols-2 gap-2">
                  {SUPPORTED_PLATFORMS.map((platform, index) => (
                    <div
                      key={index}
                      className="text-xs text-gray-600 bg-gray-50 px-2 py-1 rounded-lg"
                    >
                      {platform.name}
                    </div>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  More platforms coming soon! Copy and paste the full job URL.
                </p>
              </div>

              {/* Loading Progress */}
              {isLoading && (
                <div className="mt-4">
                  <div className="bg-gray-200 rounded-full h-2 overflow-hidden">
                    <motion.div
                      className="bg-blue-600 h-full"
                      initial={{ width: 0 }}
                      animate={{ width: "100%" }}
                      transition={{ duration: 3, ease: "linear" }}
                    />
                  </div>
                  <p className="text-xs text-gray-500 mt-2 text-center">
                    Extracting job details with AI...
                  </p>
                </div>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
