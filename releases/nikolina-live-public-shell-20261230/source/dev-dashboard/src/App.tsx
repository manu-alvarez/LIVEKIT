import { ProtectedArea } from './components/ProtectedArea';
import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import PromptStudio from './pages/PromptStudio'
import Pipeline from './pages/Pipeline'
import Tools from './pages/Tools'
import VAD from './pages/VAD'
import Status from './pages/Status'

export default function App() {
  return (
    <Routes>

     <Route path="/" element={<Layout />}>
       <Route index element={<ProtectedArea title="Prompt Studio" description="Consulta y edita las instrucciones reales del agente."><PromptStudio /></ProtectedArea>} />
       <Route path="pipeline" element={<ProtectedArea title="Pipeline" description="Consulta y configura el pipeline real del agente."><Pipeline /></ProtectedArea>} />
       <Route path="tools" element={<ProtectedArea title="Tools" description="Consulta las herramientas del agente y sus requisitos."><Tools /></ProtectedArea>} />
       <Route path="vad" element={<ProtectedArea title="VAD Settings" description="Consulta y ajusta la detección de voz."><VAD /></ProtectedArea>} />
       <Route path="status" element={<ProtectedArea title="System Status" description="Consulta el estado y registros reales del sistema."><Status /></ProtectedArea>} />
     </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
