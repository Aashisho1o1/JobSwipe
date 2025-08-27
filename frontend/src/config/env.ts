// Environment configuration for JobSwipe AI
export const config = {
  apiUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  isDev: process.env.NODE_ENV === 'development',
  isProd: process.env.NODE_ENV === 'production',
  
  // API endpoints
  endpoints: {
    jobs: '/jobs',
    jobFromUrl: '/jobs/from-url',
    jobAction: (jobId: string) => `/jobs/${jobId}/action`,
    shortlisted: '/jobs/shortlisted',
    followUpQuestions: '/follow-up/questions',
    resolveFollowUp: (questionId: number) => `/follow-up/questions/${questionId}/resolve`,
    guidance: (jobId: string) => `/guidance/${jobId}`,
    export: '/export/spreadsheet',
    updateStatus: (jobId: string) => `/jobs/${jobId}/update-status`,
    dashboardStats: '/dashboard/stats'
  }
};

// Helper function to build full API URLs
export const buildApiUrl = (endpoint: string) => {
  const baseUrl = config.apiUrl.endsWith('/') 
    ? config.apiUrl.slice(0, -1) 
    : config.apiUrl;
  const path = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  return `${baseUrl}${path}`;
};

export default config;