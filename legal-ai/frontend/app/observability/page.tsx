'use client'

import { useEffect, useState } from 'react'
import { Card } from '@/components/ui/card'
import { Activity, Clock, Cpu, Database, Loader2, CheckCircle, XCircle, RefreshCw } from 'lucide-react'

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

interface ResourceMetrics {
  cpu_percent: number
  memory_bytes: number
  disk_percent: number
}

export default function ObservabilityPage() {
  const [crawlerStatus, setCrawlerStatus] = useState<CrawlerStatus | null>(null)
  const [embeddingQueue, setEmbeddingQueue] = useState<EmbeddingQueue | null>(null)
  const [apiLatencies, setApiLatencies] = useState<ApiLatency[]>([])
  const [resources, setResources] = useState<ResourceMetrics | null>(null)
  const [loading, setLoading] = useState(false)

  const fetchData = async () => {
    setLoading(true)
    try {
      const [crawlerRes, embeddingRes, latencyRes, resourcesRes] = await Promise.all([
        fetch('/api/v1/observability/crawler/status'),
        fetch('/api/v1/observability/embedding/queue'),
        fetch('/api/v1/observability/api/latency'),
        fetch('/api/v1/observability/resources'),
      ])
      
      if (crawlerRes.ok) setCrawlerStatus(await crawlerRes.json())
      if (embeddingRes.ok) setEmbeddingQueue(await embeddingRes.json())
      if (latencyRes.ok) setApiLatencies(await latencyRes.json())
      if (resourcesRes.ok) setResources(await resourcesRes.json())
    } catch (error) {
      console.error('Failed to fetch observability data:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 5000) // Refresh every 5 seconds
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="container mx-auto p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">Observability</h1>
        <button 
          onClick={fetchData} 
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>
      
      {/* Stats Overview */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-8">
        <Card className="p-4">
          <div className="flex items-center gap-3">
            <Database className="h-8 w-8 text-blue-500" />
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

      {/* Resource Usage */}
      {resources && (
        <div className="grid gap-4 md:grid-cols-3 mb-8">
          <Card className="p-4">
            <div className="flex items-center gap-2">
              <Cpu className="h-5 w-5 text-purple-500" />
              <span className="font-medium">CPU Usage: {resources.cpu_percent}%</span>
            </div>
          </Card>
          <Card className="p-4">
            <div className="flex items-center gap-2">
              <Database className="h-5 w-5 text-blue-500" />
              <span className="font-medium">Memory: {(resources.memory_bytes / 1024 / 1024 / 1024).toFixed(2)} GB</span>
            </div>
          </Card>
          <Card className="p-4">
            <div className="flex items-center gap-2">
              <Activity className="h-5 w-5 text-orange-500" />
              <span className="font-medium">Disk: {resources.disk_percent}%</span>
            </div>
          </Card>
        </div>
      )}

      {/* API Latency */}
      <Card className="p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">API Latency (ms)</h2>
        <div className="space-y-2">
          {apiLatencies.map((latency, i) => (
            <div key={i} className="flex justify-between items-center text-sm border-b py-1">
              <span className="font-medium">{latency.service}</span>
              <span className="text-muted-foreground">{latency.endpoint}</span>
              <span className="font-mono bg-muted px-2 py-1 rounded">{latency.avg_latency_ms}ms</span>
            </div>
          ))}
        </div>
      </Card>

      {/* Crawler Status Details */}
      {crawlerStatus && (
        <Card className="p-6">
          <h2 className="text-xl font-semibold mb-4">Crawler Status Breakdown</h2>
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
        </Card>
      )}
    </div>
  )
}