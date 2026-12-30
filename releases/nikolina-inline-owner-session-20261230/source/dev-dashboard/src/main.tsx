import { SessionGate } from './SessionGate';
import { panelBasename } from './panel-route';
import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { ThemeProvider, CssBaseline } from '@mui/material'
import { darkNeonTheme } from './theme'
import App from './App'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter basename={panelBasename(window.location.pathname)}>
      <ThemeProvider theme={darkNeonTheme}>
        <CssBaseline />
        <SessionGate><App /></SessionGate>
      </ThemeProvider>
    </BrowserRouter>
  </React.StrictMode>
)
