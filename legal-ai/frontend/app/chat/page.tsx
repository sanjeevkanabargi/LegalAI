'use client'

import { useState, useEffect, useRef } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Send, FileText, Search, BarChart3, Settings, Loader2, CheckCircle, XCircle, Clock } from 'lucide-react'
import { useChatStore } from '@/lib/store/chat-store'
import { useObservabilityStore } from '@/lib/store/observability-store'
import { CitationCard } from '@/components/ui/citation-card'

interface SearchResult {
  id: string
  document_id: string
  text: string
  score?: number
  metadata?: Record<string, any>
}

interface CrawlerStatus {
  total_documents: number
  pending: number
  processing: number
  completed: number
  failed: number
}

interface EmbeddingQueue {
  queue_size: number
  processing: number
  failed: number
}

interface ApiLatency {
  service: string
  endpoint: string
  avg_latency_ms: number
}

export default function ChatPage() {
  const [input, setInput] = useState('')
  const [activeTab, setActiveTab] = useState<'chat' | 'search' | 'similarity' | 'metadata' | 'observability'>('chat')
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])
  const [vectorInput, setVectorInput] = useState('')
  const [similarityResults, setSimilarityResults] = useState<SearchResult[]>([])
  const [caseName, setCaseName] = useState('')
  const [judgeName, setJudgeName] = useState('')
  const [sectionName, setSectionName] = useState('')
  const [metadataResults, setMetadataResults] = useState<SearchResult[]>([])
  
  // Observability state
  const [crawlerStatus, setCrawlerStatus] = useState<CrawlerStatus | null>(null)
  const [embeddingQueue, setEmbeddingQueue] = useState<EmbeddingQueue | null>(null)
  const [apiLatencies, setApiLatencies] = useState<ApiLatency[]>([])
  const [observabilityLoading, setObservabilityLoading] = useState(false)
  
  const { messages, addMessage, updateLastMessage, isLoading, setLoading } = useChatStore()
  const { apiRequests, addRequest, clearRequests } = useObservabilityStore()
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Track API requests
  const trackRequest = async (url: string, options: RequestInit, endpoint: string, method: string) => {
    const startTime = Date.now()
    addRequest({
      timestamp: new Date().toISOString(),
      endpoint,
      method,
      status: 'pending',
      responseTime: 0,
      responseSize: 0,
    })
    
    try {
      const response = await fetch(url, options)
      const responseTime = Date.now() - startTime
      const responseSize = response.headers.get('content-length') || '0'
      
      // Update the last request with actual status
      const lastRequest = apiRequests[0]
      // Note: In a real app, you'd want to update the specific request
      
      return { response, responseTime, responseSize, status: response.ok ? 'success' : 'error' }
    } catch (error) {
      return { error, responseTime: Date.now() - startTime, status: 'error' }
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim()) return

    const userQuery = input
    addMessage({ role: 'user', content: userQuery })
    setInput('')
    setLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userQuery }),
      })

      const responseTime = 0
      addRequest({
        timestamp: new Date().toISOString(),
        endpoint: '/api/chat',
        method: 'POST',
        status: response.ok ? 'success' : 'error',
        responseTime,
        responseSize: 0,
      })

      if (!response.ok) {
        throw new Error('Failed to get streaming response')
      }

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let streamedContent = ''

      addMessage({ role: 'assistant', content: '' })

      while (reader) {
        const { done, value } = await reader.read()
        if (done) break
        streamedContent += decoder.decode(value)
        updateLastMessage(streamedContent)
      }
    } catch (error) {
      console.error('Chat error:', error)
      addMessage({ role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' })
    } finally {
      setLoading(false)
    }
  }

  // Search handlers
  const handleHybridSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!searchQuery.trim()) return
    
    const startTime = Date.now()
    try {
      const response = await fetch('/api/v1/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery, limit: 10 }),
      })
      const responseTime = Date.now() - startTime
      
      addRequest({
        timestamp: new Date().toISOString(),
        endpoint: '/api/v1/search',
        method: 'POST',
        status: response.ok ? 'success' : 'error',
        responseTime,
        responseSize: JSON.stringify(searchResults).length,
      })
      
      const data = await response.json()
      setSearchResults(data.results || [])
    } catch (error) {
      console.error('Search error:', error)
    }
  }

  const handleSimilaritySearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!vectorInput.trim()) return
    
    const startTime = Date.now()
    try {
      // Parse vector string to array of floats
      const vector = vectorInput.split(',').map((v: string) => parseFloat(v.trim()))
      
      const response = await fetch('/api/v1/search/similarity', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ vector, limit: 10 }),
      })
      const responseTime = Date.now() - startTime
      
      addRequest({
        timestamp: new Date().toISOString(),
        endpoint: '/api/v1/search/similarity',
        method: 'POST',
        status: response.ok ? 'success' : 'error',
        responseTime,
        responseSize: JSON.stringify(similarityResults).length,
      })
      
      const data = await response.json()
      setSimilarityResults(data.results || [])
    } catch (error) {
      console.error('Similarity search error:', error)
    }
  }

  const handleMetadataSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    
    const startTime = Date.now()
    try {
      let endpoint = '/api/v1/search/case/'
      let param = caseName
      
      if (judgeName) {
        endpoint = '/api/v1/search/judge/'
        param = judgeName
      } else if (sectionName) {
        endpoint = '/api/v1/search/section/'
        param = sectionName
      }
      
      const response = await fetch(`${endpoint}${encodeURIComponent(param)}`, {
        method: 'GET',
      })
      const responseTime = Date.now() - startTime
      
      addRequest({
        timestamp: new Date().toISOString(),
        endpoint: endpoint.split('{')[0],
        method: 'GET',
        status: response.ok ? 'success' : 'error',
        responseTime,
        responseSize: JSON.stringify(metadataResults).length,
      })
      
      const data = await response.json()
      setMetadataResults(data.results || [])
    } catch (error) {
      console.error('Metadata search error:', error)
    }
  }

  // Load observability data
  const loadObservabilityData = async () => {
    setObservabilityLoading(true)
    try {
      const [crawlerRes, embeddingRes, latencyRes] = await Promise.all([
        fetch('/api/v1/observability/crawler/status'),
        fetch('/api/v1/observability/embedding/queue'),
        fetch('/api/v1/observability/api/latency'),
      ])
      
      if (crawlerRes.ok) setCrawlerStatus(await crawlerRes.json())
      if (embeddingRes.ok) setEmbeddingQueue(await embeddingRes.json())
      if (latencyRes.ok) setApiLatencies(await latencyRes.json())
    } catch (error) {
      console.error('Failed to load observability data:', error)
    } finally {
      setObservabilityLoading(false)
    }
  }

  useEffect(() => {
    if (activeTab === 'observability') {
      loadObservabilityData()
    }
  }, [activeTab])

  return (
    <div className="flex h-screen flex-col">
      {/* Header with Tabs */}
      <header className="border-b p-4">
        <div className="flex items-center justify-between mb-2">
          <h1 className="text-xl font-semibold">LegalAI Assistant</h1>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" onClick={() => clearRequests()}>
              Clear History
            </Button>
          </div>
        </div>
        
        {/* Tab Navigation */}
        <div className="flex gap-1 border-b">
          {[
            { id: 'chat', label: 'Chat', icon: Send },
            { id: 'search', label: 'Hybrid Search', icon: FileText },
            { id: 'similarity', label: 'Similarity Search', icon: Search },
            { id: 'metadata', label: 'Metadata Search', icon: Settings },
            { id: 'observability', label: 'Observability', icon: BarChart3 },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${
                activeTab === tab.id
                  ? 'bg-primary text-primary-foreground'
                  : 'text-muted-foreground hover:bg-muted'
              }`}
            >
              <tab.icon className="h-4 w-4" />
              {tab.label}
            </button>
          ))}
        </div>
      </header>

      {/* Main Content Area */}
      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'chat' && (
          <div className="max-w-3xl mx-auto space-y-4">
            {messages.length === 0 ? (
              <div className="text-center text-muted-foreground py-8">
                <p>Ask me anything about legal documents!</p>
              </div>
            ) : (
              messages.map((msg, i) => (
                <div key={i} className={msg.role === 'user' ? 'text-right' : 'text-left'}>
                  <div className="inline-block max-w-2xl">
                    <Card className="p-4 mb-2">
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                    </Card>
                    {msg.citations && <CitationCard citations={msg.citations} />}
                  </div>
                </div>
              ))
            )}
            <div ref={messagesEndRef} />
          </div>
        )}

        {activeTab === 'search' && (
          <div className="max-w-3xl mx-auto space-y-4">
            <form onSubmit={handleHybridSearch} className="flex gap-2">
              <Input
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Enter search query..."
                className="flex-1"
              />
              <Button type="submit" disabled={!searchQuery.trim()}>
                <Search className="h-4 w-4" />
              </Button>
            </form>

            <div className="space-y-3">
              {searchResults.map((result) => (
                <Card key={result.id} className="p-4">
                  <div className="flex justify-between items-start mb-2">
                    <p className="font-semibold">{result.document_id}</p>
                    {result.score && (
                      <span className="text-xs bg-muted px-2 py-1 rounded">
                        Score: {result.score.toFixed(4)}
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {result.text?.substring(0, 200)}...
                  </p>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'similarity' && (
          <div className="max-w-3xl mx-auto space-y-4">
            <form onSubmit={handleSimilaritySearch} className="flex gap-2">
              <Input
                value={vectorInput}
                onChange={(e) => setVectorInput(e.target.value)}
                placeholder="Enter vector (comma-separated floats)..."
                className="flex-1"
              />
              <Button type="submit" disabled={!vectorInput.trim()}>
                <Search className="h-4 w-4" />
              </Button>
            </form>

            <div className="space-y-3">
              {similarityResults.map((result) => (
                <Card key={result.id} className="p-4">
                  <p className="font-semibold mb-2">{result.document_id}</p>
                  <p className="text-sm text-muted-foreground">
                    {result.text?.substring(0, 200)}...
                  </p>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'metadata' && (
          <div className="max-w-3xl mx-auto space-y-4">
            <form onSubmit={handleMetadataSearch} className="space-y-3">
              <div className="grid grid-cols-3 gap-2">
                <Input
                  value={caseName}
                  onChange={(e) => setCaseName(e.target.value)}
                  placeholder="Case name..."
                />
                <Input
                  value={judgeName}
                  onChange={(e) => setJudgeName(e.target.value)}
                  placeholder="Judge name..."
                />
                <Input
                  value={sectionName}
                  onChange={(e) => setSectionName(e.target.value)}
                  placeholder="Section..."
                />
              </div>
              <Button type="submit" disabled={!caseName && !judgeName && !sectionName}>
                Search
              </Button>
            </form>

            <div className="space-y-3">
              {metadataResults.map((result) => (
                <Card key={result.id} className="p-4">
                  <p className="font-semibold mb-2">{result.document_id}</p>
                  {result.metadata && (
                    <div className="text-xs text-muted-foreground mb-2">
                      Case: {result.metadata.case_name} | Judge: {result.metadata.judge}
                    </div>
                  )}
                  <p className="text-sm">{result.text?.substring(0, 200)}...</p>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'observability' && (
          <div className="max-w-4xl mx-auto space-y-6">
            {/* Stats Overview */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              <Card className="p-4">
                <div className="flex items-center gap-3">
                  <FileText className="h-8 w-8 text-blue-500" />
                  <div>
                    <p className="text-2xl font-bold">{crawlerStatus?.total_documents || 0}</p>
                    <p className="text-sm text-muted-foreground">Total Documents</p>
                  </div>
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center gap-3">
                  <Loader2 className="h-8 w-8 text-orange-500" />
                  <div>
                    <p className="text-2xl font-bold">{embeddingQueue?.queue_size || 0}</p>
                    <p className="text-sm text-muted-foreground">Embedding Queue</p>
                  </div>
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center gap-3">
                  <CheckCircle className="h-8 w-8 text-green-500" />
                  <div>
                    <p className="text-2xl font-bold">{crawlerStatus?.completed || 0}</p>
                    <p className="text-sm text-muted-foreground">Completed</p>
                  </div>
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center gap-3">
                  <XCircle className="h-8 w-8 text-red-500" />
                  <div>
                    <p className="text-2xl font-bold">{crawlerStatus?.failed || 0}</p>
                    <p className="text-sm text-muted-foreground">Failed</p>
                  </div>
                </div>
              </Card>
            </div>

            {/* Crawler Status */}
            <Card className="p-4">
              <h3 className="font-semibold mb-3">Crawler Status</h3>
              {crawlerStatus && (
                <div className="grid grid-cols-4 gap-4 text-center">
                  <div>
                    <p className="text-lg font-bold text-blue-500">{crawlerStatus.pending}</p>
                    <p className="text-xs text-muted-foreground">Pending</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-orange-500">{crawlerStatus.processing}</p>
                    <p className="text-xs text-muted-foreground">Processing</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-green-500">{crawlerStatus.completed}</p>
                    <p className="text-xs text-muted-foreground">Completed</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-red-500">{crawlerStatus.failed}</p>
                    <p className="text-xs text-muted-foreground">Failed</p>
                  </div>
                </div>
              )}
            </Card>

            {/* API Latency */}
            <Card className="p-4">
              <h3 className="font-semibold mb-3">API Latency (ms)</h3>
              <div className="space-y-2">
                {apiLatencies.map((latency, i) => (
                  <div key={i} className="flex justify-between items-center text-sm">
                    <span>{latency.service} - {latency.endpoint}</span>
                    <span className="font-mono bg-muted px-2 py-1 rounded">{latency.avg_latency_ms}ms</span>
                  </div>
                ))}
              </div>
            </Card>

            {/* Request History */}
            <Card className="p-4">
              <h3 className="font-semibold mb-3">API Request History</h3>
              <div className="max-h-64 overflow-y-auto space-y-1">
                {apiRequests.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No requests yet.</p>
                ) : (
                  apiRequests.map((req) => (
                    <div key={req.id} className="flex items-center justify-between text-xs py-1 border-b">
                      <div className="flex items-center gap-2">
                        <span className="font-mono">{req.method}</span>
                        <span className="text-muted-foreground">{req.endpoint}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Clock className="h-3 w-3" />
                        <span>{req.responseTime}ms</span>
                        <span className={`px-1 rounded ${
                          req.status === 'success' ? 'bg-green-100 text-green-700' :
                          req.status === 'error' ? 'bg-red-100 text-red-700' :
                          'bg-yellow-100 text-yellow-700'
                        }`}>
                          {req.status}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        )}
      </div>

      {/* Input Area - Only for Chat and Search tabs */}
      {(activeTab === 'chat' || activeTab === 'search' || activeTab === 'similarity' || activeTab === 'metadata') && (
        <form 
          onSubmit={activeTab === 'chat' ? handleSubmit : activeTab === 'search' ? handleHybridSearch : activeTab === 'similarity' ? handleSimilaritySearch : handleMetadataSearch} 
          className="border-t p-4 flex gap-2 max-w-3xl mx-auto w-full"
        >
          <Input
            value={activeTab === 'chat' ? input : activeTab === 'search' ? searchQuery : activeTab === 'similarity' ? vectorInput : caseName}
            onChange={(e) => {
              if (activeTab === 'chat') setInput(e.target.value)
              else if (activeTab === 'search') setSearchQuery(e.target.value)
              else if (activeTab === 'similarity') setVectorInput(e.target.value)
              else if (activeTab === 'metadata') setCaseName(e.target.value)
            }}
            placeholder={
              activeTab === 'chat' ? 'Ask about legal documents...' :
              activeTab === 'search' ? 'Enter search query...' :
              activeTab === 'similarity' ? 'Enter vector...' :
              'Enter case name...'
            }
            disabled={isLoading}
          />
          <Button type="submit" disabled={isLoading}>
            {isLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </Button>
        </form>
      )}
    </div>
  )
}