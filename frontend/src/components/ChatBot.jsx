import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { Send, Bot, User, Trash2, RotateCcw } from 'lucide-react'

const QUICK_REPLIES = [
  'Fine for no helmet in Delhi?',
  'Drunk driving penalty',
  'Speed limit on highway',
  'Documents required while driving',
  'How to pay e-challan?',
  'Traffic laws in UAE',
  'Fine for using mobile phone?',
  'Overloading penalty for trucks',
]

const CACHE_KEY = 'dl_chat_history'

const apiFetch = async (message, state = null, vehicle_type = null) => {
  const cached = localStorage.getItem(`dl_chat_${btoa(message).slice(0, 32)}`)
  if (cached) return JSON.parse(cached)

  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, state, vehicle_type }),
  })
  if (!res.ok) throw new Error('API error')
  const data = await res.json()
  localStorage.setItem(`dl_chat_${btoa(message).slice(0, 32)}`, JSON.stringify(data))
  return data
}

export default function ChatBot() {
  const [messages, setMessages] = useState(() => {
    try { return JSON.parse(localStorage.getItem(CACHE_KEY)) || [greet()] }
    catch { return [greet()] }
  })
  const [input, setInput]       = useState('')
  const [loading, setLoading]   = useState(false)
  const bottomRef               = useRef(null)
  const inputRef                = useRef(null)

  function greet() {
    return {
      id: Date.now(),
      role: 'bot',
      text: `👋 **Welcome to DriveLegal!**\n\nI'm your AI traffic law assistant. I can help you with:\n\n• Traffic violation fines & penalties (India)\n• State-specific challan amounts\n• Speed limits and road rules\n• Required driving documents\n• International traffic laws\n• How to pay e-challans\n\nAsk me anything — or pick a quick question below!`,
      ts: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    }
  }

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    localStorage.setItem(CACHE_KEY, JSON.stringify(messages))
  }, [messages])

  const send = async (text) => {
    const msg = text || input.trim()
    if (!msg || loading) return
    setInput('')

    const userMsg = { id: Date.now(), role: 'user', text: msg, ts: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)

    try {
      const loc = JSON.parse(localStorage.getItem('dl_location') || '{}')
      const data = await apiFetch(msg, loc.state || null)
      setMessages(prev => [...prev, {
        id: Date.now() + 1, role: 'bot', text: data.reply,
        intent: data.intent,
        ts: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }])
    } catch {
      setMessages(prev => [...prev, {
        id: Date.now() + 1, role: 'bot',
        text: "⚠️ Couldn't reach the server. Please check the backend is running (`uvicorn main:app --reload` in the `/backend` folder).",
        ts: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }])
    }
    setLoading(false)
    inputRef.current?.focus()
  }

  const clearChat = () => {
    setMessages([greet()])
    localStorage.removeItem(CACHE_KEY)
  }

  return (
    <div className="flex flex-col h-[calc(100vh-12rem)] max-h-[700px]">
      {/* Chat header */}
      <div className="card p-4 mb-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-brand-600/20 rounded-xl flex items-center justify-center border border-brand-500/30">
            <Bot className="w-5 h-5 text-brand-400" />
          </div>
          <div>
            <p className="font-semibold text-white">DriveLegal AI</p>
            <p className="text-xs text-brand-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-brand-400 rounded-full animate-pulse inline-block" />
              Online · India + Global laws
            </p>
          </div>
        </div>
        <button onClick={clearChat} className="btn-secondary p-2 rounded-lg" title="Clear chat">
          <Trash2 className="w-4 h-4" />
        </button>
      </div>

      {/* Messages */}
      <div className="card flex-1 overflow-y-auto p-4 space-y-4 mb-3">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex gap-3 animate-fade-in ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
            {/* Avatar */}
            <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center text-sm ${
              msg.role === 'bot' ? 'bg-brand-600/20 border border-brand-500/30' : 'bg-road-card'
            }`}>
              {msg.role === 'bot' ? <Bot className="w-4 h-4 text-brand-400" /> : <User className="w-4 h-4 text-slate-400" />}
            </div>

            {/* Bubble */}
            <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
              msg.role === 'bot'
                ? 'bg-road-panel border border-slate-700/50 text-slate-200'
                : 'bg-brand-700 text-white rounded-tr-sm'
            }`}>
              {msg.role === 'bot'
                ? <div className="chat-md text-sm leading-relaxed">
                    <ReactMarkdown>{msg.text}</ReactMarkdown>
                  </div>
                : <p className="text-sm">{msg.text}</p>
              }
              <p className="text-xs text-slate-500 mt-1.5 text-right">{msg.ts}</p>
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex gap-3 animate-fade-in">
            <div className="w-8 h-8 rounded-full bg-brand-600/20 border border-brand-500/30 flex items-center justify-center">
              <Bot className="w-4 h-4 text-brand-400" />
            </div>
            <div className="bg-road-panel border border-slate-700/50 rounded-2xl px-4 py-3 flex items-center gap-1.5">
              <div className="typing-dot" /><div className="typing-dot" /><div className="typing-dot" />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Quick replies */}
      <div className="flex gap-2 flex-wrap mb-3 px-1">
        {QUICK_REPLIES.slice(0, 4).map((qr) => (
          <button key={qr} onClick={() => send(qr)} disabled={loading}
            className="text-xs bg-road-panel hover:bg-road-card border border-slate-700 text-slate-300 hover:text-white px-3 py-1.5 rounded-full transition-all duration-200 disabled:opacity-50">
            {qr}
          </button>
        ))}
      </div>

      {/* Input bar */}
      <div className="card p-3 flex gap-2">
        <input
          ref={inputRef}
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && send()}
          placeholder="Ask about traffic laws, fines, or road rules…"
          className="input"
          disabled={loading}
        />
        <button onClick={() => send()} disabled={!input.trim() || loading}
          className="btn-primary px-4 flex-shrink-0">
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}
