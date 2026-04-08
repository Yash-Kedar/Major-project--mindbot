import React from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism'

const styles = {
  wrap: { display: 'flex', gap: 12, marginBottom: 20, animation: 'msgIn 0.3s ease' },
  wrapUser: { flexDirection: 'row-reverse' },
  avatar: {
    width: 32, height: 32, flexShrink: 0,
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontFamily: 'var(--mono)', fontSize: 10, fontWeight: 700,
  },
  avatarBot: {
    background: 'var(--accent)', color: '#fff',
    clipPath: 'polygon(0 0, calc(100% - 5px) 0, 100% 5px, 100% 100%, 5px 100%, 0 calc(100% - 5px))',
  },
  avatarUser: {
    background: 'var(--surface3)', color: 'var(--text-dim)',
    border: '1px solid var(--border)',
  },
  bubble: {
    maxWidth: '70%', padding: '12px 16px',
    fontSize: 14, lineHeight: 1.75,
  },
  botBubble: {
    background: 'var(--surface2)',
    border: '1px solid var(--border)',
    borderLeft: '2px solid var(--accent)',
    color: 'var(--text)',
  },
  userBubble: {
    background: 'var(--surface3)',
    border: '1px solid var(--border)',
    color: 'var(--text)',
    textAlign: 'right',
  },
  ts: { fontFamily: 'var(--mono)', fontSize: 9, color: 'var(--text-muted)', marginTop: 5 },
  cursor: {
    display: 'inline-block', width: 2, height: '1em',
    background: 'var(--accent)', marginLeft: 2,
    animation: 'blink 1s step-end infinite', verticalAlign: 'text-bottom',
  },
  meta: {
    marginTop: 8, padding: '8px 10px',
    background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border)',
    fontFamily: 'var(--mono)', fontSize: 10, color: 'var(--text-muted)',
  },
  sourceTag: {
    display: 'inline-block', padding: '2px 6px', marginRight: 4, marginTop: 3,
    background: 'rgba(77,159,255,0.1)', border: '1px solid rgba(77,159,255,0.3)',
    color: 'var(--blue)', fontSize: 9,
  },
  toolRow: {
    display: 'flex', alignItems: 'flex-start', gap: 6,
    borderBottom: '1px solid rgba(255,255,255,0.05)', padding: '4px 0',
  },
  toolName: { color: 'var(--green)', fontWeight: 700, minWidth: 80 },
}

function MetaBlock({ meta }) {
  if (!meta) return null
  return (
    <div>
      {meta.sources?.length > 0 && (
        <div style={styles.meta}>
          <span style={{ color: 'var(--text-dim)', marginRight: 6 }}>SOURCES:</span>
          {meta.sources.map((s, i) => <span key={i} style={styles.sourceTag}>{s}</span>)}
        </div>
      )}
      {meta.tools?.length > 0 && (
        <div style={styles.meta}>
          <div style={{ color: 'var(--text-dim)', marginBottom: 4 }}>TOOLS USED:</div>
          {meta.tools.map((t, i) => (
            <div key={i} style={styles.toolRow}>
              <span style={styles.toolName}>{t.tool}</span>
              <span style={{ color: 'var(--text-muted)', fontSize: 9 }}>{t.input?.slice(0, 80)}</span>
            </div>
          ))}
        </div>
      )}
      {meta.score && (
        <div style={styles.meta}>
          <span style={{ color: 'var(--text-dim)' }}>QUALITY: </span>
          <span style={{ color: 'var(--yellow)' }}>{'★'.repeat(Math.round(meta.score.overall_score / 2))}</span>
          <span style={{ marginLeft: 6, color: 'var(--text-muted)' }}>
            Hallucination risk: <span style={{ color: meta.score.hallucination_risk === 'low' ? 'var(--green)' : 'var(--accent)' }}>{meta.score.hallucination_risk}</span>
          </span>
        </div>
      )}
    </div>
  )
}

export default function MessageBubble({ msg }) {
  const isBot = msg.role === 'bot'
  const time = msg.ts?.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

  return (
    <div style={{ ...styles.wrap, ...(isBot ? {} : styles.wrapUser) }}>
      <div style={{ ...styles.avatar, ...(isBot ? styles.avatarBot : styles.avatarUser) }}>
        {isBot ? 'MB' : 'YOU'}
      </div>
      <div>
        <div style={{ ...styles.bubble, ...(isBot ? styles.botBubble : styles.userBubble) }}>
          {isBot ? (
            <>
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  code({ node, inline, className, children, ...props }) {
                    const lang = /language-(\w+)/.exec(className || '')?.[1]
                    return !inline && lang ? (
                      <SyntaxHighlighter style={vscDarkPlus} language={lang} PreTag="div" {...props}>
                        {String(children).replace(/\n$/, '')}
                      </SyntaxHighlighter>
                    ) : (
                      <code style={{ fontFamily: 'var(--mono)', fontSize: 12, background: 'rgba(0,0,0,0.4)', padding: '2px 5px', color: 'var(--green)' }} {...props}>
                        {children}
                      </code>
                    )
                  }
                }}
              >
                {msg.content || ' '}
              </ReactMarkdown>
              {msg.meta?.streaming && <span style={styles.cursor} />}
            </>
          ) : (
            <span style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</span>
          )}
        </div>
        <MetaBlock meta={msg.meta} />
        <div style={{ ...styles.ts, ...(isBot ? {} : { textAlign: 'right' }) }}>{time}</div>
      </div>
    </div>
  )
}
