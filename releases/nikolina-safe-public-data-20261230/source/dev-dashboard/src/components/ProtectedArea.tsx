import { usePublicSnapshot } from '../public-snapshot';
import type { ReactNode } from 'react';
import { Alert, Box } from '@mui/material';
import { publicMode } from '../panel-route';

// The original pages always mount. Public-mode effects never fetch private data;
// the API client independently refuses all requests outside the protected prefix.
export function ProtectedArea({ children }: { title: string; description: string; children: ReactNode }) {
    const { data, failed, stale } = usePublicSnapshot();
    if (!publicMode) return <>{children}</>;
    return <Box>
        <Alert severity="info" variant="outlined" sx={{ mb: 3 }}>
            Vista pública del panel original. {data ? `Datos reales no sensibles observados: ${new Date(data.observed_at).toLocaleString('es-ES')}${stale ? ' (copia desactualizada)' : ''}.` : failed ? 'Copia pública no disponible; no se muestran datos inventados.' : 'Consultando copia pública…'} Los registros personales, prompts y operaciones reales no se exponen aquí. Los formularios públicos no guardan cambios.
        </Alert>
        {children}
    </Box>;
}
