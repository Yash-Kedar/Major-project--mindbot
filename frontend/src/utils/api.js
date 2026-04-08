const BASE = ''  // proxied via vite to localhost:8000

// ── Chat ──────────────────────────────────────────────────────────────────

export async function* streamChat(message, sessionId) {
  const res = await fetch(`${BASE}/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId }),
  })
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const data = JSON.parse(line.slice(6))
          yield data
        } catch {}
      }
    }
  }
}

export async function clearHistory(sessionId) {
  return fetch(`${BASE}/chat/history/${sessionId}`, { method: 'DELETE' })
}

// ── RAG ───────────────────────────────────────────────────────────────────

export async function ingestPDF(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE}/rag/ingest/pdf`, { method: 'POST', body: form })
  return res.json()
}

export async function ingestURL(url) {
  const res = await fetch(`${BASE}/rag/ingest/url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  })
  return res.json()
}

export async function ragQuery(query, sessionId) {
  const res = await fetch(`${BASE}/rag/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, session_id: sessionId }),
  })
  return res.json()
}

// ── Voice ─────────────────────────────────────────────────────────────────

export async function transcribeAudio(audioBlob) {
  const form = new FormData()
  form.append('file', audioBlob, 'recording.webm')
  const res = await fetch(`${BASE}/voice/transcribe`, { method: 'POST', body: form })
  return res.json()
}

// ── Vision ────────────────────────────────────────────────────────────────

export async function analyzeImage(file, prompt = 'Describe this image in detail.') {
  const form = new FormData()
  form.append('file', file)
  form.append('prompt', prompt)
  const res = await fetch(`${BASE}/vision/analyze`, { method: 'POST', body: form })
  return res.json()
}

// ── Agent ─────────────────────────────────────────────────────────────────

export async function runAgent(query, sessionId) {
  const res = await fetch(`${BASE}/agent/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, session_id: sessionId }),
  })
  return res.json()
}
