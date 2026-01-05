import { motion } from 'framer-motion'
import { Bot } from 'lucide-react'

function TypingIndicator() {
  const dotVariants = {
    initial: { y: 0 },
    animate: { y: -5 }
  }

  const dotTransition = {
    duration: 0.5,
    repeat: Infinity,
    repeatType: "reverse",
    ease: "easeInOut"
  }

  return (
    <motion.div 
      className="flex w-full gap-4 flex-row"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
    >
      <div className="flex-shrink-0 w-10 h-10 rounded-2xl bg-white border border-gray-100 flex items-center justify-center text-brand-500 shadow-sm">
        <Bot size={20} />
      </div>
      
      <div className="flex flex-col items-start">
        <div className="px-6 py-4 rounded-[2rem] bg-white border border-gray-100 rounded-tl-none shadow-sm">
          <div className="flex gap-1.5 items-center h-5">
            <motion.span
              className="w-1.5 h-1.5 bg-brand-400 rounded-full"
              variants={dotVariants}
              initial="initial"
              animate="animate"
              transition={{ ...dotTransition, delay: 0 }}
            />
            <motion.span
              className="w-1.5 h-1.5 bg-brand-400 rounded-full"
              variants={dotVariants}
              initial="initial"
              animate="animate"
              transition={{ ...dotTransition, delay: 0.2 }}
            />
            <motion.span
              className="w-1.5 h-1.5 bg-brand-400 rounded-full"
              variants={dotVariants}
              initial="initial"
              animate="animate"
              transition={{ ...dotTransition, delay: 0.4 }}
            />
          </div>
        </div>
      </div>
    </motion.div>
  )
}

export default TypingIndicator
