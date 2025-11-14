import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="page">
      <div className="header">
        <h1>LiveKit Scalable Video Conferencing</h1>
        <p>Horizontally scalable video conferencing with multiple LiveKit pods</p>
      </div>

      <div className="card">
        <h2>Choose Your Role</h2>
        <div className="button-group" style={{ marginTop: '2rem' }}>
          <Link to="/host">
            <button className="button-primary">
              🎥 Create Room (Host)
            </button>
          </Link>
          <Link to="/viewer">
            <button className="button-primary">
              👥 Join Room (Participant)
            </button>
          </Link>
          <Link to="/stats">
            <button className="button-secondary">
              📊 View Statistics
            </button>
          </Link>
        </div>
      </div>

      <div className="card">
        <h2>How It Works</h2>
        <div className="info-box">
          <p><strong>1. Host Creates Room</strong></p>
          <p>The host creates a room and starts broadcasting their camera and microphone. The room is assigned to one of three LiveKit pods.</p>
        </div>
        <div className="info-box">
          <p><strong>2. Track Replication</strong></p>
          <p>The system automatically replicates all participants' tracks across all available LiveKit pods for horizontal scalability.</p>
        </div>
        <div className="info-box">
          <p><strong>3. Participants Join</strong></p>
          <p>Participants are distributed equally across all pods. Everyone can broadcast and watch each other!</p>
        </div>
        <div className="info-box">
          <p><strong>4. Scalability</strong></p>
          <p>With 3 pods, the system can handle 3x the load compared to a single pod. Add more pods to scale further!</p>
        </div>
      </div>

      <div className="card">
        <h2>Architecture Highlights</h2>
        <ul style={{ lineHeight: '2', color: '#ccc' }}>
          <li>✅ <strong>3 LiveKit Pods</strong> for horizontal scalability</li>
          <li>✅ <strong>Room-Level Load Balancing</strong> for host assignment</li>
          <li>✅ <strong>Track Replication</strong> across multiple pods</li>
          <li>✅ <strong>Viewer Distribution</strong> for optimal load spreading</li>
          <li>✅ <strong>PostgreSQL</strong> for persistent room state</li>
          <li>✅ <strong>Redis</strong> for real-time viewer counting</li>
        </ul>
      </div>
    </div>
  );
}

