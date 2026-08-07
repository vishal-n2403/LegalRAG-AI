import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { useState } from 'react'

export default function Home() {
  return (
    <div className="max-w-7xl mx-auto px-4 md:px-6 py-12 md:py-16">
      {/* Hero with decorative orbs */}
      <section className="relative max-w-5xl mx-auto text-center pt-16 md:pt-24 px-4">
        <div className="absolute -top-24 -left-24 w-56 h-56 rounded-full bg-brand-violet/30 blur-2xl float" />
        <div className="absolute -top-10 -right-16 w-72 h-72 rounded-full bg-brand-teal/25 blur-2xl float" />

        <h1 className="text-5xl md:text-6xl font-extrabold text-gradient fade-up">LegalSystems</h1>
        <p className="mt-4 text-lg md:text-xl text-brand-muted fade-up" style={{animationDelay:'80ms'}}>
          Ask Indian legal questions and explore linked statutes, precedents, and judges through a verifiable knowledge graph.
        </p>
        <div className="mt-8 fade-up" style={{animationDelay:'140ms'}}>
          <Link to="/query" className="gold-btn inline-block px-7 py-3">Start Query</Link>
        </div>
        <div className="mt-6 flex justify-center gap-3 fade-up" style={{animationDelay:'200ms'}}>
          {['Citations','Graph Trace','Indian Law','Explainable'].map((c,i)=>(
            <span key={i} className="glass px-3 py-1 text-sm text-brand-muted hover-lift">{c}</span>
          ))}
        </div>
      </section>

      {/* Feature grid */}
      <section className="max-w-7xl mx-auto px-4 md:px-6 mt-14 grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          {title:'Hybrid legal search', desc:'Keyword + semantic + graph-aware retrieval fused for the most relevant results.', icon:'search'},
          {title:'Explainable answers', desc:'Every response is tied to citations and visible relations.', icon:'sparkles'},
          {title:'Indian law first', desc:'Built around IPC/CrPC and Supreme Court jurisprudence; ready to expand.', icon:'scale'},
        ].map((f, i)=>(
          <article key={i} className="glass hover-lift p-6 group relative overflow-hidden">
            {/* glow */}
            <div className="absolute -top-16 -right-16 w-56 h-56 rounded-full bg-gradient-to-br from-brand-teal/25 via-brand-violet/20 to-transparent blur-2xl group-hover:scale-110 transition-transform" />

            {/* icon */}
            <div className="w-10 h-10 rounded-xl bg-[rgba(255,255,255,0.08)] border border-[rgba(255,255,255,0.16)] flex items-center justify-center text-brand-teal pulse-ring">
              {f.icon === 'search' && (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" className="opacity-90"><path d="M21 21l-4.3-4.3M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15z" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
              )}
              {f.icon === 'sparkles' && (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4L12 3z" stroke="currentColor" strokeWidth="1.6"/></svg>
              )}
              {f.icon === 'scale' && (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M12 3v18M4 9l4 7 4-7H4zm8 0l4 7 4-7h-8z" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>
              )}
            </div>

            <h3 className="mt-4 text-lg font-semibold" style={{color:'#F1F6FF'}}>{f.title}</h3>
            <p className="mt-2 text-brand-muted">{f.desc}</p>

            {/* hover reveal chips */}
            <div className="mt-4 flex gap-2 translate-y-2 opacity-0 transition-all duration-200 group-hover:translate-y-0 group-hover:opacity-100">
              <span className="glass px-2 py-1 text-xs text-brand-muted">Cites</span>
              <span className="glass px-2 py-1 text-xs text-brand-muted">Interprets</span>
              <span className="glass px-2 py-1 text-xs text-brand-muted">Overrules</span>
            </div>
          </article>
        ))}
      </section>

      {/* Benefits tabs */}
      <section className="max-w-7xl mx-auto px-4 md:px-6 mt-10">
        <BenefitsTabs />
      </section>

      {/* Footer */}
      <footer className="mt-14 text-center text-sm text-brand-muted">
        &copy; LegalSystems · <Link to="/about" className="underline underline-offset-4" style={{color:'#2CD4D9'}}>About</Link>
      </footer>
    </div>
  )
}

function BenefitsTabs() {
  const [tab, setTab] = useState<'speed'|'confidence'|'prep'>('speed')

  const tabs = [
    {key:'speed', label:'Speed'},
    {key:'confidence', label:'Confidence'},
    {key:'prep', label:'Preparation'},
  ] as const

  const content: Record<typeof tabs[number]['key'], {title:string, body:string}> = {
    speed: { title:'Move fast, start strong', body:'Reduce hours of reading to minutes by starting from fused, citation-backed points.' },
    confidence: { title:'Trust the trace', body:'See how an answer forms via graph edges and inline references—no hidden leaps.' },
    prep: { title:'Ready for the room', body:'Drafting, moot prep, or study—stay anchored to authentic legal sources you can verify.' },
  }

  return (
    <div className="glass p-6">
      <div className="flex gap-2">
        {tabs.map(t=> (
          <button key={t.key}
            onClick={()=>setTab(t.key as any)}
            className={`px-4 py-2 rounded-lg border transition ${tab===t.key ? 'border-[rgba(244,180,0,1)] bg-[rgba(244,180,0,0.08)] text-white' : 'border-[rgba(255,255,255,0.16)] text-brand-muted hover:text-white'}`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="mt-5 grid grid-cols-1 md:grid-cols-[1.2fr_.8fr] gap-6 items-center">
        <div className="fade-up">
          <h4 className="text-xl font-semibold" style={{color:'#F1F6FF'}}>{content[tab].title}</h4>
          <p className="mt-2 text-brand-muted">{content[tab].body}</p>
        </div>
        <div className="relative h-24 glass overflow-hidden fade-up">
          <div className="absolute inset-0 bg-gradient-to-r from-brand-violet/20 via-transparent to-brand-teal/20" />
          <div className="h-2 w-3/4 bg-brand-teal/60 rounded-full mt-6 mx-6" />
          <div className="h-2 w-1/2 bg-brand-violet/60 rounded-full mt-4 mx-6" />
          <div className="h-2 w-2/3 bg-[rgba(244,180,0,0.7)] rounded-full mt-4 mx-6" />
        </div>
      </div>
    </div>
  )
}
