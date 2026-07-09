import React, { ReactNode } from 'react';

interface LayoutProps {
  children: ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex justify-between items-center">
            <h1 className="text-2xl font-bold text-primary">EduPlatform</h1>
            <div className="space-x-4">
              <a href="/" className="text-gray-600 hover:text-primary">Home</a>
              <a href="/dashboard" className="text-gray-600 hover:text-primary">Dashboard</a>
              <a href="/tests" className="text-gray-600 hover:text-primary">Tests</a>
              <a href="/analytics" className="text-gray-600 hover:text-primary">Analytics</a>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center">
          <p>&copy; 2024 Educational Platform. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default Layout;
