import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export async function startStream(rtspUrl) {
  const { data } = await api.post('/stream/start', { rtspUrl })
  const absolute = data.hlsUrl?.startsWith('http') ? data.hlsUrl : `${data.hlsUrl}`
  // When using Vite proxy, relative `/static/...` will be proxied to Flask
  return { ...data, hlsUrl: absolute }
}

export async function stopStream(streamId) {
  const { data } = await api.post(`/stream/stop/${streamId}`)
  return data
}

export async function listOverlays() {
  const { data } = await api.get('/overlays/')
  return data
}

export async function createOverlay(overlay) {
  const { data } = await api.post('/overlays/', overlay)
  return data
}

export async function updateOverlay(id, patch) {
  const { data } = await api.put(`/overlays/${id}`, patch)
  return data
}

export async function deleteOverlay(id) {
  const { data } = await api.delete(`/overlays/${id}`)
  return data
}