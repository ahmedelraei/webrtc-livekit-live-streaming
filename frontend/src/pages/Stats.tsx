import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { api, StatsResponse } from '../services/api';

export default function Stats() {
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchStats = async () => {
    try {
      setLoading(true);
      const data = await api.getStats();
      setStats(data);
      setError('');
    } catch (err: any) {
      setError(err.message || 'Failed to fetch statistics');
      console.error('Error fetching stats:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    
    // Refresh stats every 5 seconds
    const interval = setInterval(fetchStats, 5000);
    
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="page">
      <div className="header">
        <h1>📊 System Statistics</h1>
        <p>Real-time monitoring of LiveKit pods and connections</p>
      </div>

      <div className="nav-links">
        <Link to="/">Home</Link>
        <Link to="/host">Host</Link>
        <Link to="/viewer">Viewer</Link>
        <button onClick={fetchStats} className="button-secondary" style={{ marginLeft: 'auto' }}>
          🔄 Refresh
        </button>
      </div>

      {error && (
        <div className="error">
          <strong>Error:</strong> {error}
        </div>
      )}

      {loading && !stats && (
        <div className="card">
          <p>Loading statistics...</p>
        </div>
      )}

      {stats && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>Total Rooms</h3>
              <div className="value">{stats.total_rooms}</div>
            </div>
            <div className="stat-card">
              <h3>Total Participants</h3>
              <div className="value">{stats.total_participants}</div>
            </div>
            <div className="stat-card">
              <h3>Active Pods</h3>
              <div className="value">{stats.pods.length}</div>
            </div>
          </div>

          <div className="card" style={{ marginTop: '2rem' }}>
            <h2>Pod Statistics</h2>
            <div className="stats-grid">
              {stats.pods.map((pod, index) => (
                <div key={pod.pod_url} className="stat-card">
                  <h3>Pod {index + 1}</h3>
                  <div className="info-box">
                    <p><strong>URL:</strong> {pod.pod_url}</p>
                    <p><strong>Rooms:</strong> {pod.room_count}</p>
                    <p><strong>Participants:</strong> {pod.participant_count}</p>
                    <p><strong>Status:</strong> {pod.status === 'healthy' ? '🟢' : '🔴'} {pod.status}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <h2>System Health</h2>
            <div className="info-box">
              <p><strong>Architecture:</strong> 3 LiveKit Pods + PostgreSQL + Redis</p>
              <p><strong>Load Balancing:</strong> Round-robin for hosts, least-connection for viewers</p>
              <p><strong>Scalability:</strong> Horizontal track replication enabled</p>
              <p><strong>Last Updated:</strong> {new Date().toLocaleTimeString()}</p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

