# Release: datos públicos reales no sensibles Nikolina

Aplicar source.patch exclusivamente a la base instalada verificada con manifest.json; main LIVEKIT no coincide. Código de generador snapshot sin configuración, credenciales ni datos. Se preserva el frontend original, la lógica de voz y el backend existente. Los bytes del snapshot real, equipo Tailnet, login de titular y configuración de host no se publican en GitHub. Gateway owner y enlaces de voz se versionan por separado. Ver PUBLIC-SNAPSHOT.md.

## Resultado de producción

- Docroot público independiente estático, sin proxy ni credenciales; los dos nuevos JS y la única ruta /app/nikolina-public-snapshot.json se verificaron por SHA externo y se activaron en 24 overrides exactos, sin wildcard. Los dos JS obsoletos iniciales se retiraron de los overrides; versiones de rollback recientes conservadas.
- Fase final sólo reemplazó los dos índices públicos del docroot separado, sin reinicio, 13 HTML públicos 200/SHA exacto y no-store. Navegador emulado iPhone verificó 6/6 Admin y 5/5 Dev con los campos reales no sensibles aprobados, fecha de observación y formularios originales; cero API privada, mutación o desbordamiento.
- LaunchAgent liviano StartInterval 300, primera regeneración de datos reales permitidos (8 mesas, 11 platos/precios, estadísticas agregadas, modelo/estado) en lectura y sustitución atómica confirmada. Ningún nombre/contacto de reservas, identidad/llamada/transcripción, notas, campos libres privados, prompt o URL interna se añade.
- /operaciones y API mantienen 5/5 HEAD 302 en Cloudflare; el acceso owner Tailscale original conserva health 200 y sus dos HTML SHA exactos. La voz invitada original responde 200. No se consultaron datos privados ni se ejecutaron llamadas, inferencias ni operaciones reales en las pruebas.
- El snapshot público se actualiza sin una conexión a IA; si falla una actualización, la UI señala la última copia y su timestamp, no inventa información.
