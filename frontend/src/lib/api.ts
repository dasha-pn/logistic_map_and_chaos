/** Shared typed contract. Set VITE_API_URL for a separately deployed FastAPI service. */
const base = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');
export type Pt = {x:number;y:number};
export type Segment = {iteration:number;kind:'vertical'|'horizontal';x1:number;y1:number;x2:number;y2:number};
export type CobwebResult = {r:number;x0:number;steps:number;curve:Pt[];diagonal:Pt[];trajectory:number[];segments:Segment[]};
export type BifurcationResult = {r_min:number;r_max:number;total_points:number;r_values:number[];x_values:number[];interpretation:string};
export type FixedPoint = {x:number;multiplier:number;classification:string;note:string|null};
export type Cycle2 = {exists:boolean;points:number[];multiplier:number|null;classification:string};
export type ValidationSummary = {
  thresholds: {period_losing_stability:number;r:number;method:string;residual:number}[];
  regimes: {r:number;predicted_period:number;observed_period:number|null;matched:boolean;multiplier:number|null;max_return_difference:number|null;status:string}[];
  all_regimes_match:boolean;
  transient:number;tolerance:number;interpretation:string;
};
export type Detection = {period:number|null;[key:string]:unknown};
export type PrecisionResult = {first_threshold_crossing:number|null;samples:{step:number;float32:number;float64:number;absolute_difference:number}[]};
export type TransientResult = {period:number;measurements:{transient:number;max_return_error:number;mean_return_error:number}[]};
async function request<T>(path:string, options?:RequestInit):Promise<T>{
  const res=await fetch(`${base}/api/v1${path}`,options);
  if(!res.ok){const body=await res.json().catch(()=>null);throw new Error(typeof body?.detail==='string'?body.detail:`HTTP ${res.status}`)}
  return res.json() as Promise<T>;
}
const post = <T>(path:string, data:unknown, signal?:AbortSignal) => request<T>(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal});
export const api={
  health:()=>request<{status:string}>('/health'),
  validation:(signal?:AbortSignal)=>request<ValidationSummary>('/research/validation',{signal}),
  fixed:(r:number,signal?:AbortSignal)=>request<{r:number;fixed_points:FixedPoint[]}>(`/fixed-points?r=${r}`,{signal}),
  period2:(r:number,signal?:AbortSignal)=>request<Cycle2>(`/period-2?r=${r}`,{signal}),
  detect:(r:number,signal?:AbortSignal)=>request<Detection>(`/period-detection?r=${r}&transient=3000`,{signal}),
  cobweb:(r:number,x0:number,steps:number,signal?:AbortSignal)=>post<CobwebResult>('/cobweb-explorer',{r,x0,steps,curve_points:401},signal),
  bifurcation:(rMin:number,rMax:number,count:number,transient:number,samples:number,signal?:AbortSignal)=>post<BifurcationResult>('/bifurcation',{r_min:rMin,r_max:rMax,r_count:count,x0:0.271828,transient,samples_per_r:samples},signal),
  precision:(r:number,x0:number,signal?:AbortSignal)=>post<PrecisionResult>('/accuracy/precision',{r,x0,steps:70,threshold:0.01},signal),
  transients:(r:number,period:number,signal?:AbortSignal)=>post<TransientResult>('/accuracy/transients',{r,x0:0.217,period,transients:[10,30,100,300,1000,3000]},signal),
};
