# Release candidata: paneles Nikolina directos, sin CTA de login

Aplicar source.patch exclusivamente a la base instalada verificada con los hashes del manifiesto, no al árbol principal LIVEKIT (diferente). Fuente exacta modificada en source/, build reproducible con lockfiles de base y Node 22. Revisar PUBLIC-DIRECT.md. Alias map explícito de 22 rutas, no wildcard. No se incluyen credenciales, configuraciones privadas, datos, binarios ni sesiones. Las versiones anteriores se conservan.

## Resultado de producción

Cloudflare Access admite hasta 25 overrides. La aplicación conserva 23 paths públicos exactos: 17 anteriores, los dos nuevos JS y exclusivamente las cuatro raíces históricas /gestion/admin-dashboard, /gestion/admin-dashboard/, /gestion/dev-dashboard y /gestion/dev-dashboard/. El listener aislado contiene los 22 alias exactos del manifiesto, pero los otros 18 no tienen override público externo y siguen bajo Access. Se descartó la variante wildcard de carpetas. Nunca abrir /operaciones ni /api.

- Comprobación HTTP con UA Safari iPhone: 2 JS externos SHA exactos, 4 raíces históricas redirigen por 302 fijo a /app correspondiente sin query ni login Cloudflare, 13 HTML públicos 200/SHA exacto y Cache-Control no-store.
- Navegador aislado emulando iPhone: 6/6 Admin y 5/5 Dev vistas originales, histórica raíz→público, formulario original local, ningún error de configuración/CTA de login/desbordamiento horizontal; 0 peticiones privadas. Dev muestra únicamente snapshot de modelo/proveedor/arq/health constatado, sin prompt ni registros.
- 8/8 rutas privadas/no-listadas conservan HTTP 302 de Cloudflare Access mediante HEAD; incluye ambos nuevos /operaciones, tres API y tres históricas no autorizadas. No se leyeron cuerpos privados. Invitado original HTTP 200.
- Sólo los dos índices se reemplazaron de forma atómica en la fase final, sin reinicio. Backups privados exactos y versiones anteriores conservados. No se ejecutó voz, inferencia ni mutación real.

Acceso público: https://nikolina-gestion.msbross.me/app/admin-dashboard/ y https://nikolina-gestion.msbross.me/app/dev-dashboard/.
