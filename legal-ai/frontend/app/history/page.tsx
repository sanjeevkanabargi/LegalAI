'use client'

import { Card } from '@/components/ui/card'
import { MessageSquare, Clock } from 'lucide-react'

export default function HistoryPage() {
  const conversations = [
    { id: '1', title: 'Contract Review Discussion', date: '2024-08-05', messages: 12 },
    { id: '2', title: 'Case Law Analysis', date: '2024-08-04', messages: 8 },
    { id: '3', title: 'Legal Precedent Search', date: '2024-08-02', messages: 15 },
  ]

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Conversation History</h1>

      <div className="space-y-4">
        {conversations.map((conv) => (
          <Card key={conv.id} className="p-4 flex items-center gap-4">
            <MessageSquare className="h-8 w-8 text-blue-500" />
            <div className="flex-1">
              <p className="font-semibold">{conv.title}</p>
              <p className="text-sm text-muted-foreground flex items-center gap-1">
                <Clock className="h-3 w-3" />
                {conv.date}
              </p>
            </div>
            <span className="text-xs px-2 py-1 bg-secondary rounded">
              {conv.messages} messages
            </span>
          </Card>
        ))}
      </div>
    </div>
  )
}