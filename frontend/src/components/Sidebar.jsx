import React, { useState } from 'react'
import { ingestPDF, ingestURL } from '../utils/api.js'

export default function Sidebar({ sessionId, onClear }) {
  const [url, setUrl] = useState('')
  const [docs, setDocs] = useState([])
  const [ingesting, setIngesting] = useState(false)
  const fileRef = React.useRef()

  const handlePDF = async e => {
    const file = e.target.files[0]
    if (!file) return
    setIngesting(true)
    try {
      const result = await ingestPDF(file)
      setDocs(prev => [...prev, { name: file.name, chunks: result.chunks, type: 'pdf' }])
    } catch (err) { alert('Ingest failed: ' + err.message) }
    setIngesting(false)
    e.target.value = ''
  }

  const handleURL = async () => {
    if (!url.trim()) return
    setIngesting(true)
    try {
      const result = await ingestURL(url.trim())
      setDocs(prev => [...prev, { name: url.trim().slice(0, 40), chunks: result.chunks, type: 'url' }])
      setUrl('')
    } catch (err) { alert('Ingest failed: ' + err.message) }
    setIngesting(false)
  }

  const s = {
    root: { width: 220, flexShrink: 0, background: 'var(--surface)', borderRight: '1px solid var(--border)', display: 'flex', flexDirection: 'column', overflow: 'hidden' },
    header: { padding: '16px 16px 12px', borderBottom: '1px solid var(--border)' },
    logo: { fontSize: 15, fontWeight: 800, letterSpacing: '-0.02em', color: '#fff', marginBottom: 2 },
    logoAccent: { color: 'var(--accent)' },
    session: { fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', letterSpacing: '0.08em' },
    section: { padding: '16px', borderBottom: '1px solid var(--border)' },
    label: { fontFamily: 'var(--mono)', fontSize: 9, letterSpacing: '0.18em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 10 },
    btn: { width: '100%', padding: '8px 10px', background: 'var(--surface2)', border: '1px solid var(--border)', color: 'var(--text-dim)', fontFamily: 'var(--mono)', fontSize: 10, cursor: 'pointer', marginBottom: 6, textAlign: 'left', transition: 'all 0.15s' },
    input: { width: '100%', background: 'var(--surface2)', border: '1px solid var(--border)', color: 'var(--text)', fontFamily: 'var(--mono)', fontSize: 11, padding: '7px 8px', outline: 'none', marginBottom: 6 },
    docItem: { display: 'flex', alignItems: 'center', gap: 6, padding: '5px 0', borderBottom: '1px solid rgba(255,255,255,0.04)' },
    docDot: { width: 5, height: 5, background: 'var(--green)', flexShrink: 0 },
    docName: { fontFamily: 'var(--mono)', fontSize: 10, color: 'var(--text-dim)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' },
    docChunks: { fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', marginLeft: 'auto', flexShrink: 0 },
    clearBtn: { margin: '12px 16px 0', padding: '7px', background: 'transparent', border: '1px solid var(--border)', color: 'var(--text-muted)', fontFamily: 'var(--mono)', fontSize: 10, cursor: 'pointer', width: 'calc(100% - 32px)', letterSpacing: '0.1em', transition: 'all 0.15s', textTransform: 'uppercase' },
  }

  return (
    <div style={s.root}>
      <div style={s.header}>
        <div style={s.logo}>Mind<span style={s.logoAccent}>Bot</span></div>
        <div style={s.session}>SESSION: {sessionId.slice(0, 8).toUpperCase()}</div>
      </div>

      {/* RAG ingestion */}
      <div style={s.section}>
        <div style={s.label}>Knowledge Base</div>
        <button style={s.btn} onClick={() => fileRef.current.click()} disabled={ingesting}>
          {ingesting ? '⏳ Indexing...' : '+ Upload PDF'}
        </button>
        <input ref={fileRef} type="file" accept=".pdf" onChange={handlePDF} style={{ display: 'none' }} />
        <input
          style={s.input} placeholder="Paste URL to index..."
          value={url} onChange={e => setUrl(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleURL()}
        />
        <button style={{ ...s.btn, color: url ? 'var(--blue)' : undefined, borderColor: url ? 'var(--blue)' : undefined }} onClick={handleURL} disabled={ingesting || !url.trim()}>
          + Index URL
        </button>

        {docs.length > 0 && (
          <div style={{ marginTop: 8 }}>
            {docs.map((d, i) => (
              <div key={i} style={s.docItem}>
                <div style={{ ...s.docDot, background: d.type === 'url' ? 'var(--blue)' : 'var(--green)' }} />
                <span style={s.docName}>{d.name}</span>
                <span style={s.docChunks}>{d.chunks}c</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Capabilities */}
      <div style={s.section}>
        <div style={s.label}>Capabilities</div>
        {[
          { icon: '💬', name: 'Chat', hint: 'Multi-turn memory' },
          { icon: '📚', name: 'RAG', hint: 'Document Q&A' },
          { icon: '🤖', name: 'Agent', hint: 'Web + code tools' },
          { icon: '🎤', name: 'Voice', hint: 'Whisper STT' },
          { icon: '👁️', name: 'Vision', hint: 'Image analysis' },
        ].map(cap => (
          <div key={cap.name} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 0', borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
            <span style={{ fontSize: 13 }}>{cap.icon}</span>
            <div>
              <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-dim)' }}>{cap.name}</div>
              <div style={{ fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)' }}>{cap.hint}</div>
            </div>
          </div>
        ))}
      </div>

      <div style={{ flex: 1 }} />
      <button style={s.clearBtn} onClick={onClear}>✕ Clear Chat</button>
      <div style={{ padding: '8px 16px 12px', fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', letterSpacing: '0.06em' }}>
        MindBot v1.0 · GPT-4o · FAISS
      </div>
    </div>
  )
}
