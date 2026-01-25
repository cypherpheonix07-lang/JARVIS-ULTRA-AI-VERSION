import React, { useEffect, useState } from 'react'
import RecentWorksPanel from './components/RecentWorksPanel'
import GestureVisualizer from './components/GestureVisualizer'
import PrivacyDashboard from './components/PrivacyDashboard'
import IronHud from './components/IronHud'
import { useJarvisSocket } from './hooks/useJarvisSocket'

type EventMsg = { [k: string]: any }

export default function App() {
  const { connected, lastEvent } = useJarvisSocket()
  const [events, setEvents] = useState<EventMsg[]>([])

  useEffect(() => {
    if (lastEvent) {
      setEvents((s) => [lastEvent, ...s].slice(0, 50))
    }
  }, [lastEvent])

  return (
    <div className="container">
      <IronHud />
      <header>
        <h1>UltraJarvis</h1>
        <div className={`status ${connected ? 'status-online' : 'status-offline'}`}>
          {connected ? 'SYSTEM ACTIVE' : 'SYSTEM OFFLINE'}
        </div>
      </header>
      
      <main>
        <div className="console-panel">
          <h3>Voice Console</h3>
          <div className="event-list">
            {events.length === 0 ? (
              <p className="placeholder">Waiting for events...</p>
            ) : (
              events.map((e, i) => (
                <div key={i} className="event-item">
                  <span className="event-ts">{new Date(e.timestamp * 1000 || Date.now()).toLocaleTimeString()}</span>
                  <pre>{JSON.stringify(e, null, 2)}</pre>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="side-panels">
          <RecentWorksPanel />
          <GestureVisualizer />
          <PrivacyDashboard />
        </div>
      </main>

      <footer>
        <p>Local-First AI Assistant &bull; v0.2.0 (Advanced)</p>
      </footer>
    </div>
  )
}
