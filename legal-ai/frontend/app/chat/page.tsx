'use client'

import { useState, useEffect, useRef } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Send, FileText } from 'lucide-react'
import { useChatStore } from '@/lib/store/chat-store'
import { CitationCard } from '@/components/ui/citation-card'

export default function ChatPage() {
  const [input, setInput] = useState('')
  const { messages, addMessage, isLoading } = useChatStore()
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim()) return

    addMessage({ role: 'user', content: input })
    setInput('')

    // Stream response from AI Orchestrator
    const response = await fetch('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ query: input }),
    })

    const reader = response.body?.getReader()
    const decoder = new TextDecoder()
    let streamedContent = ''

    while (reader) {
      const { done, value } = await reader.read()
      if (done) break
      streamedContent += decoder.decode(value)
      addMessage({ role: 'assistant', content: streamedContent })
    }
  }

  return (
    <div className="flex flex-col h-screen">
      <header className="border-b p-4">
        <h1 className="text-xl font-semibold">LegalAI Chat</h1>
      </header>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, i) => (
          <div key={i} className={msg.role === 'user' ? 'text-right' : 'text-left'}>
            <div className="inline-block max-w-3xl">
              <Card className="p-4 mb-2">
                <p className="whitespace-pre-wrap">{msg.content}</p>
              </Card>
              {msg.citations && <CitationCard citations={msg.citations} />}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="border-t p-4 flex gap-2">
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about legal documents..."
          disabled={isLoading}
        />
        <Button type="submit" disabled={isLoading || !input.trim()}>
          <Send className="h-4 w-4" />
        </Button>
      </form>
    </div>
  )
}