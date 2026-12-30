import { SessionGate } from './SessionGate';
import { panelBasename } from './panel-route';
import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { ThemeProvider, CssBaseline } from '@mui/material';
import { theme } from './theme';
import App from './App';

ReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(
    <React.StrictMode>
        <BrowserRouter basename={panelBasename(window.location.pathname)}>
            <ThemeProvider theme={theme}>
                <CssBaseline />
                <SessionGate><App /></SessionGate>
            </ThemeProvider>
        </BrowserRouter>
    </React.StrictMode>
);
