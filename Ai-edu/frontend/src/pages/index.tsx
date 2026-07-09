import React from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import Button from '../components/Button';

export default function Home() {
  return (
    <Layout>
      <div className="text-center mb-12">
        <h1 className="text-5xl font-bold mb-4 text-gray-800">
          Welcome to EduPlatform
        </h1>
        <p className="text-xl text-gray-600 mb-8">
          Smart test generation and performance analytics for JEE/NEET
        </p>
        <Button>Get Started</Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card title="📚 Comprehensive Question Bank">
          <p className="text-gray-600">
            Access 1000+ PYQ and curated questions from JEE Mains, JEE Advanced, and NEET from the last 10 years.
          </p>
        </Card>

        <Card title="🎯 Smart Test Generation">
          <p className="text-gray-600">
            Generate tests dynamically based on subject, topic, difficulty, and exam type. Adaptive tests focus on weak areas.
          </p>
        </Card>

        <Card title="📊 Performance Analytics">
          <p className="text-gray-600">
            Track your performance by subject and topic. Get insights into weak topics and receive personalized recommendations.
          </p>
        </Card>

        <Card title="🤖 AI Recommendations">
          <p className="text-gray-600">
            Get AI-powered personalized study plans and test recommendations based on your performance patterns.
          </p>
        </Card>

        <Card title="⏱️ Real Exam Simulation">
          <p className="text-gray-600">
            Practice with realistic exam-like interfaces with proper time limits and question formats.
          </p>
        </Card>

        <Card title="📈 Progress Tracking">
          <p className="text-gray-600">
            Monitor your improvement over time with detailed charts and comparative analytics.
          </p>
        </Card>
      </div>
    </Layout>
  );
}
