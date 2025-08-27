"use client"

import React, { useState } from 'react';
import { motion } from 'framer-motion';

export default function MCPSetupGuide() {
  const [currentStep, setCurrentStep] = useState(1);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const steps = [
    {
      id: 1,
      title: "📊 Set up Google Sheets",
      description: "Create a job tracking spreadsheet",
      content: (
        <div className="space-y-4">
          <div className="bg-blue-50 p-4 rounded-lg">
            <h4 className="font-semibold text-blue-900 mb-2">Quick Setup (5 minutes)</h4>
            <ol className="list-decimal list-inside space-y-2 text-sm">
              <li>Create a new Google Sheet</li>
              <li>Add headers: <code className="bg-gray-100 px-1 rounded">URL | Status | Notes</code></li>
              <li>Paste job URLs in column A</li>
              <li>Set status to "pending" or "new"</li>
            </ol>
          </div>
          
          <div className="bg-green-50 p-4 rounded-lg">
            <h4 className="font-semibold text-green-900 mb-2">✨ Example Row</h4>
            <div className="font-mono text-sm bg-white p-2 rounded border">
              https://jobs.company.com/software-engineer | pending | High priority
            </div>
          </div>
        </div>
      )
    },
    {
      id: 2,
      title: "🔑 Configure API Access",
      description: "Set up Google Sheets API credentials",
      content: (
        <div className="space-y-4">
          <div className="bg-yellow-50 p-4 rounded-lg">
            <h4 className="font-semibold text-yellow-900 mb-2">Environment Variables</h4>
            <div className="space-y-2">
              <div className="font-mono text-sm bg-white p-2 rounded border">
                GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json
              </div>
              <div className="font-mono text-sm bg-white p-2 rounded border">
                GOOGLE_SPREADSHEET_ID=your_sheet_id_here
              </div>
              <div className="font-mono text-sm bg-white p-2 rounded border">
                OPENAI_API_KEY=your_openai_key_here
              </div>
            </div>
          </div>
          
          <div className="bg-blue-50 p-4 rounded-lg">
            <h4 className="font-semibold text-blue-900 mb-2">🎯 Pro Tip</h4>
            <p className="text-sm">
              Get your spreadsheet ID from the URL: 
              <code className="bg-gray-100 px-1 rounded ml-1">
                docs.google.com/spreadsheets/d/<strong>SPREADSHEET_ID</strong>/edit
              </code>
            </p>
          </div>
        </div>
      )
    },
    {
      id: 3,
      title: "🚀 Test the Pipeline",
      description: "Run your first automated sync",
      content: (
        <div className="space-y-4">
          <div className="bg-green-50 p-4 rounded-lg">
            <h4 className="font-semibold text-green-900 mb-2">Test Commands</h4>
            <ol className="list-decimal list-inside space-y-2 text-sm">
              <li>Click "Sync from Sheets" button above</li>
              <li>Watch jobs get processed automatically</li>
              <li>Check the dashboard for new entries</li>
              <li>Review AI-generated follow-up questions</li>
            </ol>
          </div>
          
          <div className="bg-purple-50 p-4 rounded-lg">
            <h4 className="font-semibold text-purple-900 mb-2">🎬 What Happens</h4>
            <div className="space-y-1 text-sm">
              <div className="flex items-center gap-2">
                <span className="w-4 h-4 bg-blue-500 rounded-full flex-shrink-0"></span>
                Job URL → Screenshot + HTML capture
              </div>
              <div className="flex items-center gap-2">
                <span className="w-4 h-4 bg-green-500 rounded-full flex-shrink-0"></span>
                AI extracts job details (title, company, requirements)
              </div>
              <div className="flex items-center gap-2">
                <span className="w-4 h-4 bg-purple-500 rounded-full flex-shrink-0"></span>
                Generate smart follow-up questions
              </div>
              <div className="flex items-center gap-2">
                <span className="w-4 h-4 bg-orange-500 rounded-full flex-shrink-0"></span>
                Update spreadsheet status → "processed"
              </div>
            </div>
          </div>
        </div>
      )
    }
  ];

  const advancedFeatures = [
    {
      icon: "🎯",
      title: "Smart Resume Tailoring",
      description: "AI automatically customizes your resume for each job",
      status: "Coming Soon"
    },
    {
      icon: "📧",
      title: "Auto-Application",
      description: "Fill forms and submit applications automatically",
      status: "Planned"
    },
    {
      icon: "📅",
      title: "Interview Scheduling",
      description: "Connect with calendar apps for seamless scheduling",
      status: "In Development"
    },
    {
      icon: "💬",
      title: "Slack Integration",
      description: "Get job alerts and updates directly in Slack",
      status: "Beta"
    }
  ];

  return (
    <div className="max-w-4xl mx-auto p-6">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          🤖 MCP Automation Setup
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Transform your job search with automated screening, AI follow-ups, and smart tracking.
          Get from <span className="font-semibold">job discovery</span> to <span className="font-semibold">application</span> in minutes, not hours.
        </p>
      </div>

      {/* Progress Indicator */}
      <div className="flex justify-center mb-8">
        <div className="flex items-center space-x-4">
          {steps.map((step) => (
            <React.Fragment key={step.id}>
              <div className={`flex items-center justify-center w-10 h-10 rounded-full ${
                currentStep >= step.id ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600'
              }`}>
                {step.id}
              </div>
              {step.id < steps.length && (
                <div className={`w-16 h-1 ${
                  currentStep > step.id ? 'bg-blue-500' : 'bg-gray-200'
                }`} />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* Current Step */}
      <motion.div
        key={currentStep}
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        className="bg-white rounded-lg shadow-sm border p-6 mb-6"
      >
        <div className="flex items-center gap-3 mb-4">
          <h2 className="text-2xl font-bold text-gray-900">{steps[currentStep - 1].title}</h2>
        </div>
        <p className="text-gray-600 mb-6">{steps[currentStep - 1].description}</p>
        
        {steps[currentStep - 1].content}

        <div className="flex justify-between mt-6">
          <button
            onClick={() => setCurrentStep(Math.max(1, currentStep - 1))}
            disabled={currentStep === 1}
            className="px-4 py-2 text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 disabled:opacity-50"
          >
            ← Previous
          </button>
          
          <button
            onClick={() => setCurrentStep(Math.min(steps.length, currentStep + 1))}
            disabled={currentStep === steps.length}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
          >
            Next →
          </button>
        </div>
      </motion.div>

      {/* Advanced Features Preview */}
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-bold text-gray-900">🚀 Advanced Features</h3>
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-blue-600 hover:text-blue-800 font-medium"
          >
            {showAdvanced ? 'Hide' : 'Show'} Details
          </button>
        </div>
        
        <p className="text-gray-600 mb-4">
          Take your automation to the next level with these powerful features
        </p>

        {showAdvanced && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="grid grid-cols-1 md:grid-cols-2 gap-4"
          >
            {advancedFeatures.map((feature, index) => (
              <div key={index} className="bg-white rounded-lg p-4 border">
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{feature.icon}</span>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-semibold text-gray-900">{feature.title}</h4>
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        feature.status === 'Beta' ? 'bg-green-100 text-green-800' :
                        feature.status === 'In Development' ? 'bg-blue-100 text-blue-800' :
                        'bg-gray-100 text-gray-600'
                      }`}>
                        {feature.status}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">{feature.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </motion.div>
        )}
      </div>

      {/* Quick Test */}
      {currentStep === steps.length && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-6 bg-green-50 border border-green-200 rounded-lg p-6 text-center"
        >
          <h3 className="text-lg font-bold text-green-900 mb-2">🎉 Setup Complete!</h3>
          <p className="text-green-700 mb-4">
            Your MCP automation is ready. Add some job URLs to your Google Sheet and click sync!
          </p>
          <div className="space-x-4">
            <button className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
              Open Dashboard
            </button>
            <button className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
              Sync Now
            </button>
          </div>
        </motion.div>
      )}
    </div>
  );
}
