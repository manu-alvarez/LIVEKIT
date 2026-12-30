# Nikolina: release del frontend original desplegado
30 de diciembre de 2026.

Esta entrega separada documenta una adaptación del frontend original que estaba en producción. No sustituye el árbol principal de LIVEKIT, no introduce credenciales y no contiene bases de datos, configuraciones privadas ni binarios. La base instalada había evolucionado de forma independiente de main; no se debe aplicar este parche directamente a main. Para reconstruir, usar **la base instalada original** comprobada con los hashes de todos sus archivos en manifest.json; aplicar source.patch en una copia limpia de esa base, comprobar los hashes de los nueve archivos y ejecutar npm ci + npm run build dentro de admin-dashboard y dev-dashboard con Node 22. Comparar las cuatro salidas del build con el manifiesto. El parche no es una copia completa de la base original; se conserva aparte para no divulgar archivos no auditados.

## Arquitectura comprobada
- Ambos paneles originales en /app/admin-dashboard/ y /app/dev-dashboard/ muestran navegación y una acción “Abrir gestión autenticada”. No montan páginas privadas ni consultan API. La acción navega a /gestion/{admin-dashboard,dev-dashboard}/<ruta> y usa la autorización existente de Cloudflare Access.
- Un listener exclusivamente estático, de loopback y sin proxy, acepta sólo GET y HEAD de quince paths exactos (ambos roots con/sin barra, rutas de navegación canónicas y dos JS con hash); todo lo demás devuelve 404. La regla de túnel que coincide por hostname y regex de ruta anclada dirige exclusivamente esos paths a ese listener. El listener no tiene posibilidad de contactar servicios privados.
- La regla de túnel original del host se conserva con JWT de Access obligatorio y su destino privado original. No se modifican proxy, backend, API, roles, bases de datos, secretos ni autenticación. Nunca incluir /gestion, /api, /cdn-cgi/access ni rutas comodín en las excepciones públicas. Las excepciones de Access contienen exactamente los mismos quince paths.
- Las configuraciones reales de Caddy y del túnel viven exclusivamente en el servidor; se preservaron copias exactas privadas fuera del docroot. El procedimiento restaura ambas configuraciones originales de forma atómica si falla la validación. No se publica ninguna configuración del host.

## Verificación de producción
- Caddy validate + cloudflared ingress validate: PASS; 25 coincidencias de routing comprobadas.
- Listener aislado: 15 GET con hashes exactos; 15 HEAD; paths privados/desconocidos y POST rechazados 404.
- Externo sin autenticar: 15/15 públicos 200 y SHA exacto. Los dos paneles abrieron en navegador sin sesión; CTA apuntó a gestión protegida y ninguna petición API fue realizada.
- HEAD de ambas raíces /gestion y /api/login, /api/reservations, /api/dev/llm-config: los cinco siguen devolviendo 302 Cloudflare Access. No se leyeron registros ni cuerpos privados.
- El host compartido api.msbross.me mantuvo la respuesta previa 404 en /health (no se considera un healthcheck funcional) y el acceso original de invitado Nikolina siguió respondiendo 200.
- No se hicieron llamadas de IA, voz, ni operaciones privadas.
