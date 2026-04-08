import React, { useState, useRef, useEffect } from 'react'
import { v4 as uuid } from 'uuid'
import { useChat } from './hooks/useChat.js'
import MessageBubble from './components/MessageBubble.jsx'
import InputBar from './components/InputBar.jsx'
import Sidebar from './components/Sidebar.jsx'

const sessionId = uuid()

const STARTERS = [
  { text: 'Explain RAG in simple terms', mode: 'chat' },
  { text: 'Write a Python FAISS example', mode: 'chat' },
  { text: 'What is in my uploaded documents?', mode: 'rag' },
  { text: 'Search the web for latest AI news', mode: 'agent' },
  { text: 'Calculate 15% of 3,847', mode: 'agent' },
]

export default function App() {
  const { messages, loading, send, stop, clear } = useChat(sessionId)
  const endRef = useRef()

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleImageAnalyzed = (description) => {
    send(`[Vision result]: ${description}`, 'chat')
  }

  return (
    <>
      <style>{`
        @keyframes msgIn { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
        @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }
      `}</style>

      <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
        {/* Header */}
        <div style={{ height: 52, background: 'var(--surface)', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 24px', flexShrink: 0, zIndex: 10 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 28, height: 28, background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--mono)', fontSize: 11, fontWeight: 700, color: '#fff', clipPath: 'polygon(0 0, calc(100% - 5px) 0, 100% 5px, 100% 100%, 5px 100%, 0 calc(100% - 5px))' }}>MB</div>
            <span style={{ fontSize: 15, fontWeight: 800, letterSpacing: '-0.02em', color: '#fff' }}>Mind<span style={{ color: 'var(--accent)' }}>Bot</span></span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontFamily: 'var(--mono)', fontSize: 10, color: 'var(--green)' }}>
              <div style={{ width: 6, height: 6, background: 'var(--green)', borderRadius: '50%', animation: 'pulse 2s ease infinite' }} />
              ONLINE
            </div>
            <div style={{ fontFamily: 'var(--mono)', fontSize: 10, color: 'var(--text-muted)', background: 'var(--surface2)', border: '1px solid var(--border)', padding: '3px 8px' }}>GPT-4o + Whisper + FAISS</div>
          </div>
        </div>

        {/* Body */}
        <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
          <Sidebar sessionId={sessionId} onClear={clear} />

          {/* Chat */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
            <div style={{ flex: 1, overflowY: 'auto', padding: '24px' }}>
              {messages.length === 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center' }}>
                  <div style={{ width: 60, height: 60, background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--mono)', fontSize: 20, fontWeight: 700, color: '#fff', marginBottom: 20, clipPath: 'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))' }}>MB</div>
                  <h2 style={{ fontSize: 22, fontWeight: 800, letterSpacing: '-0.02em', color: '#fff', marginBottom: 8 }}>MindBot is ready.</h2>
                  <p style={{ fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text-muted)', maxWidth: 360, lineHeight: 1.7, marginBottom: 28 }}>
                    Multi-modal AI with RAG, voice, vision &amp; autonomous agents.<br/>
                    Switch modes below: Chat · RAG · Agent
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, justifyContent: 'center', maxWidth: 500 }}>
                    {STARTERS.map((s, i) => (
                      <button key={i} onClick={() => send(s.text, s.mode)} style={{
                        padding: '8px 14px', background: 'var(--surface2)', border: '1px solid var(--border)',
                        color: 'var(--text-dim)', fontFamily: 'var(--mono)', fontSize: 11, cursor: 'pointer',
                        transition: 'all 0.15s', textAlign: 'left',
                      }}
                        onMouseEnter={e => { e.target.style.borderColor = 'var(--accent)'; e.target.style.color = 'var(--text)' }}
                        onMouseLeave={e => { e.target.style.borderColor = 'var(--border)'; e.target.style.color = 'var(--text-dim)' }}
                      >
                        {s.text}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <>
                  {messages.map(msg => <MessageBubble key={msg.id} msg={msg} />)}
                  <div ref={endRef} />
                </>
              )}
            </div>
            <InputBar onSend={send} onImageAnalyzed={handleImageAnalyzed} loading={loading} onStop={stop} />
          </div>
        </div>
      </div>
    </>
  )
}
