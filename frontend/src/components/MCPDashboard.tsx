"use client"

import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

interface MCPStats {
  total_jobs: number;
  jobs_today: number;
  pending_followups: number;
}

interface MCPJob {
  id: string;
  title: string;
  company: string;
  url: string;
  created_at: string;
}

interface MCPFollowUp {
  id: number;
  question: string;
  category: string;
  priority: string;
  title: string;
  company: string;
}

interface MCPDashboardData {
  recent_jobs: MCPJob[];
  pending_followups: MCPFollowUp[];
  stats: MCPStats;
  last_sync: string;
  mcp_status: string;
}

export default function MCPDashboard() {
  const [dashboardData, setDashboardData] = useState<MCPDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);

  const fetchDashboard = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/mcp/dashboard`);
      const data = await response.json();
      setDashboardData(data);
    } catch (error) {
      console.error('Failed to fetch MCP dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const syncFromSheets = async () => {
    setSyncing(true);
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/mcp/sync-sheets`, {
        method: 'POST'
      });
      const result = await response.json();
      
      if (result.status === 'success') {
        // Refresh dashboard after sync
        await fetchDashboard();
        alert(`✅ Successfully processed ${result.processed_jobs} jobs from Google Sheets!`);
      }
    } catch (error) {
      console.error('Sync failed:', error);
      alert('❌ Sync failed. Check console for details.');
    } finally {
      setSyncing(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchDashboard, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div className="p-6 text-center">
        <p className="text-gray-600">Failed to load MCP dashboard</p>
        <button 
          onClick={fetchDashboard}
          className="mt-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          Retry
        </button>
      </div>
    );
  }

  const statusColor = dashboardData.mcp_status === 'active' ? 'text-green-600' : 'text-yellow-600';

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">MCP Automation Dashboard</h2>
          <p className="text-gray-600">
            Status: <span className={statusColor}>●</span> {dashboardData.mcp_status}
          </p>
        </div>
        
        <button
          onClick={syncFromSheets}
          disabled={syncing}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 flex items-center gap-2"
        >
          {syncing ? (
            <>
              <div className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full"></div>
              Syncing...
            </>
          ) : (
            <>
              🔄 Sync from Sheets
            </>
          )}
        </button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white p-6 rounded-lg shadow-sm border"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Jobs</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.stats.total_jobs}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              💼
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-white p-6 rounded-lg shadow-sm border"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Jobs Today</p>
              <p className="text-2xl font-bold text-green-600">{dashboardData.stats.jobs_today}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-full">
              📈
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white p-6 rounded-lg shadow-sm border"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Pending Follow-ups</p>
              <p className="text-2xl font-bold text-orange-600">{dashboardData.stats.pending_followups}</p>
            </div>
            <div className="p-3 bg-orange-100 rounded-full">
              ❓
            </div>
          </div>
        </motion.div>
      </div>

      {/* Recent Jobs & Follow-ups */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Jobs */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="bg-white rounded-lg shadow-sm border"
        >
          <div className="p-4 border-b">
            <h3 className="text-lg font-semibold text-gray-900">Recent Jobs</h3>
          </div>
          <div className="p-4 space-y-3 max-h-64 overflow-y-auto">
            {dashboardData.recent_jobs.length === 0 ? (
              <p className="text-gray-500 text-center py-4">No recent jobs</p>
            ) : (
              dashboardData.recent_jobs.map((job) => (
                <div key={job.id} className="p-3 border rounded-lg hover:bg-gray-50">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h4 className="font-medium text-gray-900 truncate">{job.title}</h4>
                      <p className="text-sm text-gray-600">{job.company}</p>
                      <p className="text-xs text-gray-400">
                        {new Date(job.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <a
                      href={job.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-500 hover:text-blue-700 text-sm"
                    >
                      View →
                    </a>
                  </div>
                </div>
              ))
            )}
          </div>
        </motion.div>

        {/* Pending Follow-ups */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          className="bg-white rounded-lg shadow-sm border"
        >
          <div className="p-4 border-b">
            <h3 className="text-lg font-semibold text-gray-900">Pending Follow-ups</h3>
          </div>
          <div className="p-4 space-y-3 max-h-64 overflow-y-auto">
            {dashboardData.pending_followups.length === 0 ? (
              <p className="text-gray-500 text-center py-4">No pending follow-ups</p>
            ) : (
              dashboardData.pending_followups.map((followUp) => (
                <div key={followUp.id} className="p-3 border rounded-lg hover:bg-gray-50">
                  <div className="flex justify-between items-start mb-2">
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      followUp.priority === 'high' 
                        ? 'bg-red-100 text-red-800' 
                        : followUp.priority === 'medium'
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {followUp.priority}
                    </span>
                    <span className="text-xs text-gray-500">{followUp.category}</span>
                  </div>
                  <p className="text-sm text-gray-900 mb-1">{followUp.question}</p>
                  <p className="text-xs text-gray-600">
                    {followUp.title} at {followUp.company}
                  </p>
                </div>
              ))
            )}
          </div>
        </motion.div>
      </div>

      {/* Last Sync Info */}
      <div className="text-center text-sm text-gray-500">
        Last updated: {new Date(dashboardData.last_sync).toLocaleString()}
      </div>
    </div>
  );
}
