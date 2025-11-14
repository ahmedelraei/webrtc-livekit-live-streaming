import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  LiveKitRoom,
  VideoConference,
  RoomAudioRenderer,
  useToken,
} from '@livekit/components-react';
import { api } from '../services/api';

export default function Host() {
  const [roomName, setRoomName] = useState('');
  const [hostIdentity, setHostIdentity] = useState('');
  const [token, setToken] = useState('');
  const [serverUrl, setServerUrl] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [roomInfo, setRoomInfo] = useState<any>(null);

  const handleCreateRoom = async () => {
    if (!roomName.trim() || !hostIdentity.trim()) {
      setError('Please enter both room name and your identity');
      return;
    }

    setLoading(true);
    setError('');

    try {
      // Create room
      const room = await api.createRoom(roomName.trim(), hostIdentity.trim());
      console.log('Room created:', room);
      setRoomInfo(room);

      // Get token
      const tokenResponse = await api.getToken(
        roomName.trim(),
        hostIdentity.trim(),
        'host'
      );
      console.log('Token received:', tokenResponse);

      setToken(tokenResponse.token);
      setServerUrl(tokenResponse.server_url);
    } catch (err: any) {
      setError(err.message || 'Failed to create room');
      console.error('Error creating room:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLeaveRoom = async () => {
    try {
      if (roomName) {
        await api.deleteRoom(roomName);
      }
    } catch (err) {
      console.error('Error deleting room:', err);
    }
    
    setToken('');
    setServerUrl('');
    setRoomName('');
    setHostIdentity('');
    setRoomInfo(null);
    setError('');
  };

  if (token && serverUrl) {
    return (
      <div className="page">
      <div className="header">
        <h1>🎥 Host Conference</h1>
        <p>Room: <strong>{roomName}</strong></p>
      </div>

        {roomInfo && (
          <div className="card">
            <h3>Room Information</h3>
            <div className="info-box">
              <p><strong>Room:</strong> {roomInfo.room_name}</p>
              <p><strong>Host Pod:</strong> {roomInfo.host_pod_url}</p>
              <p><strong>Viewer Pods:</strong> {roomInfo.viewer_pods.length} pods</p>
              <p><strong>Status:</strong> {roomInfo.is_active ? '🟢 Active' : '🔴 Inactive'}</p>
            </div>
            <div className="button-group">
              <button onClick={handleLeaveRoom} className="button-danger">
                End Conference
              </button>
              <Link to="/">
                <button className="button-secondary">Back to Home</button>
              </Link>
            </div>
          </div>
        )}

        <div className="card">
          <LiveKitRoom
            video={true}
            audio={true}
            token={token}
            serverUrl={serverUrl}
            data-lk-theme="default"
            style={{ height: '70vh' }}
            onDisconnected={handleLeaveRoom}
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
        <h1>🎥 Create Room</h1>
        <p>Create a room and start a video conference</p>
      </div>

      <div className="card">
        <div className="form-group">
          <label htmlFor="roomName">Room Name</label>
          <input
            id="roomName"
            type="text"
            value={roomName}
            onChange={(e) => setRoomName(e.target.value)}
            placeholder="Enter room name (e.g., my-stream)"
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label htmlFor="hostIdentity">Your Name</label>
          <input
            id="hostIdentity"
            type="text"
            value={hostIdentity}
            onChange={(e) => setHostIdentity(e.target.value)}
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
            onClick={handleCreateRoom}
            disabled={loading}
            className="button-primary"
          >
            {loading ? 'Creating...' : 'Create Room & Start Conference'}
          </button>
          <Link to="/">
            <button className="button-secondary">Cancel</button>
          </Link>
        </div>
      </div>

      <div className="card">
        <h3>What happens when you create a room?</h3>
        <div className="info-box">
          <p>1. A new room is created on one of the available LiveKit pods</p>
          <p>2. Your camera and microphone streams are captured</p>
          <p>3. Tracks are replicated across all pods for scalability</p>
          <p>4. Participants can join and everyone can broadcast and watch</p>
        </div>
      </div>
    </div>
  );
}

