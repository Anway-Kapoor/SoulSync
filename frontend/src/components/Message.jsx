import { motion } from 'framer-motion'
import PropTypes from 'prop-types'
import { Bot, User, AlertTriangle } from 'lucide-react'

function Message({ message, index }) {
  const { role, content, timestamp, isCrisis, isError } = message
  const isAssistant = role === 'assistant'

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  const messageVariants = {
    hidden: { 
      opacity: 0, 
      y: 10,
      scale: 0.95
    },
    visible: { 
      opacity: 1, 
      y: 0,
      scale: 1,
      transition: {
        type: "spring",
        stiffness: 500,
        damping: 30,
        delay: index * 0.05
      }
    }
  }

  return (
    <motion.div 
      className={`flex w-full gap-4 ${isAssistant ? 'flex-row' : 'flex-row-reverse'}`}
      variants={messageVariants}
      initial="hidden"
      animate="visible"
      layout
    >
      <div className={`flex-shrink-0 w-10 h-10 rounded-2xl flex items-center justify-center shadow-sm border ${
        isAssistant 
          ? 'bg-white border-gray-100 text-brand-500' 
          : 'bg-gray-900 border-gray-800 text-white'
      }`}>
        {isAssistant ? <Bot size={20} /> : <User size={20} />}
      </div>
      
      <div className={`flex flex-col max-w-[80%] ${isAssistant ? 'items-start' : 'items-end'}`}>
        <motion.div 
          className={`px-6 py-4 rounded-[2rem] shadow-sm ${
            isAssistant 
              ? 'bg-white border border-gray-100 text-gray-800 rounded-tl-none' 
              : 'bg-brand-500 text-white rounded-tr-none'
          } ${isCrisis ? 'border-red-200 bg-red-50' : ''} ${isError ? 'border-orange-200 bg-orange-50' : ''}`}
          whileHover={{ scale: 1.005 }}
          transition={{ type: "spring", stiffness: 400 }}
        >
          <p className="text-[15px] leading-relaxed whitespace-pre-wrap">{content}</p>
          
          {isCrisis && (
            <motion.div 
              className="mt-3 pt-3 border-t border-red-100 flex items-center gap-2 text-red-600 text-xs font-medium"
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              transition={{ delay: 0.3 }}
            >
              <AlertTriangle size={14} />
              <span>Please reach out to a crisis helpline immediately.</span>
            </motion.div>
          )}
        </motion.div>
        <span className="mt-2 text-[10px] font-medium text-gray-400 uppercase tracking-wider">
          {formatTime(timestamp)}
        </span>
      </div>
    </motion.div>
  )
}

Message.propTypes = {
  message: PropTypes.shape({
    role: PropTypes.oneOf(['user', 'assistant']).isRequired,
    content: PropTypes.string.isRequired,
    timestamp: PropTypes.instanceOf(Date).isRequired,
    isCrisis: PropTypes.bool,
    isError: PropTypes.bool,
  }).isRequired,
  index: PropTypes.number.isRequired,
}

export default Message
