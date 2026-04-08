import React, { useState, useRef } from 'react'
import { useVoice } from '../hooks/useVoice.js'
import { analyzeImage } from '../utils/api.js'

const MODES = [
  { id: 'chat',  label: 'Chat',  color: 'var(--accent)' },
  { id: 'rag',   label: 'RAG',   color: 'var(--blue)' },
  { id: 'agent', label: 'Agent', color: 'var(--green)' },
]

export default function InputBar({ onSend, onImageAnalyzed, loading, onStop }) {
  const [text, setText] = useState('')
  const [mode, setMode] = useState('chat')
  const fileRef = useRef()
  const textRef = useRef()

  const { recording, transcribing, toggle: toggleVoice } = useVoice(t => setText(t))

  const handleSend = () => {
    const t = text.trim()
    if (!t || loading) return
    onSend(t, mode)
    setText('')
    textRef.current?.focus()
  }

  const handleKey = e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  const handleFile = async e => {
    const file = e.target.files[0]
    if (!file) return
    if (file.type.startsWith('image/')) {
      const prompt = text.trim() || 'Describe this image in detail.'
      onSend(`[Analyzing image: ${file.name}]`, 'chat')
      try {
        const result = await analyzeImage(file, prompt)
        onImageAnalyzed(result.description)
      } catch (err) {
        onImageAnalyzed(`Vision error: ${err.message}`)
      }
    }
    e.target.value = ''
  }

  const activeMode = MODES.find(m => m.id === mode)

  return (
    <div style={{ borderTop: '1px solid var(--border)', background: 'var(--surface)', padding: '14px 24px', flexShrink: 0 }}>
      {/* Mode selector */}
      <div style={{ display: 'flex', gap: 6, marginBottom: 10 }}>
        {MODES.map(m => (
          <button key={m.id} onClick={() => setMode(m.id)} style={{
            fontFamily: 'var(--mono)', fontSize: 10, letterSpacing: '0.1em',
            padding: '4px 10px', border: `1px solid ${mode === m.id ? m.color : 'var(--border)'}`,
            background: mode === m.id ? `rgba(${m.color === 'var(--accent)' ? '255,61,90' : m.color === 'var(--blue)' ? '77,159,255' : '0,229,160'},0.1)` : 'transparent',
            color: mode === m.id ? m.color : 'var(--text-muted)',
            cursor: 'pointer', textTransform: 'uppercase', transition: 'all 0.15s',
          }}>{m.label}</button>
        ))}
        <span style={{ fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', alignSelf: 'center', marginLeft: 6 }}>
          {mode === 'rag' ? '↗ Queries your indexed documents' : mode === 'agent' ? '↗ Uses web search, Python REPL & more' : '↗ Direct conversation with memory'}
        </span>
      </div>

      {/* Input row */}
      <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
        <textarea
          ref={textRef}
          value={text}
          onChange={e => { setText(e.target.value); e.target.style.height = 'auto'; e.target.style.height = Math.min(e.target.scrollHeight, 140) + 'px' }}
          onKeyDown={handleKey}
          placeholder={`Ask MindBot (${mode} mode)...`}
          rows={1}
          style={{
            flex: 1, background: 'var(--surface2)', border: `1px solid ${text ? activeMode.color : 'var(--border)'}`,
            color: 'var(--text)', fontFamily: 'var(--sans)', fontSize: 14,
            padding: '11px 14px', resize: 'none', outline: 'none',
            transition: 'border-color 0.2s', lineHeight: 1.5,
            maxHeight: 140, minHeight: 44,
          }}
        />

        {/* Voice */}
        <button onClick={toggleVoice} disabled={transcribing} title="Voice input" style={{
          width: 44, height: 44, flexShrink: 0, border: `1px solid ${recording ? 'var(--accent)' : 'var(--border)'}`,
          background: recording ? 'var(--accent-glow)' : 'var(--surface2)',
          color: recording ? 'var(--accent)' : 'var(--text-muted)',
          cursor: 'pointer', fontSize: 18, transition: 'all 0.2s',
          animation: recording ? 'pulse 1s ease infinite' : 'none',
        }}>
          {transcribing ? '…' : '🎤'}
        </button>

        {/* File/Image */}
        <button onClick={() => fileRef.current.click()} title="Upload image" style={{
          width: 44, height: 44, flexShrink: 0, border: '1px solid var(--border)',
          background: 'var(--surface2)', color: 'var(--text-muted)',
          cursor: 'pointer', fontSize: 16, transition: 'all 0.2s',
        }}>📎</button>
        <input ref={fileRef} type="file" accept="image/*,.pdf" onChange={handleFile} style={{ display: 'none' }} />

        {/* Send / Stop */}
        {loading ? (
          <button onClick={onStop} style={{
            width: 44, height: 44, flexShrink: 0, background: 'var(--accent)',
            border: 'none', cursor: 'pointer', color: '#fff', fontSize: 14,
            clipPath: 'polygon(0 0, calc(100% - 6px) 0, 100% 6px, 100% 100%, 6px 100%, 0 calc(100% - 6px))',
          }}>■</button>
        ) : (
          <button onClick={handleSend} disabled={!text.trim()} style={{
            width: 44, height: 44, flexShrink: 0,
            background: text.trim() ? activeMode.color : 'var(--surface3)',
            border: 'none', cursor: text.trim() ? 'pointer' : 'not-allowed',
            color: '#fff', fontSize: 18, transition: 'all 0.2s',
            clipPath: 'polygon(0 0, calc(100% - 6px) 0, 100% 6px, 100% 100%, 6px 100%, 0 calc(100% - 6px))',
          }}>➤</button>
        )}
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 7 }}>
        <span style={{ fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', letterSpacing: '0.08em' }}>
          ENTER to send · SHIFT+ENTER for newline · 🎤 for voice
        </span>
        <span style={{ fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)' }}>{text.length}</span>
      </div>
    </div>
  )
}
