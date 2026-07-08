'use client'

import { Card } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'

export default function SettingsPage() {
  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Settings</h1>

      <div className="space-y-6 max-w-2xl">
        <Card className="p-6">
          <h2 className="text-xl font-semibold mb-4">API Configuration</h2>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium">Gemini API Key</label>
              <Input type="password" placeholder="Enter API key" />
            </div>
            <div>
              <label className="text-sm font-medium">Ollama URL</label>
              <Input placeholder="http://localhost:11434" />
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <h2 className="text-xl font-semibold mb-4">Preferences</h2>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium">Max Context Tokens</label>
              <Input type="number" defaultValue="8192" />
            </div>
            <div>
              <label className="text-sm font-medium">Temperature</label>
              <Input type="number" step="0.1" defaultValue="0.7" />
            </div>
          </div>
        </Card>

        <Button>Save Settings</Button>
      </div>
    </div>
  )
}