# LiveKit Horizontally Scalable Live Streaming

A production-ready live streaming platform built with LiveKit, featuring horizontal scalability through track replication across multiple server pods.

## 🏗️ Architecture

This implementation provides **true horizontal scalability** by:

- Running **3 LiveKit server pods** simultaneously
- Distributing rooms across pods using **round-robin load balancing**
- Replicating host tracks to **all viewer pods** for horizontal scalability
- Distributing viewers evenly across pods using **least-connection algorithm**

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│                 Host & Viewer Interfaces                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────┐
│              Backend (FastAPI)                           │
│  • Room Management    • Token Generation                 │
│  • Load Balancing     • Track Replication                │
└────────┬──────────┬──────────┬────────────┬─────────────┘
         │          │          │            │
         ↓          ↓          ↓            ↓
    ┌────────┐ ┌────────┐ ┌────────┐  ┌──────────┐
    │ Pod 1  │ │ Pod 2  │ │ Pod 3  │  │PostgreSQL│
    │:7880   │ │:7890   │ │:7900   │  │  Redis   │
    └────────┘ └────────┘ └────────┘  └──────────┘
```

## 🚀 Quick Start

### Prerequisites

- **Node.js 22+** (for frontend)
- **Python 3.12+** (for backend)
- **Docker & Docker Compose** (for infrastructure)
- Modern web browser with WebRTC support

### 1. Clone and Setup

```bash
git clone <repository-url>
cd webrtc-livekit-live-streaming
```

### 2. Start Infrastructure (LiveKit Pods, PostgreSQL, Redis)

```bash
docker-compose up -d
```

This will start:

- 3 LiveKit server pods (ports 7880, 7890, 7900)
- PostgreSQL database (port 5432)
- Redis cache (port 6379)

Wait for all services to be healthy:

```bash
docker-compose ps
```

### 3. Start Backend (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start backend server
uvicorn app.main:app --host 0.0.0.0 --port 3001 --reload
```

Backend will be available at: http://localhost:3001

API Documentation: http://localhost:3001/docs

### 4. Start Frontend (React + Vite)

```bash
cd frontend

# Install dependencies (using npm)
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## 📖 Usage Guide

### As a Host (Broadcaster)

1. Navigate to http://localhost:3000
2. Click **"Start as Host"**
3. Enter:
   - Room name (e.g., "my-stream")
   - Your name/identity
4. Click **"Create Room & Start Streaming"**
5. Allow camera and microphone permissions
6. Share the room name with viewers

### As a Viewer

1. Navigate to http://localhost:3000
2. Click **"Join as Viewer"**
3. Enter:
   - Room name (provided by host)
   - Your name/identity
4. Click **"Join Room"**
5. You'll be automatically connected to the optimal pod

### View Statistics

1. Navigate to **"View Statistics"** from home page
2. See real-time metrics:
   - Total rooms and participants
   - Per-pod statistics
   - Load distribution

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env` or environment variables in `docker-compose.yml`:

```env
DATABASE_URL=postgresql://livekit_user:livekit_password@postgres:5432/livekit_db
REDIS_URL=redis://redis:6379
LIVEKIT_API_KEY=APIZkrTKsLnHJMp
LIVEKIT_API_SECRET=wHqPfTVVvQKLWZxCqM8T9M5jHp7Kv3qPPH6yJFHrKJYQ3z8CdNwXyH2V4pLm8R7K

# Internal URLs (for backend API calls)
LIVEKIT_POD_1_URL=http://livekit-server-1:7880
LIVEKIT_POD_2_URL=http://livekit-server-2:7880
LIVEKIT_POD_3_URL=http://livekit-server-3:7880

# External URLs (for browser connections)
LIVEKIT_POD_1_EXTERNAL=ws://localhost:7880
LIVEKIT_POD_2_EXTERNAL=ws://localhost:7890
LIVEKIT_POD_3_EXTERNAL=ws://localhost:7900
```

### Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:3001
```

## 📊 API Endpoints

### Room Management

- `POST /api/rooms/` - Create a new room
- `GET /api/rooms/{room_name}` - Get room details
- `POST /api/rooms/token` - Generate access token
- `DELETE /api/rooms/{room_name}` - Delete room
- `GET /api/rooms/{room_name}/replication-status` - Get replication status

### Statistics

- `GET /api/stats/` - Get system statistics
- `GET /api/stats/rooms` - Get all rooms
- `GET /api/stats/participants` - Get all participants

### Health Check

- `GET /health` - Backend health check
- `GET /` - API information

## 🎯 How Horizontal Scalability Works

### 1. Room Creation

When a host creates a room:

- Backend selects a pod using **round-robin algorithm**
- Room is created on the selected **host pod**
- Room metadata is stored in **PostgreSQL**

### 2. Track Replication

After room creation:

- Backend starts **replication bots** for each viewer pod
- Bots subscribe to host tracks on the host pod
- Bots republish tracks to viewer pods
- This enables **horizontal scaling** of viewers

### 3. Viewer Distribution

When a viewer joins:

- Backend queries **Redis** for viewer counts per pod
- Selects pod with **least viewers** (load balancing)
- Generates token for selected pod
- Viewer connects and sees host's tracks

### 4. Scalability Benefits

| Metric             | Single Pod | 3 Pods (This System) |
| ------------------ | ---------- | -------------------- |
| Concurrent Viewers | ~1,000     | ~3,000               |
| Bandwidth          | 100 Mbps   | 300 Mbps             |
| Rooms              | ~33        | ~100                 |

## 🏗️ Project Structure

```
.
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── routes/            # API routes
│   │   │   ├── rooms.py       # Room management endpoints
│   │   │   └── stats.py       # Statistics endpoints
│   │   ├── services/          # Business logic
│   │   │   ├── loadbalancer.py  # Load balancing service
│   │   │   └── replication.py   # Track replication service
│   │   ├── config.py          # Configuration
│   │   ├── database.py        # Database connection
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic schemas
│   │   └── main.py            # FastAPI app
│   ├── alembic/               # Database migrations
│   ├── config/                # LiveKit pod configs
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/                   # React + Vite frontend
│   ├── src/
│   │   ├── pages/             # Page components
│   │   │   ├── Home.tsx       # Landing page
│   │   │   ├── Host.tsx       # Host interface
│   │   │   ├── Viewer.tsx     # Viewer interface
│   │   │   └── Stats.tsx      # Statistics page
│   │   ├── services/          # API client
│   │   │   └── api.ts         # Backend API calls
│   │   ├── App.tsx            # Main app component
│   │   ├── App.css            # Styles
│   │   └── main.tsx           # Entry point
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── docker-compose.yml          # Infrastructure setup
├── ARCHITECTURE.md            # Architecture documentation
└── README.md                  # This file
```

## 🧪 Testing

### Test 1: Single Room, Multiple Viewers

1. Open browser tab 1: Create room as host
2. Open browser tab 2: Join as viewer
3. Open browser tab 3: Join as viewer
4. **Expected**: All viewers see host's video/audio

### Test 2: Load Distribution

1. Check stats page before creating rooms
2. Create 3 different rooms (each from different browser)
3. Check stats page again
4. **Expected**: Rooms distributed across 3 pods

### Test 3: Viewer Distribution

1. Create one room as host
2. Join with 6 viewers (6 different browser tabs)
3. Check stats page
4. **Expected**: ~2 viewers per pod

### Test 4: Track Replication

1. Create room as host
2. Check replication status: `GET /api/rooms/{room_name}/replication-status`
3. **Expected**: Replication bots active for all viewer pods

## 🔒 Production Deployment

### Security Checklist

- [ ] Use HTTPS/WSS in production
- [ ] Generate new LiveKit API keys
- [ ] Use strong database passwords
- [ ] Enable authentication/authorization
- [ ] Configure CORS for specific origins
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Set up SSL certificates

### Performance Optimization

- [ ] Enable TCP fallback for restricted networks
- [ ] Configure TURN servers for NAT traversal
- [ ] Use CDN for static assets
- [ ] Enable Redis persistence
- [ ] Set up database connection pooling
- [ ] Configure pod auto-scaling
- [ ] Monitor memory and CPU usage

### High Availability

- [ ] Deploy pods across multiple availability zones
- [ ] Set up pod health checks and auto-restart
- [ ] Use persistent volumes for recordings
- [ ] Configure database replication
- [ ] Set up Redis Cluster
- [ ] Implement graceful shutdown
- [ ] Add monitoring and alerting

## 📈 Scaling Further

### Adding More Pods

1. Add new pod in `docker-compose.yml`:

```yaml
livekit-server-4:
  image: livekit/livekit-server:latest
  ports:
    - "7910:7880"
  # ... similar config
```

2. Update `backend/app/config.py`:

```python
livekit_pod_4_url: str = "http://livekit-server-4:7880"
livekit_pod_4_external: str = "ws://localhost:7910"
```

3. Restart all services

### Horizontal Backend Scaling

Deploy multiple backend instances behind a load balancer (e.g., Nginx, HAProxy).

### Database Scaling

- Use PostgreSQL read replicas for statistics queries
- Enable Redis Cluster for distributed caching
- Consider TimescaleDB for time-series analytics

## 🐛 Troubleshooting

### Pods not starting

```bash
docker-compose logs livekit-server-1
# Check for port conflicts or configuration errors
```

### Backend connection errors

```bash
# Check if all services are running
docker-compose ps

# Check backend logs
docker-compose logs backend
```

### Frontend can't connect

- Ensure backend is running on port 3001
- Check CORS configuration
- Verify WebRTC ports are not blocked

### No video/audio

- Check browser permissions for camera/microphone
- Verify LiveKit pods are accessible
- Check firewall settings for UDP ports

## 📚 Resources

- [LiveKit Documentation](https://docs.livekit.io/)
- [LiveKit Self-Hosting](https://docs.livekit.io/home/self-hosting/local/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React LiveKit Components](https://docs.livekit.io/guides/room/react/)

## 📝 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

## 💡 Key Features

✅ **3 LiveKit Pods** for horizontal scalability  
✅ **Track Replication** across multiple pods  
✅ **Smart Load Balancing** for optimal distribution  
✅ **Real-time Statistics** dashboard  
✅ **Modern UI** with React + TypeScript  
✅ **Production-Ready** backend with FastAPI  
✅ **Database Persistence** with PostgreSQL  
✅ **Redis Caching** for real-time counters  
✅ **Docker Compose** for easy deployment  
✅ **Comprehensive Documentation**
