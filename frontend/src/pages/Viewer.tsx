import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  LiveKitRoom,
  VideoConference,
  RoomAudioRenderer,
} from '@livekit/components-react';
import { api } from '../services/api';

export default function Viewer() {
  const [roomName, setRoomName] = useState('');
  const [viewerIdentity, setViewerIdentity] = useState('');
  const [token, setToken] = useState('');
  const [serverUrl, setServerUrl] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [podInfo, setPodInfo] = useState('');

  const handleJoinRoom = async () => {
    if (!roomName.trim() || !viewerIdentity.trim()) {
      setError('Please enter both room name and your identity');
      return;
    }

    setLoading(true);
    setError('');

    try {
      // Check if room exists
      const room = await api.getRoom(roomName.trim());
      console.log('Room found:', room);

      // Get token
      const tokenResponse = await api.getToken(
        roomName.trim(),
        viewerIdentity.trim(),
        'viewer'
      );
      console.log('Token received:', tokenResponse);

      setToken(tokenResponse.token);
      setServerUrl(tokenResponse.server_url);
      setPodInfo(tokenResponse.server_url);
    } catch (err: any) {
      setError(err.message || 'Failed to join room');
      console.error('Error joining room:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLeaveRoom = () => {
    setToken('');
    setServerUrl('');
    setRoomName('');
    setViewerIdentity('');
    setPodInfo('');
    setError('');
  };

  if (token && serverUrl) {
    return (
      <div className="page">
        <div className="header">
          <h1>👁️ Viewer</h1>
          <p>Watching room: <strong>{roomName}</strong></p>
        </div>

        <div className="card">
          <div className="info-box">
            <p><strong>Room:</strong> {roomName}</p>
            <p><strong>Your Identity:</strong> {viewerIdentity}</p>
            <p><strong>Connected to Pod:</strong> {podInfo}</p>
            <p style={{ fontSize: '0.85rem', color: '#888', marginTop: '0.5rem' }}>
              You are connected to one of the available pods. The load balancer distributes viewers across all pods for optimal performance.
            </p>
          </div>
          <div className="button-group">
            <button onClick={handleLeaveRoom} className="button-danger">
              Leave Room
            </button>
            <Link to="/">
              <button className="button-secondary">Back to Home</button>
            </Link>
          </div>
        </div>

        <div className="card">
          <LiveKitRoom
            video={true}
            audio={true}
            token={token}
            serverUrl={serverUrl}
            data-lk-theme="default"
            style={{ height: '70vh' }}
            onDisconnected={handleLeaveRoom}
            connect={true}
          >
            <VideoConference />
            <RoomAudioRenderer />
          </LiveKitRoom>
        </div>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="header">
        <h1>👁️ Join as Participant</h1>
        <p>Join an existing room and participate in the conference</p>
      </div>

      <div className="card">
        <div className="form-group">
          <label htmlFor="roomName">Room Name</label>
          <input
            id="roomName"
            type="text"
            value={roomName}
            onChange={(e) => setRoomName(e.target.value)}
            placeholder="Enter room name to join"
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label htmlFor="viewerIdentity">Your Name</label>
          <input
            id="viewerIdentity"
            type="text"
            value={viewerIdentity}
            onChange={(e) => setViewerIdentity(e.target.value)}
            placeholder="Enter your name"
            disabled={loading}
          />
        </div>

        {error && (
          <div className="error">
            <strong>Error:</strong> {error}
          </div>
        )}

        <div className="button-group">
          <button
            onClick={handleJoinRoom}
            disabled={loading}
            className="button-primary"
          >
            {loading ? 'Joining...' : 'Join Room'}
          </button>
          <Link to="/">
            <button className="button-secondary">Cancel</button>
          </Link>
        </div>
      </div>

      <div className="card">
        <h3>About Conference Mode</h3>
        <div className="info-box">
          <p><strong>Everyone Can Broadcast:</strong> All participants can share their camera and microphone, just like Zoom or Google Meet.</p>
        </div>
        <div className="info-box">
          <p><strong>Load Distribution:</strong> When you join, the system automatically selects the best pod for you based on current load.</p>
        </div>
        <div className="info-box">
          <p><strong>Track Replication:</strong> All participants' video and audio are replicated across all pods for optimal performance.</p>
        </div>
        <div className="info-box">
          <p><strong>Scalability:</strong> With 3 pods, the system can handle 3x more participants than a single pod setup.</p>
        </div>
      </div>
    </div>
  );
}

