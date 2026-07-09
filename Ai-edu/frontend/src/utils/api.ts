import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// API methods
export const questionsAPI = {
  getAll: (skip = 0, limit = 100) => 
    apiClient.get(`/questions`, { params: { skip, limit } }),
  getById: (id: string) => 
    apiClient.get(`/questions/${id}`),
  filter: (subject?: string, topic?: string, difficulty?: string, exam?: string) =>
    apiClient.get(`/questions`, { params: { subject, topic, difficulty, exam } }),
  create: (data: any) => 
    apiClient.post(`/questions`, data),
  update: (id: string, data: any) => 
    apiClient.put(`/questions/${id}`, data),
  delete: (id: string) => 
    apiClient.delete(`/questions/${id}`),
};

export const testsAPI = {
  generate: (data: any) => 
    apiClient.post(`/tests/generate`, data),
  generateAdaptive: (studentId: string, exam: string = 'JEE Mains', numQuestions: number = 30) =>
    apiClient.post(`/tests/adaptive/${studentId}`, { exam, numQuestions }),
  getById: (id: string) => 
    apiClient.get(`/tests/${id}`),
  getQuestions: (id: string) => 
    apiClient.get(`/tests/${id}/questions`),
  submit: (testId: string, answers: any) =>
    apiClient.post(`/tests/${testId}/submit`, { test_id: testId, answers }),
};

export const analyticsAPI = {
  getStudentAnalytics: (studentId: string) =>
    apiClient.get(`/analytics/student/${studentId}`),
  getComparative: (exam?: string) =>
    apiClient.get(`/analytics/comparative`, { params: { exam } }),
  getTopicDifficulty: (topics?: string) =>
    apiClient.get(`/analytics/topics/difficulty`, { params: { topics } }),
};

export default apiClient;
