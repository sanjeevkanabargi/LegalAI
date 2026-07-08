'use client'

import { Card } from '@/components/ui/card'
import { FileText, MessageSquare, Search, Activity } from 'lucide-react'

export default function DashboardPage() {
  const stats = [
    { label: 'Documents', value: '128', icon: FileText, color: 'text-blue-500' },
    { label: 'Conversations', value: '42', icon: MessageSquare, color: 'text-green-500' },
    { label: 'Searches', value: '1,024', icon: Search, color: 'text-purple-500' },
    { label: 'API Calls', value: '2,567', icon: Activity, color: 'text-orange-500' },
  ]

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">LegalAI Dashboard</h1>
      
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-8">
        {stats.map((stat) => (
          <Card key={stat.label} className="p-4">
            <div className="flex items-center gap-3">
              <stat.icon className={`h-8 w-8 ${stat.color}`} />
              <div>
                <p className="text-2xl font-bold">{stat.value}</p>
                <p className="text-sm text-muted-foreground">{stat.label}</p>
              </div>
            </div>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card className="p-6">
          <h2 className="text-xl font-semibold mb-4">Recent Documents</h2>
          <p className="text-muted-foreground">No documents uploaded yet.</p>
        </Card>
        
        <Card className="p-6">
          <h2 className="text-xl font-semibold mb-4">Active Conversations</h2>
          <p className="text-muted-foreground">No active conversations.</p>
        </Card>
      </div>
    </div>
  )
}