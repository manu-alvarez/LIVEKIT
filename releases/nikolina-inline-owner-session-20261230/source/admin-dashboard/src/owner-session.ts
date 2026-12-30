import { AxiosError, type AxiosAdapter, type AxiosResponse } from 'axios';
import { isManagementPath } from './panel-route';

const endpoint='/owner/session';
type Reply={authenticated?:boolean;available?:boolean;status?:number;data?:unknown;error?:string};
const OWNER_MARKER="nikolina-owner-associated";
const knownOwner=()=>{try{return localStorage.getItem(OWNER_MARKER)==="1"}catch{return false}};
function markOwner(v:boolean){try{if(v)localStorage.setItem(OWNER_MARKER,"1");else localStorage.removeItem(OWNER_MARKER)}catch{/* optional non-secret marker */}}
class OwnerUnavailable extends Error {}
async function rpc(value: Record<string,unknown>, signal?: AbortSignal):Promise<Reply> {
 const ctl=new AbortController();const timer=setTimeout(()=>ctl.abort(),12000);const abort=()=>ctl.abort();signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted)ctl.abort();
 try{
  const result=await fetch(endpoint,{method:'POST',credentials:'same-origin',cache:'no-store',redirect:'error',headers:{'Content-Type':'application/json'},body:JSON.stringify(value),signal:ctl.signal});
  const json:Reply=await result.json();
  if(!result.ok&&json.error!=='session_expired'&&json.error!=='pairing_invalid')throw new OwnerUnavailable('Gestión no disponible');
  return json;
 }catch(e){if(signal?.aborted)throw e;throw new OwnerUnavailable('Gestión no disponible')}
 finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
type OwnerState={authenticated:boolean;pairFailed:boolean;unavailable:boolean};
let bootstrap: Promise<OwnerState> | undefined;
// StrictMode or route remount must never consume the same one-time link twice.
export function bootstrapOwner():Promise<OwnerState> {
 if(isManagementPath(window.location.pathname))return Promise.resolve({authenticated:false,pairFailed:false,unavailable:false});
 if(!bootstrap)bootstrap=(async()=>{
   const params=new URLSearchParams(location.hash.slice(1));const pair=params.get('pair');
   if(pair!==null)history.replaceState(history.state,'',location.pathname+location.search);
   let failed=false;
   try {
    if(pair!==null){if(!/^[A-Za-z0-9_-]{43}$/.test(pair))failed=true;else{const claimed=await rpc({action:'claim',token:pair});failed=claimed.authenticated!==true}}
    const status=await rpc({action:'status'});markOwner(status.authenticated===true);return {authenticated:status.authenticated===true&&status.available===true,pairFailed:failed,unavailable:status.authenticated===true&&status.available!==true};
   } catch {return {authenticated:false,pairFailed:false,unavailable:pair!==null||knownOwner()}}
 })();
 return bootstrap;
}
export function retryOwner(){bootstrap=undefined;return bootstrapOwner()}
export async function logoutOwner(){const r=await rpc({action:'logout'});if(r.authenticated!==false)throw new Error('No se pudo cerrar sesión');markOwner(false);bootstrap=Promise.resolve({authenticated:false,pairFailed:false,unavailable:false})}
export const OWNER_EXPIRED_EVENT='nikolina-owner-expired';
export const OWNER_UNAVAILABLE_EVENT='nikolina-owner-unavailable';
export const ownerAdapter:AxiosAdapter=async(config)=>{
 const url=config.url||'';if(!/^\/[A-Za-z0-9/_-]+$/.test(url)||url.startsWith('//'))throw new AxiosError('Ruta inválida',AxiosError.ERR_BAD_REQUEST,config);
 const method=(config.method||'get').toUpperCase();
 const params=new URLSearchParams();
 if(config.params instanceof URLSearchParams)config.params.forEach((v,k)=>params.append(k,v))
 else if(config.params&&typeof config.params==='object')for(const [k,v] of Object.entries(config.params))if(v!==undefined&&v!==null&&['string','number','boolean'].includes(typeof v))params.set(k,String(v));
 let body:unknown;
 if(config.data!==undefined&&config.data!==null){body=typeof config.data==='string'?JSON.parse(config.data):config.data}
 const payload:Record<string,unknown>={action:'api',method,path:'/api'+url,query:params.toString()};
 if(body!==undefined)payload.body=body;
 let envelope:Reply;try{envelope=await rpc(payload,config.signal as AbortSignal|undefined)}catch(e){if(e instanceof OwnerUnavailable)window.dispatchEvent(new Event(OWNER_UNAVAILABLE_EVENT));throw e}
 if(envelope.error==='session_expired'||envelope.authenticated!==true){markOwner(false);window.dispatchEvent(new Event(OWNER_EXPIRED_EVENT));throw new AxiosError('Sesión finalizada',AxiosError.ERR_BAD_REQUEST,config)}
 const status=envelope.status;
 if(typeof status!=='number')throw new AxiosError('Respuesta inválida',AxiosError.ERR_BAD_RESPONSE,config);
 const response:AxiosResponse={data:envelope.data,status,statusText:'',headers:{},config};
 if(status<200||status>=300)throw new AxiosError('Operación no completada',AxiosError.ERR_BAD_RESPONSE,config,undefined,response);
 return response;
}
