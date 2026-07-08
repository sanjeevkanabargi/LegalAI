'use client'

import { Card } from '@/components/ui/card'
import { Activity, Clock, Cpu, Database } from 'lucide-react'

export default function ObservabilityPage() {
  const metrics = [
    { label: 'Request Rate', value: '142/min', icon: Activity, color: 'text-blue-500' },
    { label: 'Latency', value: '45ms', icon: Clock, color: 'text-green-500' },
    { label: 'CPU Usage', value: '23%', icon: Cpu, color: 'text-purple-500' },
    { label: 'Memory', value: '1.2GB', icon: Database, color: 'text-orange-500' },
  ]

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Observability</h1>
      
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-8">
        {metrics.map((metric) => (
          <Card key={metric.label} className="p-4">
            <div className="flex items-center gap-3">
              <metric.icon className={`h-8 w-8 ${metric.color}`} />
              <div>
                <p className="text-2xl font-bold">{metric.value}</p>
                <p className="text-sm text-muted-foreground">{metric.label}</p>
              </div>
            </div>
          </Card>
        ))}
      </div>

      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Recent Logs</h2>
        <p className="text-muted-foreground">No logs available.</p>
      </Card>
    </div>
  )
}