import { useState, useEffect } from 'react'
import { Search, ChevronDown, ChevronUp, BookOpen, Zap } from 'lucide-react'

export default function LawsExplorer() {
  const [violations, setViolations] = useState([])
  const [categories, setCategories] = useState([])
  const [speedLimits, setSpeedLimits] = useState(null)
  const [query,  setQuery]  = useState('')
  const [catFilter, setCatFilter] = useState('')
  const [expanded, setExpanded] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    Promise.all([
      fetch('/api/violations').then(r => r.json()),
      fetch('/api/speed-limits').then(r => r.json()),
    ]).then(([vData, sl]) => {
      setViolations(vData.violations)
      setCategories(vData.categories)
      setSpeedLimits(sl)
      setLoading(false)
    }).catch(() => { setError('Failed to load. Is the backend running?'); setLoading(false) })
  }, [])

  const filtered = violations.filter(v => {
    const matchCat = !catFilter || v.category === catFilter
    const matchQ   = !query || v.name.toLowerCase().includes(query.toLowerCase()) ||
                     v.description.toLowerCase().includes(query.toLowerCase()) ||
                     v.section.toLowerCase().includes(query.toLowerCase()) ||
                     v.keywords?.some(k => k.includes(query.toLowerCase()))
    return matchCat && matchQ
  })

  const fmtFine = (n) => `₹${n.toLocaleString('en-IN')}`

  const severityColor = (fine) => {
    if (fine >= 10000) return 'text-red-400 bg-red-400/10'
    if (fine >= 5000)  return 'text-orange-400 bg-orange-400/10'
    if (fine >= 1000)  return 'text-yellow-400 bg-yellow-400/10'
    return 'text-green-400 bg-green-400/10'
  }

  if (loading) return (
    <div className="flex items-center justify-center h-64 text-slate-500">
      <div className="text-center space-y-3">
        <div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p>Loading laws database…</p>
      </div>
    </div>
  )

  return (
    <div className="space-y-5 animate-fade-in">
      {/* Header */}
      <div className="card p-5 flex items-center gap-3">
        <div className="w-10 h-10 bg-brand-600/20 border border-brand-500/30 rounded-xl flex items-center justify-center">
          <BookOpen className="w-5 h-5 text-brand-400" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Browse Traffic Laws</h2>
          <p className="text-sm text-slate-400">Motor Vehicles (Amendment) Act, 2019 · {violations.length} violations indexed</p>
        </div>
      </div>

      {error && <div className="card p-4 text-red-400 border-red-500/30">{error}</div>}

      {/* Search + filter */}
      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search violations, sections, keywords…"
            className="input pl-10"
          />
        </div>
        <select value={catFilter} onChange={e => setCatFilter(e.target.value)} className="select w-48">
          <option value="">All categories</option>
          {categories.map(c => <option key={c.id} value={c.id}>{c.icon} {c.name}</option>)}
        </select>
      </div>

      {/* Speed limits quick card */}
      {speedLimits && !query && !catFilter && (
        <div className="card p-5">
          <div className="flex items-center gap-2 mb-4">
            <Zap className="w-4 h-4 text-yellow-400" />
            <h3 className="font-semibold text-white">Speed Limits (India)</h3>
            <span className="badge bg-yellow-400/10 text-yellow-400 border border-yellow-400/20">km/h</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-700">
                  <th className="pb-2 font-medium">Road Type</th>
                  <th className="pb-2 font-medium text-center">Car/Jeep</th>
                  <th className="pb-2 font-medium text-center">Bike</th>
                  <th className="pb-2 font-medium text-center">Bus/Truck</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {[
                  ['🛣️ Expressway',       speedLimits.expressway],
                  ['🛣️ National Highway', speedLimits.national_highway],
                  ['🛣️ State Highway',    speedLimits.state_highway],
                  ['🏙️ Urban Area',       speedLimits.urban_area],
                ].map(([label, sl]) => (
                  <tr key={label} className="text-slate-300">
                    <td className="py-2">{label}</td>
                    <td className="py-2 text-center font-mono text-brand-300">{sl.car_jeep_van}</td>
                    <td className="py-2 text-center font-mono text-brand-300">{sl.motorcycle}</td>
                    <td className="py-2 text-center font-mono text-brand-300">{sl.bus_truck}</td>
                  </tr>
                ))}
                <tr className="text-slate-300">
                  <td className="py-2">🏫 School/Hospital Zone</td>
                  <td colSpan={3} className="py-2 text-center font-mono text-red-400">{speedLimits.school_hospital_zone.all} (all vehicles)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Results count */}
      <p className="text-sm text-slate-500 px-1">{filtered.length} violation{filtered.length !== 1 ? 's' : ''} found</p>

      {/* Violation cards */}
      <div className="space-y-2">
        {filtered.map(v => {
          const isOpen = expanded === v.id
          const firstFine = v.penalties.first_offense.fine
          const repFine   = v.penalties.repeat_offense.fine
          const sc = severityColor(firstFine)

          return (
            <div key={v.id} className="card overflow-hidden transition-all duration-200">
              <button
                onClick={() => setExpanded(isOpen ? null : v.id)}
                className="w-full p-4 text-left flex items-center justify-between gap-4 hover:bg-road-card/30 transition-colors"
              >
                <div className="flex items-center gap-3 flex-1 min-w-0">
                  <span className={`badge px-2.5 py-1 rounded-lg font-mono text-xs ${sc}`}>
                    {fmtFine(firstFine)}
                  </span>
                  <div className="min-w-0">
                    <p className="font-medium text-white truncate">{v.name}</p>
                    <p className="text-xs text-slate-500">{v.section}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <span className="text-xs bg-road-dark px-2 py-0.5 rounded text-slate-400 hidden sm:inline">
                    {categories.find(c => c.id === v.category)?.icon} {categories.find(c => c.id === v.category)?.name}
                  </span>
                  {isOpen ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
                </div>
              </button>

              {isOpen && (
                <div className="px-4 pb-4 border-t border-slate-700/50 pt-4 animate-fade-in space-y-3">
                  <p className="text-sm text-slate-300">{v.description}</p>

                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div className="bg-road-dark/50 rounded-lg p-3">
                      <p className="text-xs text-slate-500">First offence fine</p>
                      <p className={`font-bold text-lg ${sc.split(' ')[0]}`}>{fmtFine(firstFine)}</p>
                      {v.penalties.first_offense.imprisonment && (
                        <p className="text-xs text-red-400 mt-0.5">+ {v.penalties.first_offense.imprisonment} imprisonment</p>
                      )}
                    </div>
                    <div className="bg-road-dark/50 rounded-lg p-3">
                      <p className="text-xs text-slate-500">Repeat offence fine</p>
                      <p className={`font-bold text-lg ${severityColor(repFine).split(' ')[0]}`}>{fmtFine(repFine)}</p>
                      {v.penalties.repeat_offense.imprisonment && (
                        <p className="text-xs text-red-400 mt-0.5">+ {v.penalties.repeat_offense.imprisonment} imprisonment</p>
                      )}
                    </div>
                  </div>

                  {v.penalties.first_offense.other && (
                    <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-3 text-xs text-amber-300">
                      ⚠️ Additional: {v.penalties.first_offense.other}
                    </div>
                  )}

                  <p className="text-xs text-slate-600">
                    Applicable to: {v.vehicle_types.includes('all') ? 'All vehicle types' : v.vehicle_types.map(t => t.replace('_', ' ')).join(', ')}
                  </p>
                </div>
              )}
            </div>
          )
        })}

        {filtered.length === 0 && (
          <div className="card p-10 text-center text-slate-500">
            <Search className="w-8 h-8 mx-auto mb-3 opacity-30" />
            <p>No violations match your search.</p>
          </div>
        )}
      </div>
    </div>
  )
}
