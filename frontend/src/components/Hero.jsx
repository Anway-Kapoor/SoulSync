import { motion } from 'framer-motion'
import { Smile } from 'lucide-react'
import PropTypes from 'prop-types'

function Hero({ onStartChat }) {
  return (
    <section className="relative min-h-screen flex items-center justify-center px-6 overflow-hidden">
      <div className="max-w-7xl mx-auto text-center relative z-10 px-4">
        <motion.h1
          className="text-[96px] md:text-[120px] lg:text-[140px] xl:text-[160px] font-bold text-[#5d1a3d] mb-16 font-display"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
          style={{ 
            letterSpacing: '-0.03em',
            lineHeight: '104%',
            fontWeight: 500,
            whiteSpace: 'pre-line'
          }}
        >
          Crushed by
Life's Demands?
        </motion.h1>

        <motion.div
          className="flex items-center justify-center"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
        >
          <motion.button 
            className="group font-semibold shadow-2xl shadow-[#5d1a3d]/40 transition-all cursor-pointer"
            onClick={onStartChat}
            whileHover={{ scale: 1.05, boxShadow: "0 25px 50px rgba(93, 26, 61, 0.5)" }}
            whileTap={{ scale: 0.98 }}
            style={{
              backgroundColor: 'rgb(103, 26, 60)',
              color: 'rgb(250, 212, 229)',
              fontSize: '3.5rem',
              display: 'flex',
              flexDirection: 'row',
              flexWrap: 'nowrap',
              alignContent: 'center',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '32px',
              height: 'min-content',
              padding: '69px 80px 68px 228px',
              borderRadius: '1000px',
              maxWidth: 'fit-content',
              width: 'auto',
              position: 'relative',
              overflow: 'hidden',
              border: 'none'
            }}
          >
            <div 
              className="absolute overflow-hidden flex items-center justify-center"
              style={{
                width: '160px',
                height: '160px',
                maxWidth: '160px',
                minWidth: '56px',
                left: '32px',
                top: '50%',
                transform: 'translateY(-50%)',
                aspectRatio: '1 / 1',
                zIndex: 1
              }}
            >
              <Smile size={140} strokeWidth={2.5} style={{ color: 'rgb(250, 212, 229)' }} />
            </div>
            <span 
              className="relative z-10 flex flex-col justify-start flex-shrink-0 whitespace-pre-wrap" 
              style={{ 
                maxWidth: '480px',
                minWidth: '160px',
                width: 'auto'
              }}
            >
              Get Support
            </span>
            <motion.div 
              className="absolute inset-0 bg-[#4a1531]"
              initial={{ x: '-100%' }}
              whileHover={{ x: 0 }}
              transition={{ duration: 0.3 }}
            />
          </motion.button>
        </motion.div>
      </div>
    </section>
  )
}

Hero.propTypes = {
  onStartChat: PropTypes.func.isRequired,
}

export default Hero
