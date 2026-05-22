import { MapPin, Shield } from 'lucide-react'
import { useState, useEffect } from 'react'

export default function Header() {
  const [location, setLocation] = useState(null)
  const [locLoading, setLocLoading] = useState(false)

  useEffect(() => {
    const cached = localStorage.getItem('dl_location')
    if (cached) setLocation(JSON.parse(cached))
  }, [])

  const detectLocation = () => {
    if (!navigator.geolocation) return
    setLocLoading(true)
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { latitude: lat, longitude: lon } = pos.coords
          const res = await fetch(
            `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json`
          )
          const data = await res.json()
          const loc = {
            city:  data.address.city || data.address.town || data.address.village || 'Unknown',
            state: data.address.state || '',
            country: data.address.country_code?.toUpperCase() || 'IN',
          }
          setLocation(loc)
          localStorage.setItem('dl_location', JSON.stringify(loc))
        } catch {
          setLocation({ city: 'Detected', state: '', country: 'IN' })
        }
        setLocLoading(false)
      },
      () => setLocLoading(false)
    )
  }

  return (
    <header className="bg-road-panel border-b border-slate-700/50 sticky top-0 z-20">
      <div className="max-w-5xl mx-auto px-4 h-16 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 bg-brand-600 rounded-xl flex items-center justify-center">
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white leading-none">DriveLegal</h1>
            <p className="text-xs text-slate-500 leading-none mt-0.5">AI Traffic Law Assistant</p>
          </div>
        </div>

        {/* Location pill */}
        <button
          onClick={detectLocation}
          disabled={locLoading}
          className="flex items-center gap-1.5 text-xs bg-road-card hover:bg-slate-600 border border-slate-600 text-slate-300 px-3 py-1.5 rounded-full transition-all duration-200"
        >
          <MapPin className="w-3.5 h-3.5 text-brand-400" />
          {locLoading
            ? 'Detecting…'
            : location
              ? `${location.city}${location.state ? `, ${location.state}` : ''}`
              : 'Detect location'
          }
        </button>
      </div>
    </header>
  )
}
