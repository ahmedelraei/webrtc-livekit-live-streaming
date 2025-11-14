import { Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import Host from './pages/Host';
import Viewer from './pages/Viewer';
import Stats from './pages/Stats';
import './App.css';

function App() {
  return (
    <div className="app">
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/host" element={<Host />} />
        <Route path="/viewer" element={<Viewer />} />
        <Route path="/stats" element={<Stats />} />
      </Routes>
    </div>
  );
}

export default App;

