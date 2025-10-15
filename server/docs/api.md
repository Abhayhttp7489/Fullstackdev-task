API Documentation

Base URL: `http://localhost:5000`

Health
- `GET /api/health` → `{ status: "ok" }`

Streaming
- `POST /api/stream/start`
  - Body: `{ rtspUrl: string, streamId?: string }`
  - Response: `{ streamId: string, hlsUrl: string }`
  - Errors: `400` if missing `rtspUrl`, `500` if FFmpeg missing.
- `POST /api/stream/stop/{streamId}`
  - Response: `{ status: "stopped" }` or `404` if not found.

Overlays CRUD
- Model
  - `Overlay`:
    - `id`: string
    - `name`: string
    - `type`: `text` | `image`
    - `content`: string (text content or image URL)
    - `position`: `{ x: number, y: number }`
    - `size`: `{ width: number, height: number }`
    - `opacity`: number (0–1)
    - `rotation`: number (deg)
    - `zIndex`: number
    - `userId`: string | null

- `GET /api/overlays/`
  - Query: `userId` optional
  - Response: `Overlay[]`

- `POST /api/overlays/`
  - Body: `Overlay` fields (without `id`)
  - Response: `201` with created `Overlay`

- `GET /api/overlays/{overlayId}`
  - Response: `Overlay`

- `PUT /api/overlays/{overlayId}`
  - Body: partial `Overlay` fields to update
  - Response: updated `Overlay`

- `DELETE /api/overlays/{overlayId}`
  - Response: `{ status: "deleted" }`

Usage Notes
- To overlay a logo, use `type: "image"` and provide a reachable URL in `content`.
- To overlay text, use `type: "text"` and put the text string in `content`.