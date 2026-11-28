import {useEffect,useState} from 'react';
export function useRemote<T>(load:(signal:AbortSignal)=>Promise<T>,dependencies:unknown[]){
 const [state,setState]=useState<{data?:T;error?:string;loading:boolean}>({loading:true});
 // dependencies controlled at call site: abort stale requests on slider updates
 useEffect(()=>{const controller=new AbortController();setState(prev=>({...prev,loading:true,error:undefined}));
 load(controller.signal).then(data=>{if(!controller.signal.aborted)setState({data,loading:false})}).catch(e=>{if(!controller.signal.aborted)setState(prev=>({...prev,loading:false,error:String(e.message ?? e)}))});
 return ()=>controller.abort();},dependencies); // eslint-disable-line react-hooks/exhaustive-deps
 return state;
}
