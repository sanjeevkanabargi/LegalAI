'use client'

import { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Upload, FileText } from 'lucide-react'

export default function DocumentsPage() {
  const [documents, setDocuments] = useState([
    { id: '1', name: 'Contract_A.pdf', status: 'indexed', date: '2024-08-01' },
    { id: '2', name: 'Case_Law_B.pdf', status: 'processing', date: '2024-08-02' },
  ])

  return (
    <div className="container mx-auto p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Documents</h1>
        <Button>
          <Upload className="h-4 w-4 mr-2" />
          Upload Document
        </Button>
      </div>

      <div className="space-y-4">
        {documents.map((doc) => (
          <Card key={doc.id} className="p-4 flex items-center gap-4">
            <FileText className="h-8 w-8 text-blue-500" />
            <div className="flex-1">
              <p className="font-semibold">{doc.name}</p>
              <p className="text-sm text-muted-foreground">Uploaded: {doc.date}</p>
            </div>
            <span className="text-xs px-2 py-1 bg-secondary rounded">
              {doc.status}
            </span>
          </Card>
        ))}
      </div>
    </div>
  )
}