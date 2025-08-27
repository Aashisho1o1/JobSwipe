"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  FiMessageCircle, 
  FiX, 
  FiSend, 
  FiThumbsUp, 
  FiThumbsDown,
  FiStar,
  FiRefreshCw,
  FiUser,
  FiCpu,
  FiTrendingUp,
  FiClock,
  FiFlag
} from "react-icons/fi";
import toast from "react-hot-toast";

interface FollowUpQuestion {
  id: string;
  question: string;
  context: string;
  priority: 'high' | 'medium' | 'low';
  category: string;
  timestamp: string;
  is_answered: boolean;
  user_response?: string;
  ai_follow_up?: string;
  confidence_score?: number;
}

interface FollowUpSystemProps {
  isVisible: boolean;
  onClose: () => void;
}

export default function FollowUpSystem({ isVisible, onClose }: FollowUpSystemProps) {
  const [questions, setQuestions] = useState<FollowUpQuestion[]>([]);
  const [activeQuestion, setActiveQuestion] = useState<FollowUpQuestion | null>(null);
  const [userResponse, setUserResponse] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [viewMode, setViewMode] = useState<'unanswered' | 'all' | 'answered'>('unanswered');

  useEffect(() => {
    if (isVisible) {
      fetchQuestions();
    }
  }, [isVisible]);

  const fetchQuestions = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/follow-up/questions');
      if (!response.ok) {
        throw new Error('Failed to fetch questions');
      }
      const data = await response.json();
      setQuestions(data.questions || []);
      
      // Auto-select first unanswered high priority question
      const highPriorityUnanswered = data.questions?.find(
        (q: FollowUpQuestion) => !q.is_answered && q.priority === 'high'
      );
      if (highPriorityUnanswered) {
        setActiveQuestion(highPriorityUnanswered);
      }
    } catch (error) {
      console.error('Error fetching questions:', error);
      toast.error('Failed to load follow-up questions');
    } finally {
      setIsLoading(false);
    }
  };

  const submitResponse = async () => {
    if (!activeQuestion || !userResponse.trim()) return;

    setIsSubmitting(true);
    try {
      const response = await fetch(`http://localhost:8000/follow-up/questions/${activeQuestion.id}/respond`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          response: userResponse.trim(),
          feedback: {
            timestamp: new Date().toISOString(),
            source: 'follow_up_system'
          }
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to submit response');
      }

      const data = await response.json();
      
      // Update the question with the response and AI follow-up
      setQuestions(prev => prev.map(q => 
        q.id === activeQuestion.id 
          ? { 
              ...q, 
              is_answered: true, 
              user_response: userResponse.trim(),
              ai_follow_up: data.ai_follow_up 
            }
          : q
      ));

      toast.success('Response submitted! 🎉');
      setUserResponse("");
      
      // Move to next unanswered question
      const nextQuestion = questions.find(q => 
        q.id !== activeQuestion.id && !q.is_answered
      );
      setActiveQuestion(nextQuestion || null);

    } catch (error) {
      console.error('Error submitting response:', error);
      toast.error('Failed to submit response');
    } finally {
      setIsSubmitting(false);
    }
  };

  const provideFeedback = async (questionId: string, helpful: boolean) => {
    try {
      await fetch(`http://localhost:8000/follow-up/questions/${questionId}/feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          helpful,
          timestamp: new Date().toISOString()
        }),
      });

      toast.success(helpful ? 'Thanks for the feedback! 👍' : 'Feedback noted, we\'ll improve! 👎');
    } catch (error) {
      console.error('Error submitting feedback:', error);
    }
  };

  const generateNewQuestions = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/follow-up/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          force_generation: true,
          context: 'user_requested'
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate questions');
      }

      await fetchQuestions(); // Refresh the list
      toast.success('New questions generated! 🔄');
    } catch (error) {
      console.error('Error generating questions:', error);
      toast.error('Failed to generate new questions');
    } finally {
      setIsLoading(false);
    }
  };

  const filteredQuestions = questions.filter(q => {
    switch (viewMode) {
      case 'unanswered':
        return !q.is_answered;
      case 'answered':
        return q.is_answered;
      default:
        return true;
    }
  });

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'text-red-600 bg-red-100';
      case 'medium':
        return 'text-yellow-600 bg-yellow-100';
      case 'low':
        return 'text-green-600 bg-green-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'high':
        return <FiFlag size={12} />;
      case 'medium':
        return <FiClock size={12} />;
      case 'low':
        return <FiTrendingUp size={12} />;
      default:
        return null;
    }
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffInHours = (now.getTime() - date.getTime()) / (1000 * 60 * 60);
    
    if (diffInHours < 1) {
      return 'Just now';
    } else if (diffInHours < 24) {
      return `${Math.floor(diffInHours)}h ago`;
    } else {
      return `${Math.floor(diffInHours / 24)}d ago`;
    }
  };

  if (!isVisible) return null;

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
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                <FiMessageCircle className="text-blue-600" size={20} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">Follow-up Q&A System</h2>
                <p className="text-gray-600 text-sm">
                  {questions.filter(q => !q.is_answered).length} unanswered • {questions.filter(q => q.is_answered).length} completed
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <button
                onClick={generateNewQuestions}
                disabled={isLoading}
                className="px-3 py-2 bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-lg text-sm flex items-center space-x-2 disabled:opacity-50"
              >
                <FiRefreshCw className={isLoading ? 'animate-spin' : ''} size={14} />
                <span>Generate New</span>
              </button>
              
              <button
                onClick={onClose}
                className="p-2 hover:bg-gray-100 rounded-full transition-colors"
              >
                <FiX size={20} className="text-gray-500" />
              </button>
            </div>
          </div>

          <div className="flex h-[calc(90vh-120px)]">
            {/* Questions List */}
            <div className="w-1/3 border-r border-gray-200">
              {/* View Mode Tabs */}
              <div className="flex border-b border-gray-200">
                {[
                  { id: 'unanswered', label: 'New', count: questions.filter(q => !q.is_answered).length },
                  { id: 'answered', label: 'Done', count: questions.filter(q => q.is_answered).length },
                  { id: 'all', label: 'All', count: questions.length },
                ].map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setViewMode(tab.id as any)}
                    className={`flex-1 px-3 py-2 text-sm font-medium border-b-2 transition-colors ${
                      viewMode === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    {tab.label} ({tab.count})
                  </button>
                ))}
              </div>

              {/* Questions List */}
              <div className="h-full overflow-y-auto">
                {isLoading ? (
                  <div className="flex items-center justify-center py-8">
                    <FiRefreshCw className="animate-spin text-gray-400" size={24} />
                  </div>
                ) : filteredQuestions.length === 0 ? (
                  <div className="p-4 text-center text-gray-500">
                    <FiMessageCircle size={32} className="mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No questions in this category</p>
                  </div>
                ) : (
                  <div className="p-2">
                    {filteredQuestions.map((question) => (
                      <motion.div
                        key={question.id}
                        onClick={() => setActiveQuestion(question)}
                        className={`p-3 mb-2 rounded-lg cursor-pointer transition-colors ${
                          activeQuestion?.id === question.id
                            ? 'bg-blue-50 border border-blue-200'
                            : 'hover:bg-gray-50 border border-transparent'
                        }`}
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                      >
                        <div className="flex items-start justify-between mb-2">
                          <span className={`text-xs px-2 py-1 rounded-full flex items-center space-x-1 ${getPriorityColor(question.priority)}`}>
                            {getPriorityIcon(question.priority)}
                            <span>{question.priority}</span>
                          </span>
                          <span className="text-xs text-gray-500">
                            {formatTimestamp(question.timestamp)}
                          </span>
                        </div>
                        
                        <p className="text-sm font-medium text-gray-900 line-clamp-2 mb-1">
                          {question.question}
                        </p>
                        
                        <div className="flex items-center justify-between">
                          <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                            {question.category}
                          </span>
                          {question.is_answered && (
                            <FiStar className="text-green-500" size={12} />
                          )}
                        </div>
                      </motion.div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Question Detail */}
            <div className="flex-1 flex flex-col">
              {activeQuestion ? (
                <>
                  {/* Question Header */}
                  <div className="p-6 border-b border-gray-200">
                    <div className="flex items-start justify-between mb-4">
                      <span className={`text-sm px-3 py-1 rounded-full flex items-center space-x-1 ${getPriorityColor(activeQuestion.priority)}`}>
                        {getPriorityIcon(activeQuestion.priority)}
                        <span>{activeQuestion.priority} priority</span>
                      </span>
                      {activeQuestion.confidence_score && (
                        <div className="flex items-center space-x-1 text-sm text-gray-600">
                          <FiTrendingUp size={14} />
                          <span>{Math.round(activeQuestion.confidence_score * 100)}% confidence</span>
                        </div>
                      )}
                    </div>
                    
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {activeQuestion.question}
                    </h3>
                    
                    {activeQuestion.context && (
                      <p className="text-gray-600 text-sm mb-3">
                        <strong>Context:</strong> {activeQuestion.context}
                      </p>
                    )}
                    
                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                      <span>Category: {activeQuestion.category}</span>
                      <span>•</span>
                      <span>{formatTimestamp(activeQuestion.timestamp)}</span>
                    </div>
                  </div>

                  {/* Conversation */}
                  <div className="flex-1 overflow-y-auto p-6">
                    {activeQuestion.is_answered ? (
                      <div className="space-y-4">
                        {/* User Response */}
                        <div className="flex items-start space-x-3">
                          <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                            <FiUser className="text-blue-600" size={16} />
                          </div>
                          <div className="flex-1">
                            <div className="bg-blue-100 p-3 rounded-lg">
                              <p className="text-gray-900">{activeQuestion.user_response}</p>
                            </div>
                          </div>
                        </div>

                        {/* AI Follow-up */}
                        {activeQuestion.ai_follow_up && (
                          <div className="flex items-start space-x-3">
                            <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                              <FiCpu className="text-green-600" size={16} />
                            </div>
                            <div className="flex-1">
                              <div className="bg-green-50 p-3 rounded-lg">
                                <p className="text-gray-900">{activeQuestion.ai_follow_up}</p>
                              </div>
                            </div>
                          </div>
                        )}

                        {/* Feedback */}
                        <div className="flex items-center justify-center space-x-4 pt-4 border-t border-gray-200">
                          <span className="text-sm text-gray-600">Was this helpful?</span>
                          <button
                            onClick={() => provideFeedback(activeQuestion.id, true)}
                            className="p-2 hover:bg-green-100 rounded-full transition-colors"
                          >
                            <FiThumbsUp className="text-green-600" size={16} />
                          </button>
                          <button
                            onClick={() => provideFeedback(activeQuestion.id, false)}
                            className="p-2 hover:bg-red-100 rounded-full transition-colors"
                          >
                            <FiThumbsDown className="text-red-600" size={16} />
                          </button>
                        </div>
                      </div>
                    ) : (
                      /* Response Form */
                      <div className="space-y-4">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">
                            Your Response
                          </label>
                          <textarea
                            value={userResponse}
                            onChange={(e) => setUserResponse(e.target.value)}
                            placeholder="Share your thoughts, experiences, or preferences..."
                            className="w-full h-32 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                          />
                        </div>
                        
                        <div className="flex justify-end">
                          <button
                            onClick={submitResponse}
                            disabled={!userResponse.trim() || isSubmitting}
                            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white rounded-lg font-medium transition-colors flex items-center space-x-2"
                          >
                            {isSubmitting ? (
                              <FiRefreshCw className="animate-spin" size={16} />
                            ) : (
                              <FiSend size={16} />
                            )}
                            <span>{isSubmitting ? 'Submitting...' : 'Submit Response'}</span>
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                </>
              ) : (
                <div className="flex-1 flex items-center justify-center">
                  <div className="text-center">
                    <FiMessageCircle className="mx-auto mb-4 text-gray-400" size={48} />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No Question Selected</h3>
                    <p className="text-gray-600">
                      Choose a question from the list to start answering
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}