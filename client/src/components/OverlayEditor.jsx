import { useState } from 'react'

export default function OverlayEditor({ overlays, onCreate, onUpdate, onDelete }) {
  const [type, setType] = useState('text')
  const [name, setName] = useState('')
  const [content, setContent] = useState('')

  const addOverlay = async () => {
    if (!content) return
    const overlay = {
      name: name || (type === 'text' ? 'Text' : 'Image'),
      type,
      content,
      position: { x: 20, y: 20 },
      size: { width: type === 'text' ? 160 : 120, height: type === 'text' ? 60 : 120 },
      opacity: 1,
      rotation: 0,
      zIndex: (overlays?.length || 0) + 1,
    }
    await onCreate(overlay)
    setName('')
    setContent('')
  }

  return (
    <div className="editor">
      <h2>Overlays</h2>
      <div className="editor-row">
        <select value={type} onChange={(e) => setType(e.target.value)} className="input">
          <option value="text">Text</option>
          <option value="image">Image URL</option>
        </select>
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Name (optional)" className="input" />
        <input value={content} onChange={(e) => setContent(e.target.value)} placeholder={type === 'text' ? 'Enter text' : 'Enter image URL'} className="input flex" />
        <button onClick={addOverlay} className="btn">Add</button>
      </div>

      <ul className="overlay-list">
        {overlays.map((ov) => (
          <li key={ov.id} className="overlay-item">
            <div className="overlay-meta">
              <strong>{ov.name}</strong> <span>({ov.type})</span>
            </div>
            <div className="overlay-actions">
              <button className="btn" onClick={() => onUpdate(ov.id, { zIndex: (ov.zIndex || 1) + 1 })}>Bring Forward</button>
              <button className="btn" onClick={() => onUpdate(ov.id, { opacity: Math.max(0, (ov.opacity ?? 1) - 0.1) })}>- Opacity</button>
              <button className="btn" onClick={() => onUpdate(ov.id, { opacity: Math.min(1, (ov.opacity ?? 1) + 0.1) })}>+ Opacity</button>
              <button className="btn danger" onClick={() => onDelete(ov.id)}>Delete</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}