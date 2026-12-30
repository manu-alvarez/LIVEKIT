import type { ReactNode } from 'react';
import { Box, Button, Paper, Typography } from '@mui/material';
import { LockOutlined } from '@mui/icons-material';
import { useLocation } from 'react-router-dom';
import { isManagementPath, managementHref } from '../panel-route';

// The original private pages must never mount on the public prefix. The
// management path is authenticated by Cloudflare Access before serving HTML.
export function ProtectedArea({ title, description, children }: { title: string; description: string; children: ReactNode }) {
    const location = useLocation();
    if (isManagementPath(window.location.pathname)) return <>{children}</>;
    return <Box>
        <Typography variant="h5" component="h1" gutterBottom sx={{ fontWeight: 800 }}>{title}</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>{description}</Typography>
        <Paper sx={{ p: { xs: 2, sm: 3 }, maxWidth: 680, borderRadius: '14px' }}>
            <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}><LockOutlined /> Acceso a datos y operaciones</Typography>
            <Typography color="text.secondary" sx={{ my: 2 }}>Navega libremente por el panel original. Abre la gestión autenticada para consultar datos reales o ejecutar operaciones. No se cargan ni se simulan datos privados en esta vista pública.</Typography>
            <Button component="a" href={managementHref(location.pathname)} variant="contained">Abrir gestión autenticada</Button>
        </Paper>
    </Box>;
}
