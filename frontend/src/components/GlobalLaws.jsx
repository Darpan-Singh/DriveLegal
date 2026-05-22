import { useState, useEffect } from 'react'
import { Globe, ChevronDown, ChevronUp, Phone } from 'lucide-react'

export default function GlobalLaws() {
  const [countries, setCountries] = useState([])
  const [selected,  setSelected]  = useState(null)
  const [loading,   setLoading]   = useState(true)
  const [error,     setError]     = useState(null)

  useEffect(() => {
    fetch('/api/global-laws')
      .then(r => r.json())
      .then(d => { setCountries(d.countries); setLoading(false) })
      .catch(() => { setError('Failed to load. Is the backend running?'); setLoading(false) })
  }, [])

  if (loading) return (
    <div className="flex items-center justify-center h-64 text-slate-500">
      <div className="text-center space-y-3">
        <div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p>Loading global laws…</p>
      </div>
    </div>
  )

  const active = countries.find(c => c.code === selected)

  return (
    <div className="space-y-5 animate-fade-in">
      {/* Header */}
      <div className="card p-5 flex items-center gap-3">
        <div className="w-10 h-10 bg-brand-600/20 border border-brand-500/30 rounded-xl flex items-center justify-center">
          <Globe className="w-5 h-5 text-brand-400" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">International Traffic Laws</h2>
          <p className="text-sm text-slate-400">Compare road rules across {countries.length} countries</p>
        </div>
      </div>

      {error && <div className="card p-4 text-red-400 border-red-500/30">{error}</div>}

      {/* Country grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {countries.map(c => (
          <button
            key={c.code}
            onClick={() => setSelected(selected === c.code ? null : c.code)}
            className={`card p-4 text-left transition-all duration-200 hover:border-brand-500/50 ${
              selected === c.code ? 'border-brand-500 bg-brand-600/10' : ''
            }`}
          >
            <p className="text-3xl mb-2">{c.flag}</p>
            <p className="font-semibold text-sm text-white leading-tight">{c.name}</p>
            <p className="text-xs text-slate-500 mt-0.5">Drive {c.drive_side} · {c.speed_units}</p>
          </button>
        ))}
      </div>

      {/* Detail panel */}
      {active && (
        <div className="card p-6 space-y-5 animate-slide-up border-brand-500/30">
          {/* Country header */}
          <div className="flex items-center gap-4">
            <span className="text-5xl">{active.flag}</span>
            <div>
              <h3 className="text-2xl font-bold text-white">{active.name}</h3>
              <div className="flex flex-wrap gap-2 mt-2">
                {[
                  { label: `Drive: ${active.drive_side}`, color: 'bg-blue-400/10 text-blue-300 border-blue-400/20' },
                  { label: active.speed_units, color: 'bg-purple-400/10 text-purple-300 border-purple-400/20' },
                  { label: `BAC: ${active.bac_limit * 100 === 0 ? 'Zero tolerance' : `${active.bac_limit * 100}mg%`}`, color: active.bac_limit === 0 ? 'bg-red-400/10 text-red-300 border-red-400/20' : 'bg-orange-400/10 text-orange-300 border-orange-400/20' },
                ].map(b => (
                  <span key={b.label} className={`badge border px-2.5 py-1 ${b.color}`}>{b.label}</span>
                ))}
              </div>
            </div>
          </div>

          {/* Key rules */}
          <div>
            <h4 className="font-semibold text-white mb-3">Key Traffic Rules</h4>
            <ul className="space-y-2">
              {active.key_rules.map((rule, i) => (
                <li key={i} className="flex items-start gap-2.5 text-sm text-slate-300">
                  <span className="w-5 h-5 bg-brand-600/20 text-brand-400 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 mt-0.5">{i + 1}</span>
                  {rule}
                </li>
              ))}
            </ul>
          </div>

          {/* Emergency numbers */}
          <div>
            <h4 className="font-semibold text-white mb-3 flex items-center gap-2">
              <Phone className="w-4 h-4 text-brand-400" /> Emergency Numbers
            </h4>
            <div className="flex flex-wrap gap-2">
              {Object.entries(active.emergency_numbers).map(([k, v]) => (
                <a key={k} href={`tel:${v}`}
                  className="flex items-center gap-2 bg-road-dark/70 border border-slate-700 hover:border-brand-500/50 rounded-xl px-4 py-2.5 transition-colors">
                  <span className="text-xs text-slate-400 capitalize">{k.replace(/_/g, ' ')}</span>
                  <span className="font-mono font-bold text-brand-300">{v}</span>
                </a>
              ))}
            </div>
          </div>

          {/* Notable fact */}
          {active.notable && (
            <div className="bg-brand-600/10 border border-brand-500/20 rounded-xl p-4 text-sm text-brand-200">
              💡 {active.notable}
            </div>
          )}
        </div>
      )}

      {/* Comparison table */}
      <div className="card p-5">
        <h3 className="font-semibold text-white mb-4">Quick Comparison — BAC Limits</h3>
        <div className="space-y-2">
          {[...countries].sort((a, b) => a.bac_limit - b.bac_limit).map(c => {
            const pct = c.bac_limit === 0 ? 0 : (c.bac_limit / 0.08) * 100
            const color = c.bac_limit === 0 ? 'bg-red-500' : c.bac_limit <= 0.05 ? 'bg-orange-500' : 'bg-yellow-500'
            return (
              <div key={c.code} className="flex items-center gap-3 text-sm">
                <span className="w-6 text-lg">{c.flag}</span>
                <span className="w-24 text-slate-400 text-xs">{c.name}</span>
                <div className="flex-1 bg-road-dark rounded-full h-2">
                  <div className={`h-2 rounded-full ${color}`} style={{ width: `${Math.max(pct, c.bac_limit === 0 ? 3 : 0)}%` }} />
                </div>
                <span className={`w-20 text-right font-mono text-xs ${c.bac_limit === 0 ? 'text-red-400' : 'text-slate-300'}`}>
                  {c.bac_limit === 0 ? 'Zero (0%)' : `${(c.bac_limit * 100).toFixed(0)}mg%`}
                </span>
              </div>
            )
          })}
        </div>
        <p className="text-xs text-slate-600 mt-3">Lower/zero BAC = stricter enforcement. UAE has zero tolerance.</p>
      </div>
    </div>
  )
}
