import React, { useEffect, useState } from 'react'
import './ironhud.css'

export default function IronHud(){
  const [connected, setConnected] = useState(false)
  const [events, setEvents] = useState<any[]>([])
  const [transcript, setTranscript] = useState('')
  const [pulseMode, setPulseMode] = useState<'idle' | 'processing'>('idle')
  const [isFlickering, setIsFlickering] = useState(false)

  useEffect(()=>{
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/events')
    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)
    ws.onmessage = (m) => { 
        try { 
            const j = JSON.parse(m.data)
            setEvents(s => [j, ...s].slice(0, 20))
            
            if (j.type === 'system_state') {
                setPulseMode(j.mode)
            } else if (j.type === 'flicker') {
                setIsFlickering(true)
                setTimeout(() => setIsFlickering(false), 500)
            } else if (j.text) {
                setTranscript(j.text)
            } else if (j.pattern) {
                setTranscript(`SIGNAL: ${j.pattern.toUpperCase()}`)
            }
        } catch(e) {} 
    }
    return () => ws.close()
  },[])

  return (
    <div className={`ironhud-root ${isFlickering ? 'flicker' : ''}`}>
      <div className="top">J.A.R.V.I.S. <span className={connected ? 'on' : 'off'}>{connected ? '●' : '○'}</span></div>
      <div className="center">
        <div className={`reticle-container pulse-${pulseMode}`}>
            <div className="reticle"/>
            <div className="reticle-inner"/>
        </div>
        <div className="text">{transcript || 'SYSTEMS STANDBY'}</div>
      </div>
      <div className="events">
        {events.map((e,i)=>(
            <div key={i} className="evt">
                <span className="evt-type">{e.type || 'SIGNAL'}:</span> {JSON.stringify(e)}
            </div>
        ))}
      </div>
    </div>
  )
}
