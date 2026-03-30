import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import './App.css'

const API_URL = 'http://localhost:5000/api'

function App() {
  const [messages, setMessages] = useState([
    { 
      id: 1, 
      role: 'assistant', 
      content: "Hey! I'm RepoRoast - the chatbot that judges your GitHub repos 🔥\n\nDrop a GitHub repo URL and I'll analyze it, rate it, and give you an honest roast!\n\nJust send me something like: `https://github.com/facebook/react` or `facebook/react`" 
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const detectRepoUrl = (text) => {
    const patterns = [
      /https?:\/\/github\.com\/([^\s\/]+)\/([^\s\/]+)/,
      /^([^\s\/]+)\/([^\s\/]+)$/
    ]
    
    for (const pattern of patterns) {
      const match = text.match(pattern)
      if (match) {
        return `https://github.com/${match[1]}/${match[2].replace('.git', '')}`
      }
    }
    return null
  }

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return

    const userMessage = { id: Date.now(), role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    const loadingMessage = { id: Date.now() + 1, role: 'assistant', content: '🔥 Roasting...', isLoading: true }
    setMessages(prev => [...prev, loadingMessage])

    try {
      const repoUrl = detectRepoUrl(input.trim())
      
      if (repoUrl) {
        const response = await axios.post(`${API_URL}/analyze`, { repo_url: repoUrl })
        const { analysis, roast, repo_info } = response.data
        
        const resultMessage = {
          id: Date.now() + 2,
          role: 'assistant',
          content: roast,
          isAnalysis: true,
          analysis: analysis,
          repoInfo: repo_info
        }
        
        setMessages(prev => [...prev.filter(m => !m.isLoading), resultMessage])
      } else {
        const response = await axios.post(`${API_URL}/chat`, { message: input })
        
        const botMessage = {
          id: Date.now() + 2,
          role: 'assistant',
          content: response.data.response,
          isFallback: response.data.uses_fallback
        }
        
        setMessages(prev => [...prev.filter(m => !m.isLoading), botMessage])
      }
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 2,
        role: 'assistant',
        content: error.response?.data?.error || 'Oops! Something went wrong. Try again!',
        isError: true
      }
      setMessages(prev => [...prev.filter(m => !m.isLoading), errorMessage])
    }

    setIsLoading(false)
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const getRatingColor = (rating) => {
    if (rating.includes('S-Tier')) return '#FFD700'
    if (rating.includes('A-Tier')) return '#10B981'
    if (rating.includes('B-Tier')) return '#3B82F6'
    if (rating.includes('C-Tier')) return '#F59E0B'
    if (rating.includes('D-Tier')) return '#F97316'
    return '#EF4444'
  }

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          <span className="logo-icon">🔥</span>
          <h1>RepoRoast</h1>
        </div>
        <p className="tagline">The brutal GitHub repo analyzer</p>
      </header>

      <main className="chat-container">
        <div className="messages">
          {messages.map(message => (
            <div key={message.id} className={`message ${message.role} ${message.isError ? 'error' : ''}`}>
              <div className="avatar">
                {message.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content">
                {message.isLoading ? (
                  <div className="loading">
                    <span className="dot">.</span>
                    <span className="dot">.</span>
                    <span className="dot">.</span>
                  </div>
                ) : (
                  <>
                    <p>{message.content}</p>
                    {message.isAnalysis && message.analysis && (
                      <div className="analysis-card">
                        <div className="score-section">
                          <div className="score" style={{ borderColor: getRatingColor(message.analysis.rating) }}>
                            <span className="score-value">{message.analysis.score}</span>
                            <span className="score-label">/ 100</span>
                          </div>
                          <div className="rating" style={{ color: getRatingColor(message.analysis.rating) }}>
                            {message.analysis.rating}
                          </div>
                        </div>
                        
                        <div className="repo-stats">
                          <div className="stat">
                            <span className="stat-value">⭐ {message.repoInfo.stars}</span>
                            <span className="stat-label">Stars</span>
                          </div>
                          <div className="stat">
                            <span className="stat-value">🍴 {message.repoInfo.forks}</span>
                            <span className="stat-label">Forks</span>
                          </div>
                          <div className="stat">
                            <span className="stat-value">📝 {message.repoInfo.commits_count}</span>
                            <span className="stat-label">Commits</span>
                          </div>
                          <div className="stat">
                            <span className="stat-value">👥 {message.repoInfo.contributors_count}</span>
                            <span className="stat-label">Contributors</span>
                          </div>
                        </div>

                        <div className="factors">
                          <h4>📊 Analysis Factors</h4>
                          <ul>
                            {message.analysis.factors.map((factor, i) => (
                              <li key={i}>{factor}</li>
                            ))}
                          </ul>
                        </div>

                        <div className="repo-info">
                          <h4>📁 Repository Info</h4>
                          <p><strong>Name:</strong> {message.repoInfo.name}</p>
                          {message.repoInfo.description && <p><strong>Desc:</strong> {message.repoInfo.description}</p>}
                          <p><strong>Language:</strong> {message.repoInfo.language || 'N/A'}</p>
                          <p><strong>License:</strong> {message.repoInfo.license}</p>
                        </div>
                      </div>
                    )}
                    {message.isFallback && (
                      <span className="fallback-note">💡 Try sending a GitHub repo URL for a detailed analysis!</span>
                    )}
                  </>
                )}
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-container">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Paste a GitHub repo URL..."
            disabled={isLoading}
          />
          <button onClick={sendMessage} disabled={isLoading || !input.trim()}>
            {isLoading ? '⏳' : '🔥'}
          </button>
        </div>
      </main>
    </div>
  )
}

export default App
