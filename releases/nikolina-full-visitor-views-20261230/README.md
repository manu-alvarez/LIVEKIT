# Release candidata: interfaces originales públicas completas

Aplicar source.patch exclusivamente a la base instalada de Nikolina indicada mediante hashes en manifest.json, no a main de LIVEKIT (diferente árbol). Fuente exacta modificada en source/, build reproducible con lockfiles de base y Node 22. Revisar VISITOR-VIEWS.md. No se incluyen credenciales, configuraciones privadas, datos, binarios ni sesiones. La versión se verificó offline; el despliegue no se presupone realizado. La entrega conserva la release previa en esta rama.

## Resultado de despliegue (30 de diciembre de 2026)

- Fase 1: se instalaron los dos JS inmutables del manifiesto y se añadieron sólo sus paths a la allowlist estática. Validación Caddy/cloudflared y 26 coincidencias exactas de ingress aprobadas; las rutas privadas y POST no sirven contenido en el listener público. Los índices anteriores permanecieron activos.
- Fase 2: los dos assets devolvieron HTTP 200 y SHA exacto desde un cliente anónimo tras añadir las excepciones públicas específicas. Se reemplazaron los dos índices de forma atómica, sin reinicio. 13/13 URLs HTML públicas (11 vistas y ambas variantes de raíz) 200 y SHA exacto.
- Navegador anónimo: 6/6 vistas Admin y 5/5 Dev con los recursos nuevos exactos; navegación real, formulario original visible, mutaciones deshabilitadas y cero peticiones privadas. La gestión real continúa como opción secundaria autenticada.
- Las dos raíces de gestión y tres endpoints API de verificación conservan HTTP 302 Cloudflare Access mediante HEAD. No se leyeron cuerpos ni datos privados. El acceso original de invitado conserva HTTP 200.
- No se ejecutó voz, inferencia ni operación real. Copias de rollback privadas y las versiones anteriores conservadas.
