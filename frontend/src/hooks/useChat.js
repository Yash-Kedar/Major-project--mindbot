import { useState, useCallback, useRef } from 'react'
import { streamChat, ragQuery, runAgent } from '../utils/api.js'

export function useChat(sessionId) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const abortRef = useRef(false)

  const addMessage = (role, content, meta = {}) => {
    const msg = { id: Date.now() + Math.random(), role, content, meta, ts: new Date() }
    setMessages(prev => [...prev, msg])
    return msg
  }

  const updateLast = (updater) => {
    setMessages(prev => {
      const copy = [...prev]
      copy[copy.length - 1] = { ...copy[copy.length - 1], ...updater }
      return copy
    })
  }

  const send = useCallback(async (text, mode = 'chat') => {
    if (loading) return
    setLoading(true)
    abortRef.current = false
    addMessage('user', text)

    // Placeholder bot message
    addMessage('bot', '', { streaming: true, mode })

    try {
      if (mode === 'rag') {
        const result = await ragQuery(text, sessionId)
        updateLast({ content: result.answer, meta: { sources: result.sources }, streaming: false })
      } else if (mode === 'agent') {
        const result = await runAgent(text, sessionId)
        updateLast({ content: result.answer, meta: { tools: result.tools_used, score: result.quality_score }, streaming: false })
      } else {
        // Streaming chat
        let full = ''
        for await (const chunk of streamChat(text, sessionId)) {
          if (abortRef.current) break
          if (chunk.done) break
          if (chunk.error) { updateLast({ content: `Error: ${chunk.error}`, streaming: false }); break }
          full += chunk.token
          updateLast({ content: full, streaming: true })
        }
        updateLast({ streaming: false })
      }
    } catch (err) {
      updateLast({ content: `Connection error: ${err.message}`, streaming: false, error: true })
    }

    setLoading(false)
  }, [loading, sessionId])

  const stop = () => { abortRef.current = true; setLoading(false) }
  const clear = () => setMessages([])

  return { messages, loading, send, stop, clear }
}
