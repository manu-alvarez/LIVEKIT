import type { ReactNode } from 'react';
import { Alert, Box, Button } from '@mui/material';
import { useLocation } from 'react-router-dom';
import { publicMode, managementHref } from '../panel-route';

// The original pages always mount. Public-mode effects never fetch private data;
// the API client independently refuses all requests outside the protected prefix.
export function ProtectedArea({ children }: { title: string; description: string; children: ReactNode }) {
    const location = useLocation();
    if (!publicMode) return <>{children}</>;
    return <Box>
        <Alert severity="info" variant="outlined" sx={{ mb: 3 }} action={<Button component="a" href={managementHref(location.pathname)} color="inherit" size="small">Gestionar datos reales</Button>}>
            Vista pública del panel original. Los registros y la configuración real no se cargan. Los formularios son borradores locales, no se guardan ni ejecutan operaciones. No introduzcas datos personales.
        </Alert>
        {children}
    </Box>;
}
