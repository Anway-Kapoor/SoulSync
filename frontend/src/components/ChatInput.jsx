import { useState } from 'react'
import { motion } from 'framer-motion'
import PropTypes from 'prop-types'
import { Send, Phone, MessageCircle } from 'lucide-react'

function ChatInput({ onSendMessage, isLoading }) {
  const [input, setInput] = useState('')
  const [isFocused, setIsFocused] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    onSendMessage(input.trim())
    setInput('')
  }

  return (
    <motion.form 
      onSubmit={handleSubmit} 
      className="w-full"
      initial={{ y: 20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, delay: 0.2 }}
    >
      <div className={`relative flex items-center gap-3 p-2 rounded-2xl border transition-all duration-300 ${
        isFocused 
          ? 'bg-white border-brand-500 shadow-lg shadow-brand-500/10' 
          : 'bg-gray-50 border-gray-100'
      }`}>
        <div className={`pl-3 transition-colors ${isFocused ? 'text-brand-500' : 'text-gray-400'}`}>
          <MessageCircle size={20} />
        </div>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          placeholder="Share what's on your mind..."
          disabled={isLoading}
          className="flex-1 bg-transparent border-none outline-none py-3 text-gray-800 placeholder:text-gray-400 text-[15px]"
        />
        <motion.button 
          type="submit" 
          disabled={isLoading || !input.trim()}
          className={`p-3 rounded-xl transition-all ${
            !input.trim() || isLoading
              ? 'bg-gray-100 text-gray-300 cursor-not-allowed'
              : 'bg-brand-500 text-white shadow-md shadow-brand-500/20 hover:bg-brand-600'
          }`}
          aria-label="Send message"
          whileHover={input.trim() && !isLoading ? { scale: 1.05 } : {}}
          whileTap={input.trim() && !isLoading ? { scale: 0.95 } : {}}
        >
          <Send size={20} />
        </motion.button>
      </div>
      
      <div className="mt-4 flex items-center justify-center gap-2 text-gray-400">
        <Phone size={12} className="text-brand-400" />
        <p className="text-[11px] font-medium uppercase tracking-wider">
          Crisis Support: <span className="text-gray-600">988</span> • Text <span className="text-gray-600">HOME</span> to <span className="text-gray-600">741741</span>
        </p>
      </div>
    </motion.form>
  )
}

ChatInput.propTypes = {
  onSendMessage: PropTypes.func.isRequired,
  isLoading: PropTypes.bool.isRequired,
}

export default ChatInput
