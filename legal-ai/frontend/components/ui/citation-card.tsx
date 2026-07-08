'use client'

import { Card } from '@/components/ui/card'

interface Citation {
  id: string
  source: string
  page?: number
}

interface CitationCardProps {
  citations: Citation[]
}

export function CitationCard({ citations }: CitationCardProps) {
  if (!citations || citations.length === 0) return null

  return (
    <Card className="mt-2 p-3 bg-muted/50">
      <p className="text-xs font-semibold mb-2">Citations:</p>
      <div className="flex flex-wrap gap-2">
        {citations.map((citation) => (
          <span
            key={citation.id}
            className="text-xs px-2 py-1 bg-secondary rounded"
          >
            [{citation.id}] {citation.source}
            {citation.page && ` (p. ${citation.page})`}
          </span>
        ))}
      </div>
    </Card>
  )
}