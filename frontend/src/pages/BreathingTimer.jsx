import { useState, useEffect, useRef, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ArrowLeft, Play, Pause, RotateCcw, Settings, X, Wind, Sparkles } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

// Breathing techniques with phase timings (in seconds)
const TECHNIQUES = {
  relaxing: {
    name: 'Relaxing Breath',
    description: '4-7-8 technique for deep relaxation',
    phases: [
      { name: 'Inhale', duration: 4 },
      { name: 'Hold', duration: 7 },
      { name: 'Exhale', duration: 8 },
    ],
  },
  box: {
    name: 'Box Breathing',
    description: 'Equal 4-4-4-4 pattern for focus & calm',
    phases: [
      { name: 'Inhale', duration: 4 },
      { name: 'Hold', duration: 4 },
      { name: 'Exhale', duration: 4 },
      { name: 'Hold', duration: 4 },
    ],
  },
  calming: {
    name: 'Calming Breath',
    description: 'Simple 4-4 inhale-exhale for beginners',
    phases: [
      { name: 'Inhale', duration: 4 },
      { name: 'Exhale', duration: 4 },
    ],
  },
  energizing: {
    name: 'Energizing Breath',
    description: 'Quick 2-2-4 pattern to boost energy',
    phases: [
      { name: 'Inhale', duration: 2 },
      { name: 'Hold', duration: 2 },
      { name: 'Exhale', duration: 4 },
    ],
  },
}

function BreathingTimer() {
  const navigate = useNavigate()
  const [technique, setTechnique] = useState('relaxing')
  const [isRunning, setIsRunning] = useState(false)
  const [currentPhaseIndex, setCurrentPhaseIndex] = useState(0)
  const [phaseTimeLeft, setPhaseTimeLeft] = useState(0)
  const [cycleCount, setCycleCount] = useState(0)
  const [showSettings, setShowSettings] = useState(false)
  const [totalSeconds, setTotalSeconds] = useState(0)
  const intervalRef = useRef(null)

  const currentTechnique = TECHNIQUES[technique]
  const currentPhase = currentTechnique.phases[currentPhaseIndex]

  // Calculate circle scale based on phase
  const getCircleScale = useCallback(() => {
    if (!isRunning) return 1
    const phase = currentTechnique.phases[currentPhaseIndex]
    if (phase.name === 'Inhale') return 1.5
    if (phase.name === 'Exhale') return 0.8
    return 1.2 // Hold
  }, [isRunning, currentPhaseIndex, currentTechnique])

  // Timer logic
  useEffect(() => {
    if (!isRunning) {
      if (intervalRef.current) clearInterval(intervalRef.current)
      return
    }

    if (phaseTimeLeft === 0) {
      setPhaseTimeLeft(currentTechnique.phases[currentPhaseIndex].duration)
    }

    intervalRef.current = setInterval(() => {
      setPhaseTimeLeft((prev) => {
        if (prev <= 1) {
          const nextIndex = (currentPhaseIndex + 1) % currentTechnique.phases.length
          setCurrentPhaseIndex(nextIndex)
          if (nextIndex === 0) {
            setCycleCount((c) => c + 1)
          }
          return currentTechnique.phases[nextIndex].duration
        }
        return prev - 1
      })
      setTotalSeconds((t) => t + 1)
    }, 1000)

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [isRunning, currentPhaseIndex, currentTechnique])

  const handleStart = () => {
    if (!isRunning) {
      setPhaseTimeLeft(currentTechnique.phases[currentPhaseIndex].duration)
    }
    setIsRunning(true)
  }

  const handlePause = () => {
    setIsRunning(false)
  }

  const handleReset = () => {
    setIsRunning(false)
    setCurrentPhaseIndex(0)
    setPhaseTimeLeft(0)
    setCycleCount(0)
    setTotalSeconds(0)
  }

  const handleTechniqueChange = (tech) => {
    handleReset()
    setTechnique(tech)
    setShowSettings(false)
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const phaseProgress = currentPhase
    ? 1 - phaseTimeLeft / currentPhase.duration
    : 0

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#ffc4dd] via-[#ffb8d6] to-[#ffa8cc] selection:bg-[#5d1a3d] selection:text-white relative overflow-hidden">
      {/* Ambient decorative blobs */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <motion.div
          className="absolute w-[500px] h-[500px] rounded-full blur-[120px] opacity-30"
          style={{ background: '#5d1a3d', top: '-5%', right: '-10%' }}
          animate={{
            x: [0, 30, 0],
            y: [0, -20, 0],
            opacity: isRunning ? [0.2, 0.35, 0.2] : 0.15,
          }}
          transition={{ duration: 8, repeat: Infinity, ease: 'easeInOut' }}
        />
        <motion.div
          className="absolute w-[400px] h-[400px] rounded-full blur-[100px] opacity-20"
          style={{ background: '#c76b98', bottom: '-10%', left: '-5%' }}
          animate={{
            x: [0, -20, 0],
            y: [0, 30, 0],
            opacity: isRunning ? [0.15, 0.3, 0.15] : 0.1,
          }}
          transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
        />
      </div>

      {/* Header */}
      <header className="relative z-20 flex items-center justify-between px-6 py-5">
        <motion.button
          onClick={() => navigate('/')}
          className="flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#5d1a3d] text-white text-sm font-semibold hover:bg-[#4a1531] transition-all duration-300"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <ArrowLeft size={16} />
          Back
        </motion.button>

        <motion.button
          onClick={() => setShowSettings(!showSettings)}
          className="flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#5d1a3d] text-white text-sm font-semibold hover:bg-[#4a1531] transition-all duration-300"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Settings size={16} />
          Technique
        </motion.button>
      </header>

      {/* Main Content */}
      <main className="relative z-10 flex flex-col items-center justify-center min-h-[calc(100vh-80px)] px-6 -mt-10">
        {/* Technique Name */}
        <motion.div
          className="text-center mb-14"
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="flex items-center justify-center gap-2 mb-3">
            <Wind size={18} className="text-[#5d1a3d]/50" />
            <span className="text-[#5d1a3d]/60 text-sm font-semibold tracking-wider uppercase">
              {currentTechnique.name}
            </span>
          </div>
          <p className="text-[#5d1a3d]/35 text-xs max-w-xs mx-auto">
            {currentTechnique.description}
          </p>
        </motion.div>

        {/* Breathing Circle */}
        <div className="relative flex items-center justify-center mb-16">
          {/* Outer glow */}
          <motion.div
            className="absolute rounded-full"
            style={{
              width: 280,
              height: 280,
              background: 'radial-gradient(circle, rgba(93,26,61,0.12) 0%, transparent 70%)',
            }}
            animate={{
              scale: isRunning ? getCircleScale() : 1,
              opacity: isRunning ? [0.4, 0.8, 0.4] : 0.3,
            }}
            transition={{
              scale: { duration: currentPhase?.duration || 4, ease: 'easeInOut' },
              opacity: { duration: 2, repeat: Infinity, ease: 'easeInOut' },
            }}
          />

          {/* Middle ring */}
          <motion.div
            className="absolute rounded-full border-2 border-[#5d1a3d]/15"
            style={{ width: 220, height: 220 }}
            animate={{
              scale: isRunning ? getCircleScale() : 1,
              borderColor: isRunning ? 'rgba(93,26,61,0.25)' : 'rgba(93,26,61,0.1)',
            }}
            transition={{ duration: currentPhase?.duration || 4, ease: 'easeInOut' }}
          />

          {/* Main breathing circle */}
          <motion.div
            className="relative rounded-full flex items-center justify-center"
            style={{
              width: 180,
              height: 180,
              background: 'radial-gradient(circle at 40% 40%, rgba(93,26,61,0.25), rgba(93,26,61,0.08))',
              border: '2px solid rgba(93,26,61,0.2)',
              boxShadow: '0 0 60px rgba(93,26,61,0.1), inset 0 0 40px rgba(93,26,61,0.05)',
            }}
            animate={{
              scale: isRunning ? getCircleScale() : 1,
            }}
            transition={{
              duration: currentPhase?.duration || 4,
              ease: 'easeInOut',
            }}
          >
            <div className="text-center z-10">
              <AnimatePresence mode="wait">
                <motion.p
                  key={currentPhase?.name || 'ready'}
                  className="text-2xl font-display font-bold mb-1 text-[#5d1a3d]"
                  initial={{ opacity: 0, y: 5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                  transition={{ duration: 0.3 }}
                >
                  {isRunning ? currentPhase?.name : 'Ready'}
                </motion.p>
              </AnimatePresence>
              <p className="text-[#5d1a3d]/40 text-3xl font-light tabular-nums">
                {isRunning ? phaseTimeLeft : '—'}
              </p>
            </div>
          </motion.div>

          {/* SVG progress ring */}
          {isRunning && (
            <svg
              className="absolute"
              width="240"
              height="240"
              viewBox="0 0 240 240"
              style={{ transform: 'rotate(-90deg)' }}
            >
              <circle
                cx="120"
                cy="120"
                r="110"
                fill="none"
                stroke="rgba(93,26,61,0.08)"
                strokeWidth="2"
              />
              <motion.circle
                cx="120"
                cy="120"
                r="110"
                fill="none"
                stroke="#5d1a3d"
                strokeWidth="2.5"
                strokeLinecap="round"
                strokeDasharray={2 * Math.PI * 110}
                strokeDashoffset={2 * Math.PI * 110 * (1 - phaseProgress)}
                style={{ opacity: 0.4 }}
              />
            </svg>
          )}
        </div>

        {/* Phase indicator dots */}
        <div className="flex items-center gap-3 mb-10">
          {currentTechnique.phases.map((phase, i) => (
            <div key={i} className="flex items-center gap-2">
              <motion.div
                className="rounded-full"
                style={{
                  width: i === currentPhaseIndex && isRunning ? 12 : 8,
                  height: i === currentPhaseIndex && isRunning ? 12 : 8,
                  backgroundColor: i === currentPhaseIndex && isRunning
                    ? '#5d1a3d'
                    : 'rgba(93,26,61,0.2)',
                }}
                animate={{
                  scale: i === currentPhaseIndex && isRunning ? [1, 1.3, 1] : 1,
                }}
                transition={{ duration: 1, repeat: Infinity }}
              />
              <span className={`text-xs font-medium transition-colors ${
                i === currentPhaseIndex && isRunning ? 'text-[#5d1a3d]' : 'text-[#5d1a3d]/60'
              }`}>
                {phase.name} ({phase.duration}s)
              </span>
              {i < currentTechnique.phases.length - 1 && (
                <span className="text-[#5d1a3d]/40 text-xs mx-1">→</span>
              )}
            </div>
          ))}
        </div>

        {/* Controls */}
        <div className="flex items-center gap-4">
          <motion.button
            onClick={handleReset}
            className="p-4 rounded-full bg-[#5d1a3d]/10 text-[#5d1a3d]/50 hover:text-[#5d1a3d] hover:bg-[#5d1a3d]/15 transition-all"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            title="Reset"
          >
            <RotateCcw size={20} />
          </motion.button>

          <motion.button
            onClick={isRunning ? handlePause : handleStart}
            className="p-6 rounded-full bg-[#5d1a3d] text-white transition-all shadow-2xl shadow-[#5d1a3d]/30"
            whileHover={{ scale: 1.1, boxShadow: '0 25px 50px rgba(93,26,61,0.4)' }}
            whileTap={{ scale: 0.9 }}
          >
            {isRunning ? <Pause size={28} /> : <Play size={28} style={{ marginLeft: 3 }} />}
          </motion.button>

          <motion.button
            onClick={() => setShowSettings(true)}
            className="p-4 rounded-full bg-[#5d1a3d]/10 text-[#5d1a3d]/50 hover:text-[#5d1a3d] hover:bg-[#5d1a3d]/15 transition-all"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            title="Change technique"
          >
            <Settings size={20} />
          </motion.button>
        </div>

        {/* Stats bar */}
        <motion.div
          className="flex items-center gap-8 mt-10 px-8 py-3.5 rounded-full bg-white/40 backdrop-blur-md border border-[#5d1a3d]/10 shadow-lg shadow-[#5d1a3d]/5"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <div className="text-center">
            <p className="text-[#5d1a3d]/40 text-[10px] font-semibold tracking-wider uppercase mb-0.5">Cycles</p>
            <p className="text-[#5d1a3d] text-lg font-bold tabular-nums">{cycleCount}</p>
          </div>
          <div className="w-px h-8 bg-[#5d1a3d]/10" />
          <div className="text-center">
            <p className="text-[#5d1a3d]/40 text-[10px] font-semibold tracking-wider uppercase mb-0.5">Time</p>
            <p className="text-[#5d1a3d] text-lg font-bold tabular-nums">{formatTime(totalSeconds)}</p>
          </div>
          <div className="w-px h-8 bg-[#5d1a3d]/10" />
          <div className="text-center">
            <p className="text-[#5d1a3d]/40 text-[10px] font-semibold tracking-wider uppercase mb-0.5">Phase</p>
            <p className="text-[#5d1a3d] text-lg font-bold">{currentPhaseIndex + 1}/{currentTechnique.phases.length}</p>
          </div>
        </motion.div>
      </main>

      {/* Technique Selector Modal */}
      <AnimatePresence>
        {showSettings && (
          <motion.div
            className="fixed inset-0 z-50 flex items-center justify-center p-6"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <motion.div
              className="absolute inset-0 bg-[#5d1a3d]/20 backdrop-blur-sm"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setShowSettings(false)}
            />

            <motion.div
              className="relative bg-white/90 backdrop-blur-xl border border-[#5d1a3d]/10 rounded-3xl p-8 max-w-md w-full shadow-2xl shadow-[#5d1a3d]/10"
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ type: 'spring', damping: 25 }}
            >
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-display font-bold text-[#5d1a3d]">
                  Choose Technique
                </h3>
                <button
                  onClick={() => setShowSettings(false)}
                  className="p-2 rounded-full hover:bg-[#5d1a3d]/10 transition-colors text-[#5d1a3d]/40 hover:text-[#5d1a3d]"
                >
                  <X size={18} />
                </button>
              </div>

              <div className="space-y-3">
                {Object.entries(TECHNIQUES).map(([key, tech]) => (
                  <motion.button
                    key={key}
                    onClick={() => handleTechniqueChange(key)}
                    className={`w-full text-left p-5 rounded-2xl border transition-all ${
                      technique === key
                        ? 'bg-[#5d1a3d]/10 border-[#5d1a3d]/20'
                        : 'bg-[#5d1a3d]/5 border-transparent hover:bg-[#5d1a3d]/8 hover:border-[#5d1a3d]/10'
                    }`}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-[#5d1a3d] font-semibold text-sm">{tech.name}</span>
                      {technique === key && (
                        <Sparkles size={14} className="text-[#5d1a3d]/60" />
                      )}
                    </div>
                    <p className="text-[#5d1a3d]/70 text-xs mb-3">{tech.description}</p>
                    <div className="flex items-center gap-2">
                      {tech.phases.map((phase, i) => (
                        <span key={i} className="flex items-center gap-1">
                          <span className="w-2 h-2 rounded-full bg-[#5d1a3d]/50" />
                          <span className="text-[#5d1a3d]/60 text-[10px]">
                            {phase.name} {phase.duration}s
                          </span>
                          {i < tech.phases.length - 1 && (
                            <span className="text-[#5d1a3d]/40 text-[10px] mx-0.5">·</span>
                          )}
                        </span>
                      ))}
                    </div>
                  </motion.button>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export default BreathingTimer
