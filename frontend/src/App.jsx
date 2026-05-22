import { useState, useEffect } from 'react'
import Header from './components/Header.jsx'
import ChatBot from './components/ChatBot.jsx'
import ChallanCalculator from './components/ChallanCalculator.jsx'
import LawsExplorer from './components/LawsExplorer.jsx'
import GlobalLaws from './components/GlobalLaws.jsx'
import { MessageSquare, Calculator, BookOpen, Globe, Wifi, WifiOff } from 'lucide-react'

const TABS = [
  { id: 'chat',       label: 'AI Assistant',  Icon: MessageSquare },
  { id: 'challan',    label: 'Challan Calc',  Icon: Calculator    },
  { id: 'laws',       label: 'Browse Laws',   Icon: BookOpen      },
  { id: 'global',     label: 'Global',        Icon: Globe         },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('chat')
  const [isOnline, setIsOnline]   = useState(navigator.onLine)

  useEffect(() => {
    const up   = () => setIsOnline(true)
    const down = () => setIsOnline(false)
    window.addEventListener('online',  up)
    window.addEventListener('offline', down)
    return () => { window.removeEventListener('online', up); window.removeEventListener('offline', down) }
  }, [])

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      {/* Offline banner */}
      {!isOnline && (
        <div className="bg-amber-600/90 text-white text-center py-2 text-sm flex items-center justify-center gap-2 animate-fade-in">
          <WifiOff className="w-4 h-4" />
          Offline mode — using cached data
        </div>
      )}

      {/* Tab bar */}
      <div className="bg-road-panel border-b border-slate-700/50 sticky top-16 z-10">
        <div className="max-w-5xl mx-auto px-4 flex gap-1 overflow-x-auto no-scrollbar">
          {TABS.map(({ id, label, Icon }) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`tab-btn whitespace-nowrap ${activeTab === id ? 'tab-active' : 'tab-inactive'}`}
            >
              <Icon className="w-4 h-4" />
              {label}
            </button>
          ))}
          {/* Online indicator */}
          <div className="ml-auto flex items-center gap-1.5 px-3 text-xs text-slate-500">
            {isOnline
              ? <><Wifi className="w-3 h-3 text-brand-400" /><span className="text-brand-400">Live</span></>
              : <><WifiOff className="w-3 h-3 text-amber-400" /><span className="text-amber-400">Offline</span></>
            }
          </div>
        </div>
      </div>

      {/* Content */}
      <main className="flex-1 max-w-5xl mx-auto w-full px-4 py-6">
        {activeTab === 'chat'    && <ChatBot />}
        {activeTab === 'challan' && <ChallanCalculator />}
        {activeTab === 'laws'    && <LawsExplorer />}
        {activeTab === 'global'  && <GlobalLaws />}
      </main>

      <footer className="text-center py-4 text-xs text-slate-600 border-t border-slate-800">
        DriveLegal v1.0 · Data source: Motor Vehicles (Amendment) Act, 2019 · Built for CoERS Hackathon 2026
      </footer>
    </div>
  )
}
