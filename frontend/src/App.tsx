import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import { GitBranch, Zap, Bot, Send, Loader2, CheckCircle, AlertCircle, User, RefreshCw } from 'lucide-react'
import './App.css'

interface Message {
  role: 'system' | 'user'
  content: string
}

function App() {
  const [repoUrl, setRepoUrl] = useState('')
  const [isIndexing, setIsIndexing] = useState(false)
  const [indexStatus, setIndexStatus] = useState<{type: 'success' | 'error', message: string} | null>(null)
  const [isIndexed, setIsIndexed] = useState(false)
  
  const [question, setQuestion] = useState('')
  const [isAsking, setIsAsking] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    { role: 'system', content: 'Welcome! Please index a GitHub repository above, then ask me anything about how the code works.' }
  ])

  const chatEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleIndex = async () => {
    if (!repoUrl) return;
    
    setIsIndexing(true)
    setIndexStatus(null)
    
    try {
      const response = await axios.post('/api/index', { repo_url: repoUrl })
      setIndexStatus({ type: 'success', message: response.data.message })
      setIsIndexed(true)
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || error.message || 'Failed to index repository'
      setIndexStatus({ type: 'error', message: errorMsg })
      setIsIndexed(false)
    } finally {
      setIsIndexing(false)
    }
  }

  const handleAsk = async () => {
    if (!question.trim() || !isIndexed) return;
    
    const userQ = question;
    setQuestion('')
    setMessages(prev => [...prev, { role: 'user', content: userQ }])
    setIsAsking(true)
    
    try {
      const response = await axios.post('/api/ask', { question: userQ })
      setMessages(prev => [...prev, { role: 'system', content: response.data.answer }])
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || error.message || 'Failed to get answer'
      setMessages(prev => [...prev, { role: 'system', content: `**Error:** ${errorMsg}` }])
    } finally {
      setIsAsking(false)
    }
  }

  const handleReset = async () => {
    try {
      await axios.post('/api/reset')
      setRepoUrl('')
      setIsIndexed(false)
      setIndexStatus(null)
      setMessages([
        { role: 'system', content: 'Session cleared! Please index a new GitHub repository.' }
      ])
    } catch (error) {
      console.error("Failed to reset session", error)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleAsk()
    }
  }

  return (
    <>
      {/* Background Orbs */}
      <div className="bg-orb orb-1"></div>
      <div className="bg-orb orb-2"></div>
      
      <main className="app-container glass-panel">
        <header className="header">
          <div className="logo-wrapper">
            <GitBranch size={32} />
            <h1>GitBrain<span style={{ color: 'var(--accent-color)' }}>.</span></h1>
            {isIndexed && (
              <button 
                onClick={handleReset} 
                className="btn-icon-only" 
                style={{ position: 'relative', right: 'auto', bottom: 'auto', marginLeft: 'auto', background: 'rgba(239, 68, 68, 0.2)', color: '#ef4444' }}
                title="Clear Session"
              >
                <RefreshCw size={18} />
              </button>
            )}
          </div>
          <p className="subtitle">Instantly understand any GitHub repository with AI.</p>
        </header>

        <section className="setup-section">
          <div className="input-group">
            <div className="input-icon-wrapper">
              <GitBranch className="input-icon" size={20} />
              <input 
                type="text" 
                className="repo-input"
                placeholder="https://github.com/username/repository" 
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleIndex()}
                disabled={isIndexing}
              />
            </div>
            <button 
              className="btn-primary" 
              onClick={handleIndex} 
              disabled={!repoUrl || isIndexing}
            >
              {isIndexing ? (
                <><Loader2 size={18} className="spin" /> Indexing...</>
              ) : (
                <>Index Repository <Zap size={18} /></>
              )}
            </button>
          </div>
          
          {indexStatus && (
            <div className={`status-message ${indexStatus.type}`}>
              {indexStatus.type === 'success' ? <CheckCircle size={16} /> : <AlertCircle size={16} />}
              <span>{indexStatus.message}</span>
            </div>
          )}
        </section>

        <section className="chat-section">
          <div className="chat-display">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                <div className="avatar">
                  {msg.role === 'system' ? <Bot size={20} /> : <User size={20} />}
                </div>
                <div className="msg-bubble">
                  {msg.role === 'system' ? (
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  ) : (
                    <p>{msg.content}</p>
                  )}
                </div>
              </div>
            ))}
            
            {isAsking && (
              <div className="message system">
                <div className="avatar"><Bot size={20} /></div>
                <div className="msg-bubble" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Loader2 size={16} className="spin" /> <i>Analyzing codebase...</i>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <div className="chat-input-wrapper">
            <textarea 
              className="chat-input"
              placeholder={isIndexed ? "Ask a question... (e.g. 'Where is authentication handled?')" : "Please index a repository first..."}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={!isIndexed || isAsking}
              rows={1}
            />
            <button 
              className="btn-icon-only" 
              onClick={handleAsk}
              disabled={!question.trim() || !isIndexed || isAsking}
            >
              <Send size={18} />
            </button>
          </div>
        </section>
      </main>
    </>
  )
}

export default App
