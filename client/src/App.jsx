import { useEffect, useState } from 'react'
import './App.css'
import { startStream, stopStream, listOverlays, createOverlay, updateOverlay, deleteOverlay } from './api'
import VideoPlayer from './components/VideoPlayer'
import OverlayEditor from './components/OverlayEditor'

function App() {
  const [rtspUrl, setRtspUrl] = useState('rtsp://127.0.0.1:8554/mystream')
  const [hlsUrl, setHlsUrl] = useState('')
  const [streamId, setStreamId] = useState('')
  const [overlays, setOverlays] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    listOverlays().then(setOverlays).catch(() => {})
  }, [])

  const handleStart = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await startStream(rtspUrl)
      setStreamId(res.streamId)
      setHlsUrl(res.hlsUrl)
    } catch (e) {
      setError(e?.response?.data?.error || 'Failed to start stream')
    } finally {
      setLoading(false)
    }
  }

  const handleStop = async () => {
    if (!streamId) return
    try {
      await stopStream(streamId)
      setHlsUrl('')
      setStreamId('')
    } catch {}
  }

  const handleCreateOverlay = async (overlay) => {
    const created = await createOverlay(overlay)
    setOverlays((prev) => [...prev, created])
  }

  const handleUpdateOverlay = async (id, patch) => {
    const updated = await updateOverlay(id, patch)
    setOverlays((prev) => prev.map((o) => (o.id === id ? updated : o)))
  }

  const handleDeleteOverlay = async (id) => {
    await deleteOverlay(id)
    setOverlays((prev) => prev.filter((o) => o.id !== id))
  }

  return (
    <div className="container">
      <header className="header">
        <h1>Livestream Player</h1>
      </header>
      <section className="controls">
        <input
          type="text"
          placeholder="Enter RTSP URL (e.g., rtsp://...)"
          value={rtspUrl}
          onChange={(e) => setRtspUrl(e.target.value)}
          className="input"
        />
        <button disabled={loading || !rtspUrl} onClick={handleStart} className="btn primary">Play</button>
        <button disabled={!streamId} onClick={handleStop} className="btn">Stop</button>
        {error && <div className="error">{error}</div>}
      </section>

      <section className="player-section">
        <VideoPlayer hlsUrl={hlsUrl} overlays={overlays} onOverlayChange={handleUpdateOverlay} />
      </section>

      <section className="editor-section">
        <OverlayEditor
          overlays={overlays}
          onCreate={handleCreateOverlay}
          onUpdate={handleUpdateOverlay}
          onDelete={handleDeleteOverlay}
        />
      </section>
    </div>
  )
}

export default App
