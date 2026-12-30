import { useEffect, useState, type ReactNode } from 'react';
import { Alert, Box, Button, Typography } from '@mui/material';
import { bootstrapOwner, retryOwner, logoutOwner, OWNER_EXPIRED_EVENT, OWNER_UNAVAILABLE_EVENT } from './owner-session';
import { isManagementPath, setInlineOwner } from './panel-route';

// Keep one original URL and one original component tree. Owner state switches the
// existing pages from public observations to their real API, without URL change.
export function SessionGate({children}:{children:ReactNode}){
 const legacy=isManagementPath(window.location.pathname);
 const [owner,setOwner]=useState(false),[epoch,setEpoch]=useState(0),[notice,setNotice]=useState(''),[offline,setOffline]=useState(false);
 function change(value:boolean){setInlineOwner(value);setOwner(value);setEpoch(e=>e+1)}
 useEffect(()=>{
  if(legacy)return;
  let active=true;
  const expired=()=>{change(false);setOffline(false);setNotice('Sesión cerrada. La vista pública sigue disponible.')};
  const unavailable=()=>{change(false);setOffline(true);setNotice('Gestión temporalmente no disponible. Tu asociación sigue guardada; la vista pública continúa disponible.')};
  bootstrapOwner().then(({authenticated,pairFailed,unavailable:down})=>{if(active){if(authenticated)change(true);if(pairFailed)setNotice('El enlace de asociación no es válido o ha caducado.');if(down)unavailable() }});
  window.addEventListener(OWNER_EXPIRED_EVENT,expired);window.addEventListener(OWNER_UNAVAILABLE_EVENT,unavailable);
  return ()=>{active=false;window.removeEventListener(OWNER_EXPIRED_EVENT,expired);window.removeEventListener(OWNER_UNAVAILABLE_EVENT,unavailable)};
 },[legacy]);
 async function close(){try{await logoutOwner();change(false);setOffline(false);setNotice('Sesión cerrada.')}catch{setNotice('No se pudo cerrar la sesión. Inténtalo de nuevo.')}}
 async function retry(){const result=await retryOwner();if(result.authenticated){change(true);setOffline(false);setNotice('')}else if(!result.unavailable){setOffline(false);setNotice('La asociación ya no está disponible.')}}
 return <>
   {owner&&<Box sx={{display:'flex',justifyContent:'center',alignItems:'center',gap:2,p:1,flexWrap:'wrap',borderBottom:'1px solid rgba(212,175,55,.25)'}}><Typography variant="caption" color="success.main">Gestión real · dispositivo asociado</Typography><Button size="small" onClick={close}>Cerrar sesión</Button></Box>}
   {notice&&<Alert severity="info" action={offline?<Button size="small" color="inherit" onClick={retry}>Reintentar</Button>:undefined} onClose={()=>setNotice('')}>{notice}</Alert>}
   <Box key={epoch}>{children}</Box>
 </>;
}
