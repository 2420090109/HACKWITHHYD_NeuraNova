import React from 'react'

export default function ResultView({data}){
  return (
    <div style={{marginTop:20}}>
      <h3>Uploaded docs</h3>
      <ul>{data.docs.map((d,i)=>(<li key={i}>{d}</li>))}</ul>
      <h3>LLM Analysis (or demo rule-based)</h3>
      <pre style={{whiteSpace:'pre-wrap', background:'#f7f7f7', padding:10}}>{JSON.stringify(data.analysis, null, 2)}</pre>
    </div>
  )
}
