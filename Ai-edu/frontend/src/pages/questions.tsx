import React, { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import Button from '../components/Button';
import Loading from '../components/Loading';
import { questionsAPI } from '../utils/api';

export default function Questions() {
  const [questions, setQuestions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    subject: '',
    topic: '',
    difficulty: '',
  });

  useEffect(() => {
    fetchQuestions();
  }, []);

  const fetchQuestions = async () => {
    setLoading(true);
    try {
      const response = await questionsAPI.filter(
        filters.subject,
        filters.topic,
        filters.difficulty
      );
      setQuestions(response.data);
    } catch (error) {
      console.error('Failed to fetch questions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key: string, value: string) => {
    setFilters({ ...filters, [key]: value });
  };

  if (loading) return <Loading />;

  return (
    <Layout>
      <h1 className="text-3xl font-bold mb-8">Question Bank</h1>

      <Card title="Filters" className="mb-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Subject</label>
            <select
              value={filters.subject}
              onChange={(e) => handleFilterChange('subject', e.target.value)}
              className="w-full px-4 py-2 border rounded-lg"
            >
              <option value="">All</option>
              <option value="Physics">Physics</option>
              <option value="Chemistry">Chemistry</option>
              <option value="Math">Mathematics</option>
              <option value="Biology">Biology</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Difficulty</label>
            <select
              value={filters.difficulty}
              onChange={(e) => handleFilterChange('difficulty', e.target.value)}
              className="w-full px-4 py-2 border rounded-lg"
            >
              <option value="">All</option>
              <option value="Easy">Easy</option>
              <option value="Medium">Medium</option>
              <option value="Hard">Hard</option>
            </select>
          </div>
          <div className="flex items-end">
            <Button variant="primary" onClick={fetchQuestions}>Apply Filters</Button>
          </div>
        </div>
      </Card>

      <div className="space-y-4">
        {questions.length > 0 ? (
          questions.map((q, i) => (
            <Card key={i} className="border-l-4 border-primary">
              <div className="mb-4">
                <p className="text-gray-500 text-sm mb-2">
                  {q.subject} • {q.topic} • {q.difficulty}
                </p>
                <p className="text-lg font-semibold mb-4">{q.question}</p>
              </div>
              <div className="grid grid-cols-2 gap-2 mb-4">
                {q.options.map((option: string, j: number) => (
                  <div key={j} className="p-3 border rounded-lg text-sm">
                    {String.fromCharCode(65 + j)}) {option}
                  </div>
                ))}
              </div>
              {q.explanation && (
                <div className="bg-blue-50 p-3 rounded-lg text-sm text-gray-700">
                  <strong>Explanation:</strong> {q.explanation}
                </div>
              )}
            </Card>
          ))
        ) : (
          <p className="text-gray-500 text-center py-8">No questions found</p>
        )}
      </div>
    </Layout>
  );
}
