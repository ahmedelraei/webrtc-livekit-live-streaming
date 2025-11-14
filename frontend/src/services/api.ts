const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:3001';

export interface Room {
  room_name: string;
  host_pod_url: string;
  viewer_pods: string[];
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  token: string;
  server_url: string;
  room_name: string;
  participant_identity: string;
}

export interface StatsResponse {
  total_rooms: number;
  total_participants: number;
  pods: Array<{
    pod_url: string;
    room_count: number;
    participant_count: number;
    status: string;
  }>;
}

export const api = {
  async createRoom(roomName: string, hostIdentity: string): Promise<Room> {
    const response = await fetch(`${API_BASE_URL}/api/rooms/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        room_name: roomName,
        host_identity: hostIdentity,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create room');
    }

    return response.json();
  },

  async getRoom(roomName: string): Promise<Room> {
    const response = await fetch(`${API_BASE_URL}/api/rooms/${roomName}`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get room');
    }

    return response.json();
  },

  async getToken(
    roomName: string,
    participantIdentity: string,
    participantType: 'host' | 'viewer'
  ): Promise<TokenResponse> {
    const response = await fetch(`${API_BASE_URL}/api/rooms/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        room_name: roomName,
        participant_identity: participantIdentity,
        participant_type: participantType,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get token');
    }

    return response.json();
  },

  async deleteRoom(roomName: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/rooms/${roomName}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete room');
    }
  },

  async getStats(): Promise<StatsResponse> {
    const response = await fetch(`${API_BASE_URL}/api/stats/`);

    if (!response.ok) {
      throw new Error('Failed to get stats');
    }

    return response.json();
  },

  async getReplicationStatus(roomName: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/api/rooms/${roomName}/replication-status`);

    if (!response.ok) {
      throw new Error('Failed to get replication status');
    }

    return response.json();
  },
};

