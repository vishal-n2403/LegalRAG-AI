import { useRef, useEffect, useState } from 'react'
import ForceGraph2D, { ForceGraphMethods } from 'react-force-graph-2d'

function colorForGroup(group: string) {
  if (group === 'statute') return '#facc15' // yellow
  if (group === 'case') return '#60a5fa' // blue
  return '#34d399' // green
}

export default function GraphPane({ data }: { data: { nodes: any[]; links: any[] } | null }) {
  const fgRef = useRef<ForceGraphMethods>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [dims, setDims] = useState({ w: 800, h: 600 })

  // Resize graph with window
  useEffect(() => {
    const handleResize = () => {
      if (containerRef.current) {
        setDims({
          w: containerRef.current.clientWidth,
          h: containerRef.current.clientHeight
        })
      }
    }
    handleResize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  // Auto fit when new data comes
  useEffect(() => {
    if (data && data.nodes?.length > 0) {
      const timeout = setTimeout(() => {
        fgRef.current?.zoomToFit(400, 80)
      }, 400) // delay to allow render
      return () => clearTimeout(timeout)
    }
  }, [data])

  return (
    <div
      ref={containerRef}
      className="glass p-4 md:p-6 h-full w-full flex justify-center items-center"
    >
      {data && data.nodes?.length > 0 ? (
        <ForceGraph2D
          ref={fgRef}
          graphData={data as any}
          width={dims.w}
          height={dims.h}
          backgroundColor="rgba(0,0,0,0)"
          nodeRelSize={6}
          linkColor={() => '#34d399'}
          linkDirectionalParticles={2}
          linkDirectionalParticleSpeed={0.004}
          cooldownTicks={60}
          d3VelocityDecay={0.3}
          linkCurvature={0.15}
          nodeCanvasObject={(node: any, ctx, globalScale) => {
            const label = node.label || ''
            const fontSize = 12 / globalScale
            const radius = 6
            ctx.beginPath()
            ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI, false)
            ctx.fillStyle = colorForGroup(node.group)
            ctx.fill()
            ctx.font = `${fontSize}px Inter, sans-serif`
            ctx.textAlign = 'left'
            ctx.textBaseline = 'middle'
            ctx.fillStyle = 'white'
            ctx.fillText(label, node.x + radius + 6, node.y)
          }}
          linkCanvasObjectMode={() => 'after'}
          linkCanvasObject={(link: any, ctx, globalScale) => {
            const label = link.label || ''
            if (!label) return
            const start = link.source
            const end = link.target
            if (!start || !end) return
            const midX = (start.x + end.x) / 2
            const midY = (start.y + end.y) / 2
            const fontSize = 11 / globalScale
            ctx.font = `${fontSize}px Inter, sans-serif`
            const textWidth = ctx.measureText(label).width
            const bgMargin = 3
            ctx.fillStyle = 'rgba(0,0,0,0.5)'
            ctx.fillRect(midX - textWidth / 2 - bgMargin, midY - fontSize / 2 - bgMargin, textWidth + bgMargin * 2, fontSize + bgMargin * 2)
            ctx.textAlign = 'center'
            ctx.textBaseline = 'middle'
            ctx.fillStyle = '#f0fdf4'
            ctx.fillText(label, midX, midY)
          }}
        />
      ) : (
        <p className="text-white/60 text-sm">No graph data available</p>
      )}
    </div>
  )
}
