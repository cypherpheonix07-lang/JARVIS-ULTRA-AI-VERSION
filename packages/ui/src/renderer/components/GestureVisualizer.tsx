import React, { useEffect, useState } from 'react'
import { useJarvisSocket } from '../hooks/useJarvisSocket'

export default function GestureVisualizer() {
  const { lastEvent } = useJarvisSocket()
  const [activeGesture, setActiveGesture] = useState<string | null>(null)
  const [showOverlay, setShowOverlay] = useState(false)

  useEffect(() => {
    if (lastEvent && lastEvent.type === 'gesture') {
      setActiveGesture(lastEvent.name)
      setTimeout(() => setActiveGesture(null), 2000)
    }
  }, [lastEvent])

  return (
    <div className="gesture-visualizer">
      <div className="panel-header">
        <h3>Gesture Detection</h3>
        <button onClick={() => setShowOverlay(!showOverlay)} className="btn-small">
          {showOverlay ? 'Hide Viewport' : 'Show Viewport'}
        </button>
      </div>
      
      {showOverlay && (
        <div className="camera-viewport">
          <p>[ Camera Viewport Simulation ]</p>
          <div className="hand-points-sim"></div>
        </div>
      )}

      <div className="gesture-status">
        {activeGesture ? (
          <div className="gesture-active pulse">
            Detected: <strong>{activeGesture.toUpperCase()}</strong>
          </div>
        ) : (
          <p className="placeholder">Listening for gestures...</p>
        )}
      </div>
    </div>
  )
}
