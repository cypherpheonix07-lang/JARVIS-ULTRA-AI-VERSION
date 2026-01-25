import React, { useEffect, useState } from 'react'
import { apiFetch } from '../utils/api'

export default function PrivacyDashboard() {
  const [files, setFiles] = useState<string[]>([])
  const [confirmPhrase, setConfirmPhrase] = useState('')
  const [status, setStatus] = useState<string | null>(null)
  const REQUIRED = 'I UNDERSTAND AND WANT TO WIPE'

  useEffect(() => {
    // fetch data files list
    apiFetch('/api/data_files')
      .then(({ data, ok }) => {
        if (ok && data) setFiles(data.files || [])
        else setFiles([])
      })
  }, [])

  const doWipe = async () => {
    if (confirmPhrase !== REQUIRED) {
      setStatus('Confirmation phrase mismatch')
      return
    }
    setStatus('Scheduling wipe...')
    
    const { data, ok, error } = await apiFetch('/privacy/wipe', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ confirm_phrase: confirmPhrase })
    })

    if (ok) {
        setStatus('Wipe scheduled — please restart the app')
    } else {
        setStatus(`Error: ${error || (data && (data.detail || JSON.stringify(data)))}`)
    }
  }

  return (
    <div className="privacy-dashboard">
      <h3>Privacy Dashboard</h3>
      <div>
        <strong>Local data files (relative to root)</strong>
        <div className="data-files-list">
          {files.length ? files.map((f, i) => (<div key={i}>{f}</div>)) : <div className="opacity-70">No files listed</div>}
        </div>
      </div>
      <div className="mt-24">
        <p>Type the exact confirmation phrase to permanently wipe local data:</p>
        <code className="confirmation-phrase-box">
          {REQUIRED}
        </code>
        <div className="confirmation-input-group">
          <input 
            value={confirmPhrase} 
            onChange={e => setConfirmPhrase(e.target.value)} 
            placeholder="Type confirmation phrase here..."
            className="confirmation-input" 
          />
          <button 
            onClick={doWipe} 
            className="btn-danger"
          >
            Wipe All
          </button>
        </div>
        {status && <div className={`status-message ${status.startsWith('Error') ? 'status-error' : 'status-success'}`}>
          <em>{status}</em>
        </div>}
      </div>
    </div>
  )
}
