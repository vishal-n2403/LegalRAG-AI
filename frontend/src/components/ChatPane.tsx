import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { motion } from 'framer-motion'

export interface GraphData {
  nodes: { id: number; label: string; group: string }[]
  links: { source: number; target: number; label: string }[]
}

function cleanMarkdown(answer: string): string {
  if (!answer) return ''
  // Strip ```markdown ... ``` or ``` ... ``` fences if present
  const fenced = answer.trim()
  const fenceStart = /^```(?:markdown)?\s*/i
  const fenceEnd = /```\s*$/
  if (fenceStart.test(fenced) && fenceEnd.test(fenced)) {
    return fenced.replace(fenceStart, '').replace(fenceEnd, '').trim()
  }
  return answer
}

export default function ChatPane({ onGraph }: { onGraph: (g: any) => void }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const contentRef = useRef<HTMLDivElement>(null)

  const submit = async () => {
    const q = question.trim()
    if (!q) return
    setLoading(true)
    setError('')
    setAnswer('')
    try {
      const res = await fetch('http://127.0.0.1:8000/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: q })
      })
      if (!res.ok) throw new Error(await res.text())
      const data = await res.json()
      const cleaned = cleanMarkdown(data.answer || '')
      setAnswer(cleaned)
      onGraph(data.graph || { nodes: [], links: [] })
    } catch (e: any) {
      setError(e?.message || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  // Auto-scroll to top when new content arrives
  useEffect(() => {
    if (contentRef.current) contentRef.current.scrollTo({ top: 0, behavior: 'smooth' })
  }, [answer])

  return (
    <div className="glass p-4 md:p-6 h-full flex flex-col gap-4">
      <div className="glass flex items-center gap-3 px-3 py-2">
        <input
          className="flex-1 bg-transparent placeholder-brand-muted text-brand-text focus:outline-none"
          placeholder="Enter a legal query (e.g., Dowry death conviction under Section 304B IPC)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter') submit() }}
        />
        <button
          onClick={submit}
          disabled={loading}
          className="gold-btn rounded-lg px-4 py-2 disabled:opacity-50"
        >
          {loading ? 'Searching…' : 'Search'}
        </button>
      </div>

      <motion.div
        layout
        ref={contentRef}
        className="flex-1 overflow-auto glass p-5"
      >
        {error && <div className="text-red-400 text-sm mb-2">{error}</div>}
        {loading && <div className="animate-pulse text-brand-muted">Running LegalRAG and fetching graph…</div>}
        {!loading && !answer && <div className="text-brand-muted italic">Results will appear here.</div>}
        {!!answer && (
          <article className="prose prose-invert max-w-none prose-headings:text-brand-text prose-p:text-brand-text prose-strong:text-brand-text">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{answer}</ReactMarkdown>
          </article>
        )}
      </motion.div>
    </div>
  )
}
