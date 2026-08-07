import { useState } from 'react'
import ChatPane, { type GraphData } from '../components/ChatPane'
import GraphPane from '../components/GraphPane'

export default function Query() {
  const [graph, setGraph] = useState<GraphData>({ nodes: [], links: [] })

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 max-w-7xl mx-auto p-4 md:p-6 min-h-[70vh]">
      <div className="col-span-1">
        <ChatPane onGraph={setGraph} />
      </div>
      <div className="col-span-1 min-h-[60vh] lg:min-h-[70vh]">
        <GraphPane data={graph} />
      </div>
    </div>
  )
}
