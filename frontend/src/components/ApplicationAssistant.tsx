"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  FiX, 
  FiDownload, 
  FiEdit3, 
  FiCheck, 
  FiLoader,
  FiMail,
  FiFileText,
  FiUser,
  FiSend,
  FiCopy,
  FiExternalLink
} from "react-icons/fi";
import toast from "react-hot-toast";

interface ApplicationAssistantProps {
  applicationData: any;
  onClose: () => void;
}

interface ApplicationMaterials {
  cover_letter: string;
  resume_suggestions: string[];
  interview_questions: string[];
  follow_up_template: string;
  application_checklist: string[];
}

export default function ApplicationAssistant({ applicationData, onClose }: ApplicationAssistantProps) {
  const [activeTab, setActiveTab] = useState<'cover_letter' | 'resume' | 'interview' | 'follow_up'>('cover_letter');
  const [materials, setMaterials] = useState<ApplicationMaterials | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [customPrompt, setCustomPrompt] = useState("");
  const [isRegenerating, setIsRegenerating] = useState(false);

  useEffect(() => {
    if (applicationData) {
      fetchApplicationMaterials();
    }
  }, [applicationData]);

  const fetchApplicationMaterials = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/jobs/${applicationData.job_id}/application-materials`);
      if (!response.ok) {
        throw new Error("Failed to fetch application materials");
      }
      const data = await response.json();
      setMaterials(data);
    } catch (error) {
      console.error("Error fetching materials:", error);
      toast.error("Failed to load application materials");
    } finally {
      setIsLoading(false);
    }
  };

  const regenerateContent = async (type: string) => {
    setIsRegenerating(true);
    try {
      const response = await fetch(`http://localhost:8000/jobs/${applicationData.job_id}/regenerate-content`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          content_type: type,
          custom_prompt: customPrompt || undefined,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to regenerate content");
      }

      const data = await response.json();
      setMaterials(prev => prev ? { ...prev, [type]: data.content } : null);
      toast.success("Content regenerated!");
      setCustomPrompt("");
    } catch (error) {
      console.error("Error regenerating content:", error);
      toast.error("Failed to regenerate content");
    } finally {
      setIsRegenerating(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    toast.success("Copied to clipboard!");
  };

  const downloadContent = (content: string, filename: string) => {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast.success("Download started!");
  };

  const sendEmail = (subject: string, body: string) => {
    const emailUrl = `mailto:?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    window.open(emailUrl);
  };

  const tabs = [
    { id: 'cover_letter', label: 'Cover Letter', icon: FiMail },
    { id: 'resume', label: 'Resume Tips', icon: FiFileText },
    { id: 'interview', label: 'Interview Prep', icon: FiUser },
    { id: 'follow_up', label: 'Follow Up', icon: FiSend },
  ] as const;

  if (!applicationData) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
        onClick={onClose}
      >
        <motion.div
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.9, opacity: 0 }}
          onClick={(e) => e.stopPropagation()}
          className="bg-white rounded-2xl w-full max-w-4xl max-h-[90vh] overflow-hidden shadow-2xl"
        >
          {/* Header */}
          <div className="flex items-center justify-between p-6 border-b border-gray-200">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">Application Assistant</h2>
              <p className="text-gray-600">
                {applicationData.job_title} at {applicationData.company}
              </p>
            </div>
            <button
              onClick={onClose}
              className="p-2 hover:bg-gray-100 rounded-full transition-colors"
            >
              <FiX size={24} className="text-gray-500" />
            </button>
          </div>

          {/* Tabs */}
          <div className="flex border-b border-gray-200 px-6">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 px-4 py-3 font-medium text-sm border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <tab.icon size={16} />
                <span>{tab.label}</span>
              </button>
            ))}
          </div>

          {/* Content */}
          <div className="flex-1 overflow-y-auto p-6" style={{ maxHeight: 'calc(90vh - 200px)' }}>
            {isLoading ? (
              <div className="flex items-center justify-center py-12">
                <div className="text-center">
                  <FiLoader className="animate-spin mx-auto mb-4" size={32} />
                  <p className="text-gray-600">Generating application materials...</p>
                </div>
              </div>
            ) : materials ? (
              <div className="space-y-6">
                {/* Custom Prompt Input */}
                <div className="bg-blue-50 p-4 rounded-xl">
                  <label className="block text-sm font-medium text-blue-900 mb-2">
                    Customize Content (Optional)
                  </label>
                  <div className="flex space-x-2">
                    <input
                      type="text"
                      value={customPrompt}
                      onChange={(e) => setCustomPrompt(e.target.value)}
                      placeholder="e.g., 'Focus on my Python experience' or 'Make it more formal'"
                      className="flex-1 px-3 py-2 border border-blue-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <button
                      onClick={() => regenerateContent(activeTab)}
                      disabled={isRegenerating}
                      className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center space-x-2"
                    >
                      {isRegenerating ? (
                        <FiLoader className="animate-spin" size={16} />
                      ) : (
                        <FiEdit3 size={16} />
                      )}
                      <span>Regenerate</span>
                    </button>
                  </div>
                </div>

                {/* Cover Letter Tab */}
                {activeTab === 'cover_letter' && (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-lg font-semibold text-gray-900">Personalized Cover Letter</h3>
                      <div className="flex space-x-2">
                        <button
                          onClick={() => copyToClipboard(materials.cover_letter)}
                          className="px-3 py-1 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm flex items-center space-x-1"
                        >
                          <FiCopy size={14} />
                          <span>Copy</span>
                        </button>
                        <button
                          onClick={() => downloadContent(materials.cover_letter, `cover_letter_${applicationData.company}.txt`)}
                          className="px-3 py-1 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm flex items-center space-x-1"
                        >
                          <FiDownload size={14} />
                          <span>Download</span>
                        </button>
                        <button
                          onClick={() => sendEmail(`Application for ${applicationData.job_title}`, materials.cover_letter)}
                          className="px-3 py-1 bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-lg text-sm flex items-center space-x-1"
                        >
                          <FiMail size={14} />
                          <span>Email</span>
                        </button>
                      </div>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-xl whitespace-pre-wrap text-sm leading-relaxed">
                      {materials.cover_letter}
                    </div>
                  </div>
                )}

                {/* Resume Tips Tab */}
                {activeTab === 'resume' && (
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold text-gray-900">Resume Optimization Tips</h3>
                    <div className="space-y-3">
                      {materials.resume_suggestions.map((suggestion, index) => (
                        <div key={index} className="flex items-start space-x-3 p-3 bg-green-50 rounded-lg">
                          <FiCheck className="text-green-600 mt-1 flex-shrink-0" size={16} />
                          <p className="text-green-800 text-sm">{suggestion}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Interview Prep Tab */}
                {activeTab === 'interview' && (
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold text-gray-900">Interview Questions & Prep</h3>
                    <div className="space-y-4">
                      {materials.interview_questions.map((question, index) => (
                        <div key={index} className="p-4 bg-purple-50 rounded-lg">
                          <p className="font-medium text-purple-900 mb-2">Q{index + 1}: {question}</p>
                          <div className="text-sm text-purple-700">
                            <p className="italic">💡 Tip: Prepare a STAR (Situation, Task, Action, Result) response for this question.</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Follow Up Tab */}
                {activeTab === 'follow_up' && (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-lg font-semibold text-gray-900">Follow-up Email Template</h3>
                      <div className="flex space-x-2">
                        <button
                          onClick={() => copyToClipboard(materials.follow_up_template)}
                          className="px-3 py-1 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm flex items-center space-x-1"
                        >
                          <FiCopy size={14} />
                          <span>Copy</span>
                        </button>
                        <button
                          onClick={() => sendEmail(`Following up on ${applicationData.job_title} application`, materials.follow_up_template)}
                          className="px-3 py-1 bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-lg text-sm flex items-center space-x-1"
                        >
                          <FiMail size={14} />
                          <span>Send</span>
                        </button>
                      </div>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-xl whitespace-pre-wrap text-sm leading-relaxed">
                      {materials.follow_up_template}
                    </div>

                    {/* Application Checklist */}
                    <div className="mt-6">
                      <h4 className="font-semibold text-gray-900 mb-3">Application Checklist</h4>
                      <div className="space-y-2">
                        {materials.application_checklist.map((item, index) => (
                          <div key={index} className="flex items-center space-x-3">
                            <input
                              type="checkbox"
                              className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                            />
                            <span className="text-sm text-gray-700">{item}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-gray-600">No application materials available</p>
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="flex items-center justify-between p-6 border-t border-gray-200 bg-gray-50">
            <div className="text-sm text-gray-600">
              <p>💡 Generated content is AI-assisted. Review and customize before sending.</p>
            </div>
            <div className="flex space-x-3">
              <a
                href={applicationData.original_url}
                target="_blank"
                rel="noopener noreferrer"
                className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm flex items-center space-x-2"
              >
                <FiExternalLink size={14} />
                <span>View Original Job</span>
              </a>
              <button
                onClick={onClose}
                className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium"
              >
                Done
              </button>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}
