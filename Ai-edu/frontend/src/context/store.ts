import { create } from 'zustand';

interface User {
  id: string;
  name: string;
  email: string;
  target_exam: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  setUser: (user: User) => void;
  setToken: (token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  setUser: (user) => set({ user }),
  setToken: (token) => {
    localStorage.setItem('token', token);
    set({ token, isAuthenticated: true });
  },
  logout: () => {
    localStorage.removeItem('token');
    set({ user: null, token: null, isAuthenticated: false });
  },
}));

interface TestState {
  currentTest: any | null;
  currentQuestion: number;
  answers: { [key: string]: string };
  setCurrentTest: (test: any) => void;
  setCurrentQuestion: (questionNumber: number) => void;
  recordAnswer: (questionId: string, answer: string) => void;
  reset: () => void;
}

export const useTestStore = create<TestState>((set) => ({
  currentTest: null,
  currentQuestion: 0,
  answers: {},
  setCurrentTest: (test) => set({ currentTest: test, currentQuestion: 0 }),
  setCurrentQuestion: (questionNumber) => set({ currentQuestion: questionNumber }),
  recordAnswer: (questionId, answer) => 
    set((state) => ({
      answers: { ...state.answers, [questionId]: answer }
    })),
  reset: () => set({ currentTest: null, currentQuestion: 0, answers: {} }),
}));
