"use client";

import { useState } from "react";
import { motion, PanInfo } from "framer-motion";
import { 
  FiMapPin, 
  FiDollarSign, 
  FiClock, 
  FiHeart, 
  FiX, 
  FiSend,
  FiExternalLink,
  FiStar,
  FiTrendingUp
} from "react-icons/fi";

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

interface JobCardProps {
  job: Job;
  onSwipe: (direction: "left" | "right" | "up") => void;
  onAction: (action: "shortlist" | "dismiss" | "apply") => void;
}

export default function JobCard({ job, onSwipe, onAction }: JobCardProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [showFullDescription, setShowFullDescription] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });

  const handleDragStart = () => {
    setIsDragging(true);
  };

  const handleDragEnd = (event: any, info: PanInfo) => {
    setIsDragging(false);
    const { offset, velocity } = info;
    const swipeThreshold = 100;
    const velocityThreshold = 500;

    if (
      Math.abs(offset.x) > swipeThreshold ||
      Math.abs(velocity.x) > velocityThreshold
    ) {
      if (offset.x > 0) {
        onAction("shortlist");
        onSwipe("right");
      } else {
        onAction("dismiss");
        onSwipe("left");
      }
    } else if (
      offset.y < -swipeThreshold ||
      velocity.y < -velocityThreshold
    ) {
      onAction("apply");
      onSwipe("up");
    }
  };

  const handleDrag = (event: any, info: PanInfo) => {
    setDragOffset(info.offset);
  };

  const getSwipeDirection = () => {
    const threshold = 50;
    if (Math.abs(dragOffset.x) > threshold) {
      return dragOffset.x > 0 ? "right" : "left";
    }
    if (dragOffset.y < -threshold) {
      return "up";
    }
    return null;
  };

  const getSwipeColor = () => {
    const direction = getSwipeDirection();
    switch (direction) {
      case "right":
        return "rgba(34, 197, 94, 0.1)"; // Green for shortlist
      case "left":
        return "rgba(239, 68, 68, 0.1)"; // Red for dismiss
      case "up":
        return "rgba(59, 130, 246, 0.1)"; // Blue for apply
      default:
        return "transparent";
    }
  };

  const getSwipeIcon = () => {
    const direction = getSwipeDirection();
    switch (direction) {
      case "right":
        return <FiHeart className="text-green-500" size={48} />;
      case "left":
        return <FiX className="text-red-500" size={48} />;
      case "up":
        return <FiSend className="text-blue-500" size={48} />;
      default:
        return null;
    }
  };

  const getConfidenceColor = (score?: number) => {
    if (!score) return "text-gray-400";
    if (score >= 0.8) return "text-green-500";
    if (score >= 0.6) return "text-yellow-500";
    return "text-red-500";
  };

  const formatSalary = (salary?: string) => {
    if (!salary) return "Not specified";
    return salary;
  };

  return (
    <motion.div
      className="relative w-full max-w-sm mx-auto h-[600px] select-none"
      drag
      dragConstraints={{ left: 0, right: 0, top: 0, bottom: 0 }}
      dragElastic={0.2}
      onDragStart={handleDragStart}
      onDrag={handleDrag}
      onDragEnd={handleDragEnd}
      whileDrag={{ scale: 1.05, rotate: dragOffset.x * 0.1 }}
      animate={{
        rotate: isDragging ? dragOffset.x * 0.1 : 0,
        scale: isDragging ? 1.05 : 1,
      }}
      style={{
        backgroundColor: getSwipeColor(),
      }}
      className="bg-white rounded-3xl shadow-2xl overflow-hidden border border-gray-100"
    >
      {/* Swipe Direction Indicator */}
      {isDragging && getSwipeIcon() && (
        <motion.div
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          className="absolute inset-0 flex items-center justify-center z-10 pointer-events-none"
        >
          {getSwipeIcon()}
        </motion.div>
      )}

      {/* Card Content */}
      <div className="p-6 h-full flex flex-col">
        {/* Header */}
        <div className="flex-shrink-0">
          <div className="flex items-start justify-between mb-4">
            <div className="flex-1">
              <h2 className="text-xl font-bold text-gray-900 leading-tight mb-2">
                {job.title}
              </h2>
              <p className="text-lg font-medium text-gray-700 mb-1">
                {job.company}
              </p>
              <div className="flex items-center text-gray-500 text-sm space-x-4">
                <div className="flex items-center space-x-1">
                  <FiMapPin size={14} />
                  <span>{job.location}</span>
                </div>
                {job.job_type && (
                  <div className="flex items-center space-x-1">
                    <FiClock size={14} />
                    <span>{job.job_type}</span>
                  </div>
                )}
              </div>
            </div>
            
            {/* AI Confidence Score */}
            {job.ai_confidence_score && (
              <div className="flex items-center space-x-1 ml-4">
                <FiTrendingUp size={14} className={getConfidenceColor(job.ai_confidence_score)} />
                <span className={`text-sm font-medium ${getConfidenceColor(job.ai_confidence_score)}`}>
                  {Math.round(job.ai_confidence_score * 100)}%
                </span>
              </div>
            )}
          </div>

          {/* Salary */}
          {job.salary && (
            <div className="flex items-center space-x-2 mb-4 p-3 bg-green-50 rounded-xl">
              <FiDollarSign className="text-green-600" size={18} />
              <span className="text-green-700 font-medium">
                {formatSalary(job.salary)}
              </span>
            </div>
          )}
        </div>

        {/* Scrollable Content */}
        <div className="flex-1 overflow-y-auto space-y-4">
          {/* Responsibilities */}
          {job.responsibilities && job.responsibilities.length > 0 && (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Key Responsibilities</h3>
              <ul className="space-y-1">
                {job.responsibilities.slice(0, 3).map((responsibility, index) => (
                  <li key={index} className="text-sm text-gray-700 flex items-start">
                    <span className="text-blue-500 mr-2 mt-1">•</span>
                    <span>{responsibility}</span>
                  </li>
                ))}
                {job.responsibilities.length > 3 && (
                  <li className="text-sm text-gray-500 italic">
                    +{job.responsibilities.length - 3} more...
                  </li>
                )}
              </ul>
            </div>
          )}

          {/* Qualifications */}
          {job.qualifications && job.qualifications.length > 0 && (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Requirements</h3>
              <ul className="space-y-1">
                {job.qualifications.slice(0, 3).map((qualification, index) => (
                  <li key={index} className="text-sm text-gray-700 flex items-start">
                    <span className="text-purple-500 mr-2 mt-1">•</span>
                    <span>{qualification}</span>
                  </li>
                ))}
                {job.qualifications.length > 3 && (
                  <li className="text-sm text-gray-500 italic">
                    +{job.qualifications.length - 3} more...
                  </li>
                )}
              </ul>
            </div>
          )}

          {/* Full Description (Optional) */}
          {job.full_description && (
            <div>
              <button
                onClick={() => setShowFullDescription(!showFullDescription)}
                className="text-blue-600 hover:text-blue-700 text-sm font-medium mb-2"
              >
                {showFullDescription ? "Hide" : "Show"} Full Description
              </button>
              {showFullDescription && (
                <div className="text-sm text-gray-700 leading-relaxed">
                  {job.full_description.length > 500
                    ? `${job.full_description.substring(0, 500)}...`
                    : job.full_description}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex-shrink-0 mt-6">
          <div className="flex items-center justify-between space-x-3">
            <button
              onClick={() => onAction("dismiss")}
              className="flex-1 bg-red-100 hover:bg-red-200 text-red-700 py-3 rounded-xl font-medium transition-colors flex items-center justify-center space-x-2"
            >
              <FiX size={18} />
              <span>Pass</span>
            </button>
            
            <button
              onClick={() => onAction("shortlist")}
              className="flex-1 bg-green-100 hover:bg-green-200 text-green-700 py-3 rounded-xl font-medium transition-colors flex items-center justify-center space-x-2"
            >
              <FiHeart size={18} />
              <span>Like</span>
            </button>
            
            <button
              onClick={() => onAction("apply")}
              className="flex-1 bg-blue-500 hover:bg-blue-600 text-white py-3 rounded-xl font-medium transition-colors flex items-center justify-center space-x-2"
            >
              <FiSend size={18} />
              <span>Apply</span>
            </button>
          </div>

          {/* View Original Link */}
          <a
            href={job.url}
            target="_blank"
            rel="noopener noreferrer"
            className="block text-center text-blue-600 hover:text-blue-700 text-sm font-medium mt-3 flex items-center justify-center space-x-1"
          >
            <FiExternalLink size={14} />
            <span>View Original Job</span>
          </a>
        </div>
      </div>

      {/* Swipe Instructions */}
      <div className="absolute bottom-2 left-1/2 transform -translate-x-1/2 text-xs text-gray-400 text-center">
        <p>Swipe ← Pass • Swipe → Like • Swipe ↑ Apply</p>
      </div>
    </motion.div>
  );
}
