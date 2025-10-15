import { useEffect, useRef, useState } from 'react'
import Hls from 'hls.js'
import { Rnd } from 'react-rnd'

export default function VideoPlayer({ hlsUrl, overlays = [], onOverlayChange }) {
  const videoRef = useRef(null)
  const containerRef = useRef(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [volume, setVolume] = useState(1)

  useEffect(() => {
    const video = videoRef.current
    if (!video || !hlsUrl) return
    let hls
    if (Hls.isSupported()) {
      hls = new Hls({ maxBufferLength: 5 })
      hls.loadSource(hlsUrl)
      hls.attachMedia(video)
      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        video.play().then(() => setIsPlaying(true)).catch(() => setIsPlaying(false))
      })
    } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
      video.src = hlsUrl
      video.play().then(() => setIsPlaying(true)).catch(() => setIsPlaying(false))
    }
    return () => {
      if (hls) hls.destroy()
    }
  }, [hlsUrl])

  useEffect(() => {
    const v = videoRef.current
    if (v) v.volume = volume
  }, [volume])

  const togglePlay = () => {
    const v = videoRef.current
    if (!v) return
    if (v.paused) {
      v.play().then(() => setIsPlaying(true)).catch(() => {})
    } else {
      v.pause()
      setIsPlaying(false)
    }
  }

  return (
    <div ref={containerRef} className="video-container">
      <video ref={videoRef} className="video" controls playsInline muted={false} />
      <div className="player-toolbar">
        <button className="btn" onClick={togglePlay}>{isPlaying ? 'Pause' : 'Play'}</button>
        <label className="volume-label">Vol</label>
        <input
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={volume}
          onChange={(e) => setVolume(Number(e.target.value))}
        />
      </div>
      <div className="overlay-layer">
        {overlays.map((ov) => (
          <Rnd
            key={ov.id}
            bounds="parent"
            default={{ x: ov.position?.x || 0, y: ov.position?.y || 0, width: ov.size?.width || 120, height: ov.size?.height || 60 }}
            onDragStop={(e, d) => onOverlayChange(ov.id, { position: { x: d.x, y: d.y } })}
            onResizeStop={(e, dir, ref, delta, pos) => onOverlayChange(ov.id, { size: { width: parseInt(ref.style.width, 10), height: parseInt(ref.style.height, 10) }, position: { x: pos.x, y: pos.y } })}
            style={{ zIndex: ov.zIndex || 1, opacity: ov.opacity ?? 1 }}
          >
            {ov.type === 'text' ? (
              <div className="overlay-text">{ov.content}</div>
            ) : (
              <img src={ov.content} alt={ov.name} className="overlay-image" />
            )}
          </Rnd>
        ))}
      </div>
    </div>
  )
}