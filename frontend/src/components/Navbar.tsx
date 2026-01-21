import { Link, NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <header className="sticky top-0 z-50 backdrop-blur-xs bg-[rgba(6,19,35,0.55)] border-b border-brand-stroke">
      <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="text-xl font-extrabold flex items-center gap-2 rounded-lg px-1 focus:outline-none focus:ring-2 focus:ring-brand-gold">
          <span aria-hidden>⚖️</span>
          <span className="text-gradient">LegalSystems</span>
        </Link>
        <nav className="space-x-6 text-sm">
          <NavLink to="/" className={({isActive})=> isActive? 'text-brand-gold' : 'text-brand-muted hover:text-brand-text hover:underline underline-offset-8 decoration-brand-teal/70'}>Home</NavLink>
          <NavLink to="/query" className={({isActive})=> isActive? 'text-brand-gold' : 'text-brand-muted hover:text-brand-text hover:underline underline-offset-8 decoration-brand-teal/70'}>Query</NavLink>
          <NavLink to="/about" className={({isActive})=> isActive? 'text-brand-gold' : 'text-brand-muted hover:text-brand-text hover:underline underline-offset-8 decoration-brand-teal/70'}>About</NavLink>
        </nav>
      </div>
    </header>
  )
}

