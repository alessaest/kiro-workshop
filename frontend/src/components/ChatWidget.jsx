import { useState, useRef, useEffect } from 'react'
import { sendChatMessage } from '../api'

const styles = {
  toggleBtn: {
    position: 'fixed',
    bottom: '1.5rem',
    right: '1.5rem',
    zIndex: 1000,
    width: '56px',
    height: '56px',
    borderRadius: '50%',
    background: '#1a1a2e',
    color: 'white',
    border: 'none',
    fontSize: '1.6rem',
    cursor: 'pointer',
    boxShadow: '0 4px 16px rgba(0,0,0,0.3)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'transform 0.2s',
  },
  panel: {
    position: 'fixed',
    bottom: '5rem',
    right: '1.5rem',
    zIndex: 1000,
    width: '360px',
    height: '480px',
    background: 'white',
    borderRadius: '16px',
    boxShadow: '0 8px 32px rgba(0,0,0,0.2)',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
  },
  header: {
    background: '#1a1a2e',
    color: 'white',
    padding: '0.85rem 1rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    flexShrink: 0,
  },
  headerTitle: {
    fontWeight: 700,
    fontSize: '1rem',
  },
  closeBtn: {
    background: 'none',
    border: 'none',
    color: 'white',
    fontSize: '1.1rem',
    cursor: 'pointer',
    lineHeight: 1,
    padding: '0.2rem 0.4rem',
    borderRadius: '4px',
    opacity: 0.8,
  },
  messageList: {
    flex: 1,
    overflowY: 'auto',
    padding: '1rem',
    display: 'flex',
    flexDirection: 'column',
    gap: '0.6rem',
  },
  bubbleUser: {
    alignSelf: 'flex-end',
    background: '#1a1a2e',
    color: 'white',
    padding: '0.55rem 0.9rem',
    borderRadius: '16px 16px 4px 16px',
    maxWidth: '80%',
    fontSize: '0.9rem',
    lineHeight: 1.4,
    wordBreak: 'break-word',
  },
  bubbleAssistant: {
    alignSelf: 'flex-start',
    background: '#f0f0f8',
    color: '#222',
    padding: '0.55rem 0.9rem',
    borderRadius: '16px 16px 16px 4px',
    maxWidth: '80%',
    fontSize: '0.9rem',
    lineHeight: 1.4,
    wordBreak: 'break-word',
  },
  bubbleError: {
    alignSelf: 'flex-start',
    background: '#fde8e8',
    color: '#c0392b',
    padding: '0.55rem 0.9rem',
    borderRadius: '16px 16px 16px 4px',
    maxWidth: '80%',
    fontSize: '0.9rem',
    lineHeight: 1.4,
    wordBreak: 'break-word',
  },
  bubbleLoading: {
    alignSelf: 'flex-start',
    background: '#f0f0f8',
    color: '#888',
    padding: '0.55rem 0.9rem',
    borderRadius: '16px 16px 16px 4px',
    fontSize: '1.1rem',
    letterSpacing: '0.15em',
  },
  inputRow: {
    display: 'flex',
    gap: '0.5rem',
    padding: '0.75rem',
    borderTop: '1px solid #eee',
    flexShrink: 0,
  },
  input: {
    flex: 1,
    padding: '0.55rem 0.85rem',
    border: '2px solid #ddd',
    borderRadius: '8px',
    fontSize: '0.9rem',
    outline: 'none',
    fontFamily: 'inherit',
  },
  sendBtn: {
    background: '#1a1a2e',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    padding: '0.55rem 1rem',
    cursor: 'pointer',
    fontWeight: 600,
    fontSize: '0.9rem',
    transition: 'background 0.2s',
  },
  sendBtnDisabled: {
    background: '#999',
    cursor: 'not-allowed',
  },
}

export default function ChatWidget() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [sessionId, setSessionId] = useState(null)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const bottomRef = useRef(null)

  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, loading])

  const handleSubmit = async () => {
    const text = input.trim()
    if (!text || loading) return

    setMessages(prev => [...prev, { role: 'user', text }])
    setLoading(true)
    setInput('')

    try {
      const response = await sendChatMessage(text, sessionId)
      if (response.session_id) setSessionId(response.session_id)
      if (response.error) {
        setMessages(prev => [...prev, { role: 'error', text: response.error }])
      } else {
        setMessages(prev => [...prev, { role: 'assistant', text: response.reply }])
      }
    } catch {
      setMessages(prev => [
        ...prev,
        { role: 'error', text: 'Could not reach the assistant. Please try again.' },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSubmit()
  }

  const getBubbleStyle = (role) => {
    if (role === 'user') return styles.bubbleUser
    if (role === 'error') return styles.bubbleError
    return styles.bubbleAssistant
  }

  return (
    <>
      {isOpen && (
        <div style={styles.panel}>
          <div style={styles.header}>
            <span style={styles.headerTitle}>ShopMart Assistant</span>
            <button style={styles.closeBtn} onClick={() => setIsOpen(false)} aria-label="Close chat">✕</button>
          </div>

          <div style={styles.messageList}>
            {messages.map((msg, i) => (
              <div key={i} style={getBubbleStyle(msg.role)}>{msg.text}</div>
            ))}
            {loading && <div style={styles.bubbleLoading}>...</div>}
            <div ref={bottomRef} />
          </div>

          <div style={styles.inputRow}>
            <input
              style={styles.input}
              type="text"
              placeholder="Ask me anything..."
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
              aria-label="Chat message input"
            />
            <button
              style={{ ...styles.sendBtn, ...(loading ? styles.sendBtnDisabled : {}) }}
              onClick={handleSubmit}
              disabled={loading}
              aria-label="Send message"
            >
              Send
            </button>
          </div>
        </div>
      )}

      <button
        style={styles.toggleBtn}
        onClick={() => setIsOpen(o => !o)}
        aria-label="Toggle chat"
      >
        💬
      </button>
    </>
  )
}
