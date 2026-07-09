import React, { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import Loading from '../components/Loading';
import { analyticsAPI } from '../utils/api';
import { useAuthStore } from '../context/store';

export default function Analytics() {
  const user = useAuthStore((state) => state.user);
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      if (!user) return;
      try {
        const response = await analyticsAPI.getStudentAnalytics(user.id);
        setAnalytics(response.data);
      } catch (error) {
        console.error('Failed to fetch analytics:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, [user]);

  if (loading) return <Loading />;
  if (!analytics) return <div>No analytics available</div>;

  return (
    <Layout>
      <h1 className="text-3xl font-bold mb-8">Your Analytics</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <Card>
          <div className="text-center">
            <div className="text-gray-500 text-sm mb-2">Total Tests</div>
            <div className="text-4xl font-bold text-primary">{analytics.total_tests}</div>
          </div>
        </Card>

        <Card>
          <div className="text-center">
            <div className="text-gray-500 text-sm mb-2">Average Score</div>
            <div className="text-4xl font-bold text-primary">{analytics.average_score.toFixed(1)}%</div>
          </div>
        </Card>

        <Card>
          <div className="text-center">
            <div className="text-gray-500 text-sm mb-2">Average Accuracy</div>
            <div className="text-4xl font-bold text-primary">{analytics.average_accuracy.toFixed(1)}%</div>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card title="Weak Topics">
          <ul className="space-y-2">
            {analytics.weak_topics.length > 0 ? (
              analytics.weak_topics.map((topic: string, i: number) => (
                <li key={i} className="text-red-600 font-medium">• {topic}</li>
              ))
            ) : (
              <li className="text-green-600">Great! No weak topics</li>
            )}
          </ul>
        </Card>

        <Card title="Strong Topics">
          <ul className="space-y-2">
            {analytics.strong_topics.length > 0 ? (
              analytics.strong_topics.map((topic: string, i: number) => (
                <li key={i} className="text-green-600 font-medium">• {topic}</li>
              ))
            ) : (
              <li className="text-gray-500">Keep practicing to build strong topics</li>
            )}
          </ul>
        </Card>
      </div>
    </Layout>
  );
}
