'use client'

import { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Search as SearchIcon } from 'lucide-react'

export default function SearchPage() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await fetch('/api/search', {
      method: 'POST',
      body: JSON.stringify({ query, limit: 10 }),
    })
    const data = await res.json()
    setResults(data.results || [])
  }

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Document Search</h1>

      <form onSubmit={handleSearch} className="flex gap-2 mb-6">
        <Input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search legal documents..."
          className="flex-1"
        />
        <Button type="submit">
          <SearchIcon className="h-4 w-4" />
        </Button>
      </form>

      <div className="space-y-4">
        {results.length === 0 ? (
          <p className="text-muted-foreground">No results found. Try a search above.</p>
        ) : (
          results.map((result: any) => (
            <Card key={result.id} className="p-4">
              <p className="font-semibold">{result.document_id}</p>
              <p className="text-sm mt-2">{result.text?.substring(0, 200)}...</p>
            </Card>
          ))
        )}
      </div>
    </div>
  )
}