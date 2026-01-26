import React, { useEffect, useState } from 'react'
import RecentWorksPanel from './components/RecentWorksPanel'
import GestureVisualizer from './components/GestureVisualizer'
import PrivacyDashboard from './components/PrivacyDashboard'
import IronHud from './components/IronHud'
import ChatPanel from './components/ChatPanel'
import ConfirmPanel from './components/ConfirmPanel'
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
      <ConfirmPanel />
      <main className="hud-overlay">
        <div className="side-panels left-panels">
          <RecentWorksPanel />
          <ChatPanel />
          <div className="console-panel mini-console">
            <div className="event-list">
              {events.slice(0, 5).map((e, i) => (
                <div key={i} className="event-item minimal">
                  <pre>{JSON.stringify(e, null, 1)}</pre>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="side-panels right-panels">
          <GestureVisualizer />
          <PrivacyDashboard />
        </div>
      </main>
    </div>
  )
}
