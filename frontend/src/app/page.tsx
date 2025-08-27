"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiLayers, FiMessageCircle } from "react-icons/fi";
import JobCard from "@/components/JobCard";
import URLInput from "@/components/URLInput";
import ApplicationAssistant from "@/components/ApplicationAssistant";
import FollowUpSystem from "@/components/FollowUpSystem";
import { buildApiUrl } from "@/config/env";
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

export default function Home() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [currentJobIndex, setCurrentJobIndex] = useState(0);
  const [applicationData, setApplicationData] = useState<any>(null);
  const [showShortlisted, setShowShortlisted] = useState(false);
  const [shortlistedJobs, setShortlistedJobs] = useState<Job[]>([]);
  const [showFollowUp, setShowFollowUp] = useState(false);
  const [pendingFollowUps, setPendingFollowUps] = useState(0);

  // Check for pending follow-up questions on load
  useEffect(() => {
    checkPendingFollowUps();
  }, []);

  const checkPendingFollowUps = async () => {
    try {
      const response = await fetch(buildApiUrl('/follow-up/questions'));
      const data = await response.json();
      setPendingFollowUps(data.questions?.length || 0);
      
      // Auto-show if there are high priority questions
      if (data.questions?.some((q: any) => q.priority === 'high')) {
        setTimeout(() => setShowFollowUp(true), 2000);
      }
    } catch (error) {
      console.error('Error checking follow-ups:', error);
    }
  };

  const handleJobAdded = (newJob: Job) => {
    setJobs(prev => [...prev, newJob]);
    // Check for new follow-ups after adding a job
    setTimeout(checkPendingFollowUps, 1000);
  };

  const handleSwipe = (direction: "left" | "right" | "up") => {
    if (currentJobIndex < jobs.length - 1) {
      setCurrentJobIndex(prev => prev + 1);
    }
  };

  const handleJobAction = async (action: "shortlist" | "dismiss" | "apply") => {
    const currentJob = jobs[currentJobIndex];
    if (!currentJob) return;

    try {
      const response = await fetch(buildApiUrl(`/jobs/${currentJob.id}/action`), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ 
          action,
          feedback: {
            timestamp: new Date().toISOString(),
            confidence: Math.random() * 0.2 + 0.8 // Mock confidence score
          }
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to process action");
      }

      const result = await response.json();

      if (action === "shortlist") {
        setShortlistedJobs(prev => [...prev, currentJob]);
        toast.success("Job shortlisted! ❤️");
      } else if (action === "dismiss") {
        toast.success("Job dismissed 👍");
      } else if (action === "apply") {
        setApplicationData(result);
        toast.success("Application assistant ready! 🚀");
      }

      // Move to next job
      if (currentJobIndex < jobs.length - 1) {
        setCurrentJobIndex(prev => prev + 1);
      }

      // Check for new follow-up questions after action
      setTimeout(checkPendingFollowUps, 500);
      
    } catch (error) {
      console.error("Error processing action:", error);
      toast.error("Failed to process action");
    }
  };

  const currentJob = jobs[currentJobIndex];

  if (jobs.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center space-y-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-4"
          >
            <h1 className="text-6xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
              JobSwipe AI
            </h1>
            <p className="text-xl text-gray-600">
              TikTok for Job Discovery
            </p>
            <p className="text-gray-500 max-w-md mx-auto">
              Paste any job URL from LinkedIn, Indeed, or Handshake. 
              Swipe through jobs like TikTok and find your next opportunity in seconds.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3 }}
            className="bg-white p-8 rounded-3xl shadow-2xl max-w-md mx-auto"
          >
            <div className="text-center space-y-4">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
                <FiLayers size={32} className="text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900">Get Started</h3>
              <p className="text-gray-600 text-sm">
                Click the + button to add your first job
              </p>
            </div>
          </motion.div>
        </div>

        <URLInput onJobAdded={handleJobAdded} />
      </div>
    );
  }

  if (showShortlisted) {
    return (
      <div className="min-h-screen p-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Shortlisted Jobs</h1>
              <p className="text-gray-600">{shortlistedJobs.length} jobs saved</p>
            </div>
            <button
              onClick={() => setShowShortlisted(false)}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            >
              Back to Swiping
            </button>
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {shortlistedJobs.map((job) => (
              <div key={job.id} className="bg-white rounded-2xl p-6 shadow-lg">
                <h3 className="font-semibold text-lg mb-2">{job.title}</h3>
                <p className="text-gray-600 mb-1">{job.company}</p>
                <p className="text-gray-500 text-sm mb-4">{job.location}</p>
                <a
                  href={job.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                >
                  View Original →
                </a>
              </div>
            ))}
          </div>

          {shortlistedJobs.length === 0 && (
            <div className="text-center py-12">
              <p className="text-gray-500">No jobs shortlisted yet</p>
              <button
                onClick={() => setShowShortlisted(false)}
                className="mt-4 px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
              >
                Start Swiping
              </button>
            </div>
          )}
        </div>
      </div>
    );
  }

  if (currentJobIndex >= jobs.length) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center space-y-6">
          <h2 className="text-3xl font-bold text-gray-900">All Done! 🎉</h2>
          <p className="text-gray-600">You've gone through all jobs</p>
          <div className="space-x-4">
            <button
              onClick={() => setShowShortlisted(true)}
              className="px-6 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
            >
              View Shortlisted ({shortlistedJobs.length})
            </button>
            <button
              onClick={() => setCurrentJobIndex(0)}
              className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            >
              Review Jobs Again
            </button>
          </div>
        </div>
        <URLInput onJobAdded={handleJobAdded} />
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="p-4 flex items-center justify-between bg-white shadow-sm">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
          JobSwipe AI
        </h1>
        <div className="flex items-center space-x-4">
          <span className="text-sm text-gray-500">
            {currentJobIndex + 1} of {jobs.length}
          </span>
          
          {/* Follow-up Questions Button */}
          {pendingFollowUps > 0 && (
            <button
              onClick={() => setShowFollowUp(true)}
              className="relative px-3 py-2 bg-blue-100 text-blue-700 rounded-full hover:bg-blue-200 transition-colors flex items-center space-x-2"
            >
              <FiMessageCircle size={16} />
              <span className="text-sm font-medium">{pendingFollowUps} Q&A</span>
              <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-pulse" />
            </button>
          )}
          
          <button
            onClick={() => setShowShortlisted(true)}
            className="px-4 py-2 bg-green-100 text-green-700 rounded-full hover:bg-green-200 transition-colors"
          >
            Shortlisted ({shortlistedJobs.length})
          </button>
        </div>
      </header>

      {/* Job Card */}
      <div className="flex-1 flex items-center justify-center p-4">
        <AnimatePresence mode="wait">
          {currentJob && (
            <JobCard
              key={currentJob.id}
              job={currentJob}
              onSwipe={handleSwipe}
              onAction={handleJobAction}
            />
          )}
        </AnimatePresence>
      </div>

      {/* Add Job Button */}
      <URLInput onJobAdded={handleJobAdded} />

      {/* Application Assistant */}
      <ApplicationAssistant
        applicationData={applicationData}
        onClose={() => setApplicationData(null)}
      />

      {/* Enhanced Follow-up System */}
      <FollowUpSystem
        isVisible={showFollowUp}
        onClose={() => {
          setShowFollowUp(false);
          checkPendingFollowUps(); // Refresh count after closing
        }}
      />
    </div>
  );
}
