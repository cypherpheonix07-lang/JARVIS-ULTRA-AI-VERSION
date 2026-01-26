import React, { useEffect, useState, useRef } from 'react'
import './ironhud.css'

export default function IronHud() {
  const [connected, setConnected] = useState(false)
  const [telemetry, setTelemetry] = useState<any>({
    cpu: 0, ram: 0,
    date: { month: 'JANUARY', day: '01', time: '00:00:00' }
  })
  const [transcript, setTranscript] = useState('')
  const [events, setEvents] = useState<any[]>([])
  const [pulseMode, setPulseMode] = useState<'idle' | 'processing'>('idle')
  const [isFlickering, setIsFlickering] = useState(false)
  
  const wsRef = useRef<WebSocket | null>(null)
  const cpuRef = useRef<HTMLDivElement>(null)
  const ramRef = useRef<HTMLDivElement>(null)
  const progressArcRef = useRef<SVGPathElement>(null)
  const ethicRef = useRef<SVGCircleElement>(null)
  const decisionRef = useRef<SVGCircleElement>(null)
  const particleContainerRef = useRef<HTMLDivElement>(null)

  const connect = () => {
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/events')
    wsRef.current = ws

    ws.onopen = () => setConnected(true)
    ws.onclose = () => {
      setConnected(false)
      setTimeout(connect, 3000) // Auto-reconnect
    }

    ws.onmessage = (m) => {
      try {
        const j = JSON.parse(m.data)
        if (j.type === 'telemetry') {
          setTelemetry(j)
          if (cpuRef.current) cpuRef.current.style.width = `${j.cpu}%`
          if (ramRef.current) ramRef.current.style.width = `${j.ram}%`
          if (progressArcRef.current) {
            const offset = 408 - (408 * j.cpu / 100);
            progressArcRef.current.style.strokeDashoffset = `${offset}`;
          }
          if (decisionRef.current) {
            decisionRef.current.style.strokeDashoffset = `${282 - (282 * j.ram / 100)}`;
          }
          if (ethicRef.current) {
            ethicRef.current.style.opacity = `${0.3 + (0.7 * j.cpu / 100)}`;
          }
        } else if (j.type === 'system_state') {
          setPulseMode(j.mode)
        } else if (j.type === 'flicker') {
          setIsFlickering(true)
          setTimeout(() => setIsFlickering(false), 500)
        } else if (j.text) {
          setTranscript(j.text)
        } else if (j.type === 'transcription') {
          setTranscript(j.text)
        }
        
        if (j.type !== 'telemetry') {
          setEvents((s) => [j, ...s].slice(0, 15))
        }
      } catch (e) {}
    }
  }

  useEffect(() => {
    connect()
    
    // Initialize Particles
    if (particleContainerRef.current) {
      const particles = particleContainerRef.current.querySelectorAll('.particle')
      particles.forEach((p: any) => {
        p.style.left = `${Math.random() * 100}%`
        p.style.top = `${Math.random() * 100}%`
        p.style.animationDelay = `${Math.random() * 5}s`
      })
    }

    return () => wsRef.current?.close()
  }, [])

  return (
    <div className={`ironhud-root ${isFlickering ? 'flicker' : ''}`}>
      
      {/* Top Left: Date Widget */}
      <div className="left-wing">
        <div className="date-widget">
          <div className="month-text">{telemetry.date.month}</div>
          <div className="day-text">{telemetry.date.day}</div>
        </div>
        <div className="side-bars">
          <div className="bar-item"><div ref={cpuRef} className="bar-fill cpu-fill" /></div>
          <div className="bar-item"><div ref={ramRef} className="bar-fill ram-fill" /></div>
          <div className="energy-cap">SYS ENERGY CAP: 88%</div>
        </div>
      </div>

      {/* Top Right: Arc Reactor Widget */}
      <div className="right-wing">
        <div className="arc-widget" />
        <div className="metric-list">
          <div className="metric-row">CPU LOAD <span className="metric-val">{telemetry.cpu}%</span></div>
          <div className="metric-row">MEM USAGE <span className="metric-val">{telemetry.ram}%</span></div>
          <div className="metric-row">TIME <span className="metric-val">{telemetry.date.time}</span></div>
          <div className="metric-row">MARK <span className="metric-val">XLII</span></div>
          <div className="metric-row">STATUS <span className={connected ? 'on' : 'off'}>{connected ? 'ONLINE' : 'OFFLINE'}</span></div>
        </div>
      </div>

      {/* Center Center: Main HUD Core */}
      <div className="center-core">
        <div className={`reticle-base pulse-${pulseMode}`}>
          <svg className="hud-svg" viewBox="0 0 400 400">
            {/* Outer Segmented Ring */}
            <circle cx="200" cy="200" r="190" className="ring-outer-svg" strokeDasharray="10 5" />
            {/* Mid Dotted Ring */}
            <circle cx="200" cy="200" r="160" className="ring-middle-svg" strokeDasharray="1 10" />
            {/* Inner Ring with Progress Arc */}
            <circle cx="200" cy="200" r="130" className="ring-inner-base" />
            <path 
              ref={progressArcRef}
              d="M 200,70 A 130,130 0 0 1 330,200" 
              className="ring-inner-progress" 
            />
            {/* Micro Ticks */}
            {[...Array(12)].map((_, i) => (
              <line 
                key={i} 
                x1="200" y1="20" x2="200" y2="40" 
                className="micro-tick" 
                transform={`rotate(${i * 30} 200 200)`} 
              />
            ))}
          </svg>
          <div className="center-sphere">
            <div className="core-status">
                <span className="core-number">2</span>
                <div className="system-label">JARVIS SYSTEM</div>
            </div>
          </div>
          <div className="glass-reflection" />
          <div className="scan-line" />
        </div>
      </div>

      {/* MicroWidgets: Left & Right Mini-HUDs */}
      <div className="micro-widgets-left">
         <div className="mini-hud">
            <svg viewBox="0 0 100 100"><circle ref={ethicRef} cx="50" cy="50" r="45" strokeDasharray="5 2"/></svg>
            <div className="mini-label">ETHIC_PRTCL</div>
            <div className="mini-val">VALID</div>
         </div>
      </div>

      <div className="micro-widgets-right">
         <div className="mini-hud">
            <svg viewBox="0 0 100 100"><circle ref={decisionRef} cx="50" cy="50" r="45" strokeDasharray="2 10" /></svg>
            <div className="mini-label">DECISION_MTX</div>
            <div className="mini-val">STABLE</div>
         </div>
      </div>
      
      <div ref={particleContainerRef} className="particle-overlay">
         {[...Array(20)].map((_, i) => (
           <div key={i} className="particle" />
         ))}
      </div>

      {/* Transcription Area */}
      <div className="transcription-area">
        {transcript || 'SYSTEMS STANDBY'}
      </div>

      {/* Footer Metrics */}
      <div className="footer-metrics">
        <div className="footer-item">CORE TEMP: 42°C</div>
        <div className="footer-item">FAN SPEED: 2100 RPM</div>
        <div className="footer-item">NETWORK: ESTABLISHED</div>
      </div>

      {/* Event Logs */}
      <div className="event-log">
        {events.map((e, i) => (
          <div key={i}>{JSON.stringify(e)}</div>
        ))}
      </div>

    </div>
  )
}
