import { ProtectedArea } from './components/ProtectedArea';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Reservations from './pages/Reservations';
import Tables from './pages/Tables';
import Settings from './pages/Settings';
import Calls from './pages/Calls';
import MenuPage from './pages/MenuPage';

function App() {
    return (
        <Routes>

          <Route path="/" element={<Layout />}>
              <Route index element={<ProtectedArea title="Dashboard" description="Consulta los indicadores operativos del restaurante."><Dashboard /></ProtectedArea>} />
              <Route path="reservations" element={<ProtectedArea title="Reservas" description="Consulta y gestiona las reservas reales."><Reservations /></ProtectedArea>} />
              <Route path="tables" element={<ProtectedArea title="Mesas" description="Consulta y configura las mesas del restaurante."><Tables /></ProtectedArea>} />
              <Route path="menu" element={<ProtectedArea title="Carta" description="Consulta y actualiza la carta del restaurante."><MenuPage /></ProtectedArea>} />
              <Route path="calls" element={<ProtectedArea title="Llamadas IA" description="Consulta el historial real de llamadas."><Calls /></ProtectedArea>} />
              <Route path="settings" element={<ProtectedArea title="Configuración" description="Accede a las preferencias de gestión del restaurante."><Settings /></ProtectedArea>} />
          </Route>
        </Routes>
    );
}

export default App;
