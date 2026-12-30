import { useEffect, useState } from 'react';
import { publicMode } from './panel-route';

export type PublicSnapshot = {
 observed_at: string;
 aggregate: {reservations_total:number;reservations_today:number;reservations_next_7_days:number;guests_today:number;cancellations_today:number;total_calls:number;total_tables:number};
 table_directory: {table_number:number;capacity:number;is_active:boolean}[];
 menu_directory: {name:string;category:string;price:number;is_available:boolean;is_daily_special:boolean}[];
 technical: {architecture:string|null;provider:string|null;model:string|null;worker_health_verified:boolean};
};
const aggregateKeys = ['reservations_total','reservations_today','reservations_next_7_days','guests_today','cancellations_today','total_calls','total_tables'] as const;
const safeLabel = (v: unknown): v is string => typeof v==='string' && v.length>0 && v.length<=120 && !/[\x00-\x1f\x7f<>]|https?:\/\/|www\.|[^\s@]+@[^\s@]+\.[a-z]{2,}|\+?\d(?:[ -]?\d){6,}/i.test(v);
const integer = (v: unknown): v is number => typeof v==='number' && Number.isSafeInteger(v) && v>=0;
const number = (v: unknown): v is number => typeof v==='number' && Number.isFinite(v) && v>=0 && v<=10000;
function validate(input: unknown): PublicSnapshot {
 if (!input || typeof input!=='object') throw new Error('invalid public snapshot');
 const d=input as Record<string,unknown>;
 if(d.schema!=='nikolina-public-observation-v1'||typeof d.observed_at!=='string'||!Number.isFinite(Date.parse(d.observed_at)))throw new Error('invalid public snapshot');
 if(!d.aggregate||typeof d.aggregate!=='object'||!Array.isArray(d.table_directory)||!Array.isArray(d.menu_directory)||!d.technical||typeof d.technical!=='object')throw new Error('invalid public snapshot');
 const a=d.aggregate as Record<string,unknown>;const aggregate=Object.fromEntries(aggregateKeys.map(k=>{if(!integer(a[k]))throw new Error('invalid aggregate');return [k,a[k]]})) as PublicSnapshot['aggregate'];
 const table_directory=d.table_directory.map(t=>{if(!t||!integer(t.table_number)||!integer(t.capacity)||typeof t.is_active!=='boolean')throw new Error('invalid public table');return {table_number:t.table_number,capacity:t.capacity,is_active:t.is_active}});
 const menu_directory=d.menu_directory.map(t=>{if(!t||!safeLabel(t.name)||!safeLabel(t.category)||!number(t.price)||typeof t.is_available!=='boolean'||typeof t.is_daily_special!=='boolean')throw new Error('invalid public menu');return {name:t.name,category:t.category,price:t.price,is_available:t.is_available,is_daily_special:t.is_daily_special}});
 const t=d.technical as Record<string,unknown>;const technical={architecture:safeLabel(t.architecture)?t.architecture:null,provider:safeLabel(t.provider)?t.provider:null,model:safeLabel(t.model)?t.model:null,worker_health_verified:t.worker_health_verified===true};
 return {observed_at:d.observed_at,aggregate,table_directory,menu_directory,technical};
}
let pending: Promise<PublicSnapshot> | undefined;
let fetchedAt=0;
function loadSnapshot() {
 if(!publicMode)return Promise.reject(new Error('not visitor'));
 if(!pending||Date.now()-fetchedAt>60_000) {fetchedAt=Date.now();pending=fetch('/app/nikolina-public-snapshot.json',{credentials:'omit',cache:'no-store',redirect:'error'}).then(r=>{if(!r.ok)throw new Error('snapshot unavailable');return r.json()}).then(validate).catch(e=>{pending=undefined;throw e});}
 return pending;
}
export function usePublicSnapshot() {
 const [data,setData]=useState<PublicSnapshot|null>(null);
 const [failed,setFailed]=useState(false);
 useEffect(()=>{if(!publicMode)return;let active=true;const refresh=()=>loadSnapshot().then(v=>{if(active){setData(v);setFailed(false)}}).catch(()=>{if(active)setFailed(true)});refresh();const timer=setInterval(refresh,300_000);return ()=>{active=false;clearInterval(timer)}},[]);
 const stale=!!data && (failed||Date.now()-Date.parse(data.observed_at)>15*60*1000||Date.parse(data.observed_at)>Date.now()+60*1000);
 return {data,failed,stale};
}
