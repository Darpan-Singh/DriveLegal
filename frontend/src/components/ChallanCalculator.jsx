import { useState, useEffect } from 'react'
import { Calculator, AlertTriangle, CheckCircle, ExternalLink, RefreshCw } from 'lucide-react'

const VEHICLE_TYPES = [
  { id: 'all',          label: 'Any / Not sure' },
  { id: 'two_wheeler',  label: 'Two-Wheeler (Bike/Scooter)' },
  { id: 'four_wheeler', label: 'Four-Wheeler (Car/SUV/Jeep)' },
  { id: 'three_wheeler',label: 'Three-Wheeler (Auto)' },
  { id: 'heavy_vehicle',label: 'Heavy Vehicle (Truck/Bus)' },
  { id: 'commercial',   label: 'Commercial Vehicle' },
]

export default function ChallanCalculator() {
  const [violations, setViolations] = useState([])
  const [states,     setStates]     = useState([])
  const [categories, setCategories] = useState([])

  const [selectedViolation, setSelectedViolation] = useState('')
  const [selectedState,     setSelectedState]     = useState('')
  const [vehicleType,       setVehicleType]        = useState('all')
  const [repeatOffender,    setRepeatOffender]     = useState(false)
  const [selectedCategory,  setSelectedCategory]   = useState('')

  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    Promise.all([
      fetch('/api/violations').then(r => r.json()),
      fetch('/api/states').then(r => r.json()),
    ]).then(([vData, sData]) => {
      setViolations(vData.violations)
      setCategories(vData.categories)
      setStates(sData.states)
    }).catch(() => setError('Failed to load data. Is the backend running?'))
  }, [])

  const filteredViolations = selectedCategory
    ? violations.filter(v => v.category === selectedCategory)
    : violations

  const calculate = async () => {
    if (!selectedViolation) return
    setLoading(true)
    setError(null)
    try {
      const res = await fetch('/api/challan/calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          violation_id: selectedViolation,
          state: selectedState || null,
          repeat_offender: repeatOffender,
        }),
      })
      const data = await res.json()
      setResult(data)
    } catch {
      setError('Calculation failed. Please ensure the backend server is running.')
    }
    setLoading(false)
  }

  const reset = () => {
    setResult(null)
    setSelectedViolation('')
    setSelectedState('')
    setVehicleType('all')
    setRepeatOffender(false)
    setSelectedCategory('')
    setError(null)
  }

  const severity = (fine) => {
    if (fine >= 10000) return { label: 'Severe', color: 'text-red-400', bg: 'bg-red-400/10 border-red-400/30' }
    if (fine >= 5000)  return { label: 'High',   color: 'text-orange-400', bg: 'bg-orange-400/10 border-orange-400/30' }
    if (fine >= 1000)  return { label: 'Moderate', color: 'text-yellow-400', bg: 'bg-yellow-400/10 border-yellow-400/30' }
    return                     { label: 'Low',    color: 'text-green-400', bg: 'bg-green-400/10 border-green-400/30' }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Title */}
      <div className="card p-6">
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-brand-600/20 border border-brand-500/30 rounded-xl flex items-center justify-center">
            <Calculator className="w-5 h-5 text-brand-400" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">Challan Calculator</h2>
            <p className="text-sm text-slate-400">Calculate exact fine based on violation, state, and offence history</p>
          </div>
        </div>
      </div>

      {error && (
        <div className="card p-4 border-red-500/30 bg-red-500/5 flex items-center gap-3 text-red-400">
          <AlertTriangle className="w-5 h-5 flex-shrink-0" />
          {error}
        </div>
      )}

      {!result ? (
        <div className="card p-6 space-y-5">
          {/* Category filter */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Filter by Category</label>
            <select value={selectedCategory} onChange={e => { setSelectedCategory(e.target.value); setSelectedViolation('') }} className="select">
              <option value="">All categories</option>
              {categories.map(c => <option key={c.id} value={c.id}>{c.icon} {c.name}</option>)}
            </select>
          </div>

          {/* Violation */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Traffic Violation <span className="text-red-400">*</span>
            </label>
            <select value={selectedViolation} onChange={e => setSelectedViolation(e.target.value)} className="select">
              <option value="">Select a violation…</option>
              {filteredViolations.map(v => (
                <option key={v.id} value={v.id}>{v.name} ({v.section})</option>
              ))}
            </select>
          </div>

          {/* Vehicle type */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Vehicle Type</label>
            <select value={vehicleType} onChange={e => setVehicleType(e.target.value)} className="select">
              {VEHICLE_TYPES.map(vt => <option key={vt.id} value={vt.id}>{vt.label}</option>)}
            </select>
          </div>

          {/* State */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">State (for state-specific fines)</label>
            <select value={selectedState} onChange={e => setSelectedState(e.target.value)} className="select">
              <option value="">National baseline (any state)</option>
              {states.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>

          {/* Repeat offender */}
          <div className="flex items-center gap-3 p-4 bg-road-dark/50 rounded-xl border border-slate-700">
            <input
              type="checkbox"
              id="repeat"
              checked={repeatOffender}
              onChange={e => setRepeatOffender(e.target.checked)}
              className="w-4 h-4 accent-brand-500"
            />
            <label htmlFor="repeat" className="text-sm text-slate-300 cursor-pointer">
              Repeat offender — this is not the first time for this violation
              <span className="block text-xs text-slate-500 mt-0.5">Repeat offenses typically carry 2× the fine</span>
            </label>
          </div>

          <button
            onClick={calculate}
            disabled={!selectedViolation || loading}
            className="btn-primary w-full py-3 text-base"
          >
            {loading ? 'Calculating…' : 'Calculate Challan'}
          </button>
        </div>
      ) : (
        /* Result card */
        <div className="space-y-4 animate-slide-up">
          {(() => {
            const sv = severity(result.applicable_fine)
            return (
              <>
                {/* Fine amount hero */}
                <div className={`card p-6 border ${sv.bg}`}>
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <p className="text-sm text-slate-400 mb-1">Total Fine Amount</p>
                      <p className={`text-5xl font-bold ${sv.color}`}>
                        ₹{result.applicable_fine.toLocaleString('en-IN')}
                      </p>
                      {result.state_info && result.state_info.fine !== result.national_fine && (
                        <p className="text-xs text-slate-400 mt-1">
                          National baseline: ₹{result.national_fine.toLocaleString('en-IN')}
                          {' '}→ {result.state_info.state_name} override: ₹{result.state_info.fine.toLocaleString('en-IN')}
                        </p>
                      )}
                    </div>
                    <span className={`badge border ${sv.bg} ${sv.color}`}>{sv.label}</span>
                  </div>

                  {/* Violation info */}
                  <div className="bg-road-dark/50 rounded-xl p-4 space-y-2 text-sm">
                    <p className="font-semibold text-white">{result.violation.name}</p>
                    <p className="text-slate-400 text-xs">{result.violation.description}</p>
                    <p className="text-slate-500 text-xs">📖 {result.violation.section}, MV (Amendment) Act 2019</p>
                  </div>
                </div>

                {/* Details */}
                <div className="card p-5 space-y-3">
                  <h3 className="font-semibold text-white">Penalty Details</h3>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    {[
                      ['Offence Type', repeatOffender ? 'Repeat offender' : 'First offence'],
                      ['National Fine', `₹${result.national_fine.toLocaleString('en-IN')}`],
                      ...(result.imprisonment ? [['Imprisonment', result.imprisonment]] : []),
                      ...(result.violation.penalties.first_offense.other ? [['Additional Penalty', result.violation.penalties.first_offense.other]] : []),
                    ].map(([k, v]) => (
                      <div key={k} className="bg-road-dark/50 rounded-lg p-3">
                        <p className="text-xs text-slate-500">{k}</p>
                        <p className="text-slate-200 font-medium mt-0.5">{v}</p>
                      </div>
                    ))}
                  </div>

                  {result.additional_penalty && (
                    <div className="flex items-start gap-2 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3 text-xs text-amber-300">
                      <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                      {result.additional_penalty}
                    </div>
                  )}
                </div>

                {/* State info */}
                {result.state_info && (
                  <div className="card p-5">
                    <h3 className="font-semibold text-white mb-3">📍 {result.state_info.state_name} Info</h3>
                    <div className="flex gap-3 text-sm">
                      {result.state_info.helpline && (
                        <a href={`tel:${result.state_info.helpline}`}
                          className="flex-1 bg-road-dark/50 rounded-xl p-3 text-center hover:bg-road-card transition-colors">
                          <p className="text-xs text-slate-500">Traffic Helpline</p>
                          <p className="text-brand-400 font-mono mt-1">{result.state_info.helpline}</p>
                        </a>
                      )}
                      {result.state_info.echallan_portal && (
                        <a href={result.state_info.echallan_portal} target="_blank" rel="noopener"
                          className="flex-1 bg-brand-600/20 border border-brand-500/30 rounded-xl p-3 text-center hover:bg-brand-600/30 transition-colors flex flex-col items-center justify-center gap-1">
                          <ExternalLink className="w-4 h-4 text-brand-400" />
                          <p className="text-xs text-brand-300 font-medium">Pay E-Challan Online</p>
                        </a>
                      )}
                    </div>
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-3">
                  <button onClick={reset} className="btn-secondary flex-1 flex items-center justify-center gap-2">
                    <RefreshCw className="w-4 h-4" /> New Calculation
                  </button>
                  <a href={result.payment_portal} target="_blank" rel="noopener"
                    className="btn-primary flex-1 flex items-center justify-center gap-2">
                    <ExternalLink className="w-4 h-4" /> Pay E-Challan
                  </a>
                </div>
              </>
            )
          })()}
        </div>
      )}
    </div>
  )
}
