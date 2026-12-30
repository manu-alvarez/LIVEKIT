import type { LLMConfig, PipelineConfig, PipelineCatalogResponse, AgentStatusResponse } from './api';
// Public snapshot: only the verified non-sensitive runtime type/model and health
// result observed on 30 Dec 2026. Never query runtime/private APIs in visitor mode.
export const publicProfile = {provider:'Gemini', model:'gemini-3.1-flash-live-preview', architecture:'realtime', health:'HTTP 200 verificado', checkedAt:'30/12/2026 · 19:35 UTC'} as const;
// These independent in-memory drafts are form starting values, never runtime claims.
export const draftConfig = (): LLMConfig => ({id:-1, model_name:publicProfile.model, voice:'', temperature:0.5, system_prompt:'', enable_internet_search:0, vad_sensitivity:0.5, turn_detection_mode:'server', max_call_duration_minutes:0, updated_at:''});
export const draftPipelines = (): PipelineConfig[] => (['realtime','modular'] as const).map((architecture,index)=>({id: -index-1, name:'Borrador local · '+architecture, architecture, llm_provider:'', llm_model:null, llm_base_url:null, llm_temperature:0.5, stt_provider:'', stt_model:'', stt_language:'es', tts_provider:'', tts_voice:'', tts_speed:1, tts_server_url:null, realtime_provider:'', realtime_model:null, realtime_voice:null, is_active:0, created_at:'', updated_at:''}));
export const draftCatalog = (): PipelineCatalogResponse => ({llm:{providers:['gemini','ollama','openai'],models:[]},stt:{providers:['google-stt','faster-whisper','openai'],urls:{}},tts:{providers:['google-tts','kokoro','openai'],urls:{}},realtime:{providers:['gemini'],models:[]}});
export const undisclosedStatus = (): AgentStatusResponse => ({status:publicProfile.health,uptime_seconds:0,sessions_today:0,last_call:'',model:'',voice:'',active_pipeline:'',metrics:{cpu:0,memory:{used:0,total:0},active_sessions:0,latency:0}});

// These names are supported by the installed provider factory, not live status.
export const undisclosedProviders = () => ({gemini:{available:false},ollama:{available:false},kokoro:{available:false},faster_whisper:{available:false}});
