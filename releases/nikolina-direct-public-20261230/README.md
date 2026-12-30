# Release candidata: paneles Nikolina directos, sin CTA de login

Aplicar source.patch exclusivamente a la base instalada verificada con los hashes del manifiesto, no al árbol principal LIVEKIT (diferente). Fuente exacta modificada en source/, build reproducible con lockfiles de base y Node 22. Revisar PUBLIC-DIRECT.md. Alias map explícito de 22 rutas, no wildcard. No se incluyen credenciales, configuraciones privadas, datos, binarios ni sesiones. Las versiones anteriores se conservan.
