# Release desplegada: una sola interfaz Nikolina, sesión owner inline

Aplicar source.patch exclusivamente a la base instalada de Nikolina verificada con manifest.json; main LIVEKIT no coincide. Delta fuente original, gateway separado, backend cliente exacto y tests sintéticos. Ninguna configuración privada, usuario real, token, cookie, clave, base de datos o datos de usuario se incluye. Consultar INLINE-OWNER.md para arquitectura, plan de corte, pruebas y límites.

## Verificación de producción (2026-12-30)

- Dos entradas originales de Admin y Dev actualizadas atómicamente; 13 rutas HTML devolvieron 200 con hash exacto y no-store. Los dos assets se verificaron por hash antes del corte.
- RPC único `/owner/session`: POST anónimo status false; petición API sin sesión 401; GET 404; origen externo 403; query inesperada 404. Sin bypass de `/api` ni `/operaciones`: cinco HEAD independientes conservan 302 de Access.
- Chrome limpio iPhone: 11/11 vistas originales accesibles, datos públicos reales, formularios sólo lectura sin sesión, sin consultas privadas ni errores JS. Snapshot público, voz y acceso de recuperación por propietario se conservaron.
- La asociación de dispositivo se verifica con una prueba sintética separada (expiración, replay, persistencia, revocación, logout y mock de escritura). Producción no fue sometida a mutaciones, lectura de registros privados, voz ni inferencias; la asociación del navegador real corresponde al propietario.
- Los 25 overrides son exactos, sin comodines adicionales; una única nueva ruta RPC, dos nuevos JS y sustitución de dos hashes obsoletos. No se incluyen parámetros de producción ni el archivo de asociación.
