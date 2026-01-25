import React, { useState, useEffect } from 'react'
import { apiFetch } from '../utils/api'

export default function RecentWorksPanel() {
  const [files, setFiles] = useState([])
  const [query, setQuery] = useState('')

  const fetchFiles = async () => {
    const { data, ok } = await apiFetch('/files/recent')
    if (ok && data) setFiles(data)
  }

  const handleSearch = async (q: string) => {
    setQuery(q)
    if (!q) {
      fetchFiles()
      return
    }
    const { data, ok } = await apiFetch(`/files/search?q=${encodeURIComponent(q)}`)
    if (ok && data) setFiles(data)
  }

  const openFile = async (path: string) => {
    await apiFetch('/files/open', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path })
    })
  }

  useEffect(() => {
    fetchFiles()
  }, [])

  return (
    <div className="recent-works-panel">
      <h3>Recent Works</h3>
      <input 
        type="text" 
        placeholder="Search files..." 
        value={query}
        onChange={(e) => handleSearch(e.target.value)}
        className="search-input"
      />
      <div className="file-list">
        {files.map((f, i) => (
          <div key={i} className="file-item" onClick={() => openFile(f.path)}>
            <div className="file-name">{f.name}</div>
            <div className="file-path">{f.path}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
