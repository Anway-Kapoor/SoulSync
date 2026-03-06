import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Quote, RefreshCw, Sparkles, Heart, Copy, Check, ChevronLeft, ChevronRight } from 'lucide-react'
import { API_CONFIG } from '../config/constants'

const QUOTES_API = `${API_CONFIG.baseURL}/quotes`
const TODAY_API = `${API_CONFIG.baseURL}/quotes/today`

function DailyQuotes() {
  const [quotes, setQuotes] = useState([])
  const [todayQuote, setTodayQuote] = useState(null)
  const [activeIndex, setActiveIndex] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [copied, setCopied] = useState(false)
  const [liked, setLiked] = useState(new Set())
  const [refreshing, setRefreshing] = useState(false)

  const fetchQuotes = async () => {
    try {
      setLoading(true)
      setError(null)

      const [quotesRes, todayRes] = await Promise.allSettled([
        fetch(QUOTES_API),
        fetch(TODAY_API)
      ])

      if (quotesRes.status === 'fulfilled' && quotesRes.value.ok) {
        const data = await quotesRes.value.json()
        // Filter out any placeholder quotes from ZenQuotes
        const filtered = data.filter(q => q.a !== 'zenquotes.io')
        setQuotes(filtered.slice(0, 12)) // Show 12 quotes in the grid
      } else {
        throw new Error('Failed to fetch quotes')
      }

      if (todayRes.status === 'fulfilled' && todayRes.value.ok) {
        const todayData = await todayRes.value.json()
        // Backend returns single object, not array
        if (todayData && todayData.q) {
          setTodayQuote(todayData)
        }
      }
    } catch (err) {
      setError('Unable to load quotes. Please try again.')
      console.error('Quote fetch error:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchQuotes()
  }, [])

  const handleRefresh = async () => {
    setRefreshing(true)
    await fetchQuotes()
    setRefreshing(false)
  }

  const handleCopy = (text, author) => {
    navigator.clipboard.writeText(`"${text}" — ${author}`)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const toggleLike = (index) => {
    setLiked(prev => {
      const newLiked = new Set(prev)
      if (newLiked.has(index)) {
        newLiked.delete(index)
      } else {
        newLiked.add(index)
      }
      return newLiked
    })
  }

  const nextQuote = () => {
    setActiveIndex((prev) => (prev + 1) % quotes.length)
  }

  const prevQuote = () => {
    setActiveIndex((prev) => (prev - 1 + quotes.length) % quotes.length)
  }

  // Card color palette
  const cardColors = [
    'from-[#5d1a3d]/10 to-[#5d1a3d]/5',
    'from-[#8b2c5a]/10 to-[#c76b98]/5',
    'from-[#d4739a]/10 to-[#f5c6dd]/5',
    'from-[#4a1531]/10 to-[#7a2e54]/5',
    'from-[#a8456e]/10 to-[#d98aaf]/5',
    'from-[#6b2045]/10 to-[#a3577a]/5',
  ]

  return (
    <section className="py-28 px-6 relative overflow-hidden" id="quotes">
      <div className="max-w-6xl mx-auto relative">
        {/* Section Header */}
        <motion.div
          className="text-center mb-16"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        >
          <span className="inline-flex items-center gap-2 px-5 py-2 rounded-full bg-[#5d1a3d]/10 text-[#5d1a3d] text-sm font-semibold mb-8 tracking-wide">
            <Sparkles size={14} />
            Daily Inspiration
          </span>
          <h2 className="text-5xl md:text-6xl font-bold text-[#5d1a3d] mb-6 font-display" style={{ letterSpacing: '-0.03em' }}>
            Words That Heal
          </h2>
          <p className="text-[#5d1a3d]/60 text-lg max-w-2xl mx-auto leading-relaxed">
            Start your day with a moment of reflection. These quotes are curated to inspire 
            hope, strength, and peace of mind.
          </p>
        </motion.div>

        {/* Quote of the Day — Featured Card */}
        {todayQuote && (
          <motion.div
            className="mb-20"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
          >
            <div className="relative rounded-3xl overflow-hidden bg-[#5d1a3d] p-10 md:p-16 text-white">
              {/* Decorative Elements */}
              <div className="absolute top-8 left-8 opacity-10">
                <Quote size={120} strokeWidth={1} />
              </div>
              <div className="absolute bottom-8 right-8 opacity-10 rotate-180">
                <Quote size={80} strokeWidth={1} />
              </div>
              <div className="absolute inset-0 bg-gradient-to-br from-[#5d1a3d] via-[#7a2e54] to-[#4a1531]" />

              <div className="relative z-10 text-center max-w-3xl mx-auto">
                <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-sm text-white/90 text-xs font-semibold mb-8 tracking-wider uppercase">
                  ✦ Quote of the Day
                </span>
                <motion.p
                  className="text-2xl md:text-4xl font-display leading-snug mb-8"
                  style={{ letterSpacing: '-0.02em', fontWeight: 500 }}
                  key={todayQuote.q}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6 }}
                >
                  "{todayQuote.q}"
                </motion.p>
                <p className="text-white/70 text-lg font-medium">
                  — {todayQuote.a}
                </p>
              </div>
            </div>
          </motion.div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-20">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
            >
              <RefreshCw size={32} className="text-[#5d1a3d]/40" />
            </motion.div>
            <p className="text-[#5d1a3d]/50 mt-4 text-sm">Loading inspiration...</p>
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <motion.div
            className="text-center py-16"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <p className="text-[#5d1a3d]/60 mb-4">{error}</p>
            <button
              onClick={handleRefresh}
              className="px-6 py-3 bg-[#5d1a3d] text-white rounded-full text-sm font-semibold hover:bg-[#4a1531] transition-all"
            >
              Try Again
            </button>
          </motion.div>
        )}

        {/* Mobile Carousel */}
        {!loading && !error && quotes.length > 0 && (
          <>
            <div className="block md:hidden mb-10">
              <div className="relative">
                <AnimatePresence mode="wait">
                  <motion.div
                    key={activeIndex}
                    initial={{ opacity: 0, x: 50 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -50 }}
                    transition={{ duration: 0.3 }}
                    className={`bg-gradient-to-br ${cardColors[activeIndex % cardColors.length]} backdrop-blur-sm rounded-2xl p-8 border border-[#5d1a3d]/10`}
                  >
                    <Quote size={24} className="text-[#5d1a3d]/20 mb-4" />
                    <p className="text-[#5d1a3d] text-lg leading-relaxed mb-6 font-medium">
                      "{quotes[activeIndex].q}"
                    </p>
                    <div className="flex items-center justify-between">
                      <p className="text-[#5d1a3d]/60 text-sm font-semibold">
                        — {quotes[activeIndex].a}
                      </p>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleCopy(quotes[activeIndex].q, quotes[activeIndex].a)}
                          className="p-2 rounded-full hover:bg-[#5d1a3d]/10 transition-colors"
                        >
                          {copied ? <Check size={16} className="text-green-600" /> : <Copy size={16} className="text-[#5d1a3d]/40" />}
                        </button>
                        <button
                          onClick={() => toggleLike(activeIndex)}
                          className="p-2 rounded-full hover:bg-[#5d1a3d]/10 transition-colors"
                        >
                          <Heart size={16} className={liked.has(activeIndex) ? 'text-red-500 fill-red-500' : 'text-[#5d1a3d]/40'} />
                        </button>
                      </div>
                    </div>
                  </motion.div>
                </AnimatePresence>

                {/* Carousel Controls */}
                <div className="flex items-center justify-center gap-4 mt-6">
                  <button
                    onClick={prevQuote}
                    className="p-3 rounded-full bg-[#5d1a3d]/10 hover:bg-[#5d1a3d]/20 transition-colors"
                  >
                    <ChevronLeft size={20} className="text-[#5d1a3d]" />
                  </button>
                  <span className="text-[#5d1a3d]/50 text-sm font-medium">
                    {activeIndex + 1} / {quotes.length}
                  </span>
                  <button
                    onClick={nextQuote}
                    className="p-3 rounded-full bg-[#5d1a3d]/10 hover:bg-[#5d1a3d]/20 transition-colors"
                  >
                    <ChevronRight size={20} className="text-[#5d1a3d]" />
                  </button>
                </div>
              </div>
            </div>

            {/* Desktop Grid */}
            <div className="hidden md:grid md:grid-cols-2 lg:grid-cols-3 gap-6 mb-10">
              {quotes.map((quote, index) => (
                <motion.div
                  key={index}
                  className={`group bg-gradient-to-br ${cardColors[index % cardColors.length]} backdrop-blur-sm rounded-2xl p-8 border border-[#5d1a3d]/10 hover:border-[#5d1a3d]/25 transition-all duration-500 hover:shadow-xl hover:shadow-[#5d1a3d]/5 cursor-default`}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.5, delay: index * 0.06, ease: [0.16, 1, 0.3, 1] }}
                  whileHover={{ y: -4 }}
                >
                  <Quote size={20} className="text-[#5d1a3d]/15 mb-4 group-hover:text-[#5d1a3d]/30 transition-colors" />
                  <p className="text-[#5d1a3d] text-base leading-relaxed mb-6 font-medium">
                    "{quote.q}"
                  </p>
                  <div className="flex items-center justify-between">
                    <p className="text-[#5d1a3d]/50 text-sm font-semibold">
                      — {quote.a}
                    </p>
                    <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                      <button
                        onClick={() => handleCopy(quote.q, quote.a)}
                        className="p-2 rounded-full hover:bg-[#5d1a3d]/10 transition-colors"
                        title="Copy quote"
                      >
                        {copied ? <Check size={14} className="text-green-600" /> : <Copy size={14} className="text-[#5d1a3d]/40" />}
                      </button>
                      <button
                        onClick={() => toggleLike(index)}
                        className="p-2 rounded-full hover:bg-[#5d1a3d]/10 transition-colors"
                        title="Like quote"
                      >
                        <Heart size={14} className={liked.has(index) ? 'text-red-500 fill-red-500' : 'text-[#5d1a3d]/40'} />
                      </button>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>

            {/* Refresh Button */}
            <motion.div
              className="text-center"
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              transition={{ delay: 0.5 }}
            >
              <motion.button
                onClick={handleRefresh}
                disabled={refreshing}
                className="inline-flex items-center gap-3 px-8 py-4 bg-[#5d1a3d] text-white rounded-full text-sm font-semibold hover:bg-[#4a1531] transition-all duration-300 disabled:opacity-50"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <motion.div
                  animate={refreshing ? { rotate: 360 } : {}}
                  transition={refreshing ? { duration: 0.8, repeat: Infinity, ease: 'linear' } : {}}
                >
                  <RefreshCw size={16} />
                </motion.div>
                {refreshing ? 'Loading...' : 'More Inspiration'}
              </motion.button>
            </motion.div>

            {/* Attribution */}
            <p className="text-center text-[#5d1a3d]/30 text-xs mt-8">
              Quotes provided by <a href="https://zenquotes.io/" target="_blank" rel="noopener noreferrer" className="underline hover:text-[#5d1a3d]/50 transition-colors">ZenQuotes.io</a>
            </p>
          </>
        )}
      </div>
    </section>
  )
}

export default DailyQuotes
