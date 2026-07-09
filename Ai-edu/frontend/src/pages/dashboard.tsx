import React, { useState } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import Button from '../components/Button';
import { testsAPI } from '../utils/api';

export default function Dashboard() {
  const [testTitle, setTestTitle] = useState('');
  const [testConfig, setTestConfig] = useState({
    num_questions: 50,
    subject: '',
    difficulty: '',
    exam: 'JEE Mains',
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const handleGenerateTest = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await testsAPI.generate({
        title: testTitle,
        description: `Test with ${testConfig.num_questions} questions`,
        ...testConfig,
      });
      setMessage(`Test created successfully! Test ID: ${response.data.test_id}`);
      setTestTitle('');
    } catch (error) {
      setMessage('Failed to create test');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <h1 className="text-3xl font-bold mb-8">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <Card title="Generate Test">
          <form onSubmit={handleGenerateTest} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Test Title</label>
              <input
                type="text"
                value={testTitle}
                onChange={(e) => setTestTitle(e.target.value)}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-primary"
                placeholder="e.g., Physics Mock Test"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Number of Questions</label>
              <input
                type="number"
                value={testConfig.num_questions}
                onChange={(e) => setTestConfig({ ...testConfig, num_questions: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-primary"
                min="10"
                max="500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Subject</label>
              <select
                value={testConfig.subject}
                onChange={(e) => setTestConfig({ ...testConfig, subject: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-primary"
              >
                <option value="">All Subjects</option>
                <option value="Physics">Physics</option>
                <option value="Chemistry">Chemistry</option>
                <option value="Math">Mathematics</option>
                <option value="Biology">Biology</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Difficulty</label>
              <select
                value={testConfig.difficulty}
                onChange={(e) => setTestConfig({ ...testConfig, difficulty: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-primary"
              >
                <option value="">All Levels</option>
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
                <option value="Hard">Hard</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Exam Type</label>
              <select
                value={testConfig.exam}
                onChange={(e) => setTestConfig({ ...testConfig, exam: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:border-primary"
              >
                <option value="JEE Mains">JEE Mains</option>
                <option value="JEE Advanced">JEE Advanced</option>
                <option value="NEET">NEET</option>
              </select>
            </div>

            <Button disabled={loading} variant="primary">
              {loading ? 'Generating...' : 'Generate Test'}
            </Button>

            {message && <div className="text-green-600 text-sm">{message}</div>}
          </form>
        </Card>

        <Card title="Quick Stats">
          <div className="space-y-4">
            <div>
              <div className="text-gray-500 text-sm">Tests Completed</div>
              <div className="text-3xl font-bold">0</div>
            </div>
            <div>
              <div className="text-gray-500 text-sm">Average Score</div>
              <div className="text-3xl font-bold">--</div>
            </div>
            <div>
              <div className="text-gray-500 text-sm">Currently Learning</div>
              <div className="text-lg font-medium">Physics, Chemistry</div>
            </div>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
