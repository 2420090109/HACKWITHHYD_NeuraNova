import React, {useState} from 'react'
import axios from 'axios'
import ResultView from './components/ResultView'

// Edit BACKEND_URL to point to your deployed backend (Render) when deployed.
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export default function App(){
  const [files, setFiles] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  function onFiles(e){ setFiles(e.target.files) }

  async function submit(){
    if(!files) return alert('Select files')
    const fd = new FormData()
    for(const f of files){ fd.append('file', f) }
    setLoading(true)
    try{
      const res = await axios.post(`${BACKEND_URL}/upload`, fd, { headers: {'Content-Type': 'multipart/form-data'}})
      setResult(res.data)
    }catch(e){
      console.error(e)
      alert('Upload failed — check backend URL and CORS')
    }
    setLoading(false)
  }

  return (<div style={{padding:20,fontFamily:'Arial'}}>
    <h2>AeroAuto Doc Checker — Demo</h2>
    <p>Choose text files (.txt) for fastest local demo. For deployed demo, set BACKEND URL in Vite env.</p>
    <input type="file" multiple onChange={onFiles} />
    <button onClick={submit} disabled={loading} style={{marginLeft:10}}>{loading? 'Working...': 'Upload & Analyze'}</button>
    {result && <ResultView data={result} />}
  </div>)
}
