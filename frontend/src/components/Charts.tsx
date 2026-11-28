import {useEffect,useRef} from 'react';
import type {Pt,Segment} from '../lib/api';
const P=40, W=760,H=395;
const X=(x:number,min=0,max=1)=>P+(x-min)/(max-min)*(W-2*P);
const Y=(y:number,min=0,max=1)=>H-P-(y-min)/(max-min)*(H-2*P);
const path=(pts:Pt[])=>pts.map((p,i)=>`${i?'L':'M'}${X(p.x).toFixed(2)} ${Y(p.y).toFixed(2)}`).join(' ');
function Axes({xMin=0,xMax=1,yMin=0,yMax=1,xLabel='xₙ',yLabel='xₙ₊₁'}:{xMin?:number;xMax?:number;yMin?:number;yMax?:number;xLabel?:string;yLabel?:string}){
 return <g><rect x={P} y={P} width={W-2*P} height={H-2*P} fill="#111d30" stroke="#2a3c55" />{Array.from({length:5},(_,i)=><g key={i}><line x1={P+i*(W-2*P)/4} y1={P} x2={P+i*(W-2*P)/4} y2={H-P} stroke="#24344c" strokeDasharray="3 7"/><line x1={P} y1={P+i*(H-2*P)/4} x2={W-P} y2={P+i*(H-2*P)/4} stroke="#24344c" strokeDasharray="3 7"/><text x={P+i*(W-2*P)/4} y={H-P+20} fontSize="12" fill="#9cafc5" textAnchor="middle">{(xMin+i*(xMax-xMin)/4).toFixed(2)}</text><text x={P-10} y={H-P-i*(H-2*P)/4+4} fontSize="12" fill="#9cafc5" textAnchor="end">{(yMin+i*(yMax-yMin)/4).toFixed(2)}</text></g>)}<text x={W/2} y={H-5} fill="#9cafc5" fontSize="13" textAnchor="middle">{xLabel}</text><text x="15" y="21" fill="#9cafc5" fontSize="13">{yLabel}</text></g>;
}
export function CobwebChart({curve,diagonal,segments,visible}:{curve:Pt[];diagonal:Pt[];segments:Segment[];visible:number}){
 return <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Cobweb diagram of the logistic map" className="chart"><Axes/><path d={path(curve)} fill="none" stroke="#6fa6ff" strokeWidth="2.5"/><path d={path(diagonal)} fill="none" stroke="#8194aa" strokeWidth="1.6" strokeDasharray="7 6"/>{segments.filter(s=>s.iteration<visible).map((s,i)=><line key={i} x1={X(s.x1)} y1={Y(s.y1)} x2={X(s.x2)} y2={Y(s.y2)} stroke="#f4b76b" strokeWidth="1.8" opacity=".95"/>)}<circle cx={X(segments[0]?.x1??0)} cy={Y(segments[0]?.y1??0)} r="5" fill="#f4b76b"/></svg>
}
export function LineChart({points,color='#65d6c1',xMin,xMax,yMin,yMax,xLabel='Iteration n',yLabel='Value',logScale=false}:{points:Pt[];color?:string;xMin?:number;xMax?:number;yMin?:number;yMax?:number;xLabel?:string;yLabel?:string;logScale?:boolean}){
 const cleaned=points.filter(p=>Number.isFinite(p.x)&&Number.isFinite(p.y));const a=xMin??Math.min(0,...cleaned.map(p=>p.x));const b=xMax??Math.max(1,...cleaned.map(p=>p.x));const toY=(v:number)=>logScale?Math.log10(Math.max(v,1e-16)):v;
 const lo=yMin??Math.min(0,...cleaned.map(p=>toY(p.y)));const hi=yMax??Math.max(1,...cleaned.map(p=>toY(p.y)));
 return <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Trajectory or accuracy plot" className="chart"><Axes xMin={a} xMax={b} yMin={lo} yMax={hi} xLabel={xLabel} yLabel={logScale?`log10 ${yLabel}`:yLabel}/><polyline fill="none" stroke={color} strokeWidth="2.2" strokeLinejoin="round" points={cleaned.map(p=>`${X(p.x,a,b)},${Y(toY(p.y),lo,hi)}`).join(' ')}/></svg>
}
export function BifurcationCanvas({rValues,xValues,rMin,rMax}:{rValues:number[];xValues:number[];rMin:number;rMax:number}){
 const ref=useRef<HTMLCanvasElement>(null);
 useEffect(()=>{const canvas=ref.current;if(!canvas)return;const ratio=window.devicePixelRatio||1;const w=900,h=480;canvas.width=w*ratio;canvas.height=h*ratio;const ctx=canvas.getContext('2d');if(!ctx)return;ctx.scale(ratio,ratio);ctx.fillStyle='#111d30';ctx.fillRect(0,0,w,h);ctx.strokeStyle='#283c55';ctx.lineWidth=1;const left=54,right=22,top=22,bottom=44;
 for(let i=0;i<5;i++){const x=left+i*(w-left-right)/4;const y=top+i*(h-top-bottom)/4;ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,h-bottom);ctx.moveTo(left,y);ctx.lineTo(w-right,y);ctx.stroke()}
 ctx.fillStyle='rgba(106,208,201,.46)';for(let i=0;i<rValues.length;i++){const x=left+(rValues[i]-rMin)/(rMax-rMin)*(w-left-right);const y=h-bottom-xValues[i]*(h-top-bottom);ctx.fillRect(x,y,1.05,1.05)}
 ctx.fillStyle='#a1b5ca';ctx.font='14px system-ui';ctx.textAlign='center';for(let i=0;i<5;i++){ctx.fillText((rMin+i*(rMax-rMin)/4).toFixed(3),left+i*(w-left-right)/4,h-15)}ctx.fillText('Growth parameter r',w/2,h-2);ctx.textAlign='right';for(let i=0;i<5;i++){ctx.fillText((i/4).toFixed(2),left-10,h-bottom-i*(h-top-bottom)/4+5)}
 const marks=[{r:3,name:'3'},{r:1+Math.sqrt(6),name:'3.4495'},{r:3.54409036,name:'3.5441'},{r:3.56440727,name:'3.5644'}];ctx.textAlign='left';ctx.font='12px system-ui';for(const mark of marks){if(mark.r<rMin||mark.r>rMax)continue;const x=left+(mark.r-rMin)/(rMax-rMin)*(w-left-right);ctx.beginPath();ctx.strokeStyle='rgba(245,183,107,.8)';ctx.setLineDash([4,5]);ctx.moveTo(x,top);ctx.lineTo(x,h-bottom);ctx.stroke();ctx.setLineDash([])}
 },[rValues,xValues,rMin,rMax]);
 return <canvas ref={ref} className="chart canvas-chart" role="img" aria-label="Bifurcation diagram using computed points"/>;
}
