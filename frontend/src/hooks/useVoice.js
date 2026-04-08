import { useState, useRef } from 'react'
import { transcribeAudio } from '../utils/api.js'

export function useVoice(onTranscript) {
  const [recording, setRecording] = useState(false)
  const [transcribing, setTranscribing] = useState(false)
  const mediaRef = useRef(null)
  const chunksRef = useRef([])

  const start = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' })
    chunksRef.current = []
    recorder.ondataavailable = e => chunksRef.current.push(e.data)
    recorder.onstop = async () => {
      const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
      stream.getTracks().forEach(t => t.stop())
      setTranscribing(true)
      try {
        const result = await transcribeAudio(blob)
        if (result.text) onTranscript(result.text)
      } catch (err) {
        console.error('Transcription failed:', err)
      }
      setTranscribing(false)
    }
    recorder.start()
    mediaRef.current = recorder
    setRecording(true)
  }

  const stop = () => {
    mediaRef.current?.stop()
    setRecording(false)
  }

  const toggle = () => recording ? stop() : start()

  return { recording, transcribing, toggle }
}
