import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom'
import Hero from './components/Hero'
import Features from './components/Features'
import HowItWorks from './components/HowItWorks'
import DailyQuotes from './components/DailyQuotes'
import FAQ from './components/FAQ'
import Footer from './components/Footer'
import ChatModal from './components/ChatModal'
import BreathingTimer from './pages/BreathingTimer'

function HomePage() {
  const [isChatOpen, setIsChatOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 20)
    }
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#ffc4dd] via-[#ffb8d6] to-[#ffa8cc] selection:bg-[#5d1a3d] selection:text-white">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-40 transition-all duration-500 px-6 py-5">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <motion.div 
            className="text-2xl font-bold text-[#5d1a3d] tracking-tight cursor-pointer flex items-center gap-2"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          >
            <div className="w-8 h-8 bg-[#5d1a3d] rounded-lg flex items-center justify-center">
              <span className="text-white text-xl">✱</span>
            </div>
          </motion.div>
          
          <div className="hidden md:flex items-center gap-4">
            {['About', 'Quotes', 'Breathe', 'FAQ'].map((item, index) => (
              <motion.a 
                key={item}
                href={item === 'Breathe' ? undefined : `#${item.toLowerCase()}`}
                onClick={item === 'Breathe' ? (e) => { e.preventDefault(); navigate('/breathing-timer') } : undefined}
                className="px-5 py-2.5 bg-[#5d1a3d] text-white rounded-full text-sm font-semibold hover:bg-[#4a1531] transition-all duration-300 cursor-pointer"
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1, ease: [0.16, 1, 0.3, 1] }}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {item}
              </motion.a>
            ))}
          </div>

          <motion.button
            className="px-5 py-2.5 bg-[#5d1a3d] text-white rounded-full text-sm font-semibold hover:bg-[#4a1531] transition-all duration-300 active:scale-95"
            onClick={() => setIsChatOpen(true)}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            Get Support
          </motion.button>
        </div>
      </nav>

      <main>
        <Hero onStartChat={() => setIsChatOpen(true)} />
        <Features />
        <HowItWorks />
        <DailyQuotes />
        <FAQ />
      </main>

      <Footer />
      
      <ChatModal isOpen={isChatOpen} onClose={() => setIsChatOpen(false)} />
    </div>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/breathing-timer" element={<BreathingTimer />} />
    </Routes>
  )
}

export default App
