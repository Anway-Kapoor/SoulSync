import { motion, AnimatePresence } from 'framer-motion'
import { X } from 'lucide-react'
import PropTypes from 'prop-types'
import MessageList from './MessageList'
import ChatInput from './ChatInput'
import { useChatApi } from '../hooks/useChatApi'

function ChatModal({ isOpen, onClose }) {
  const { messages, isLoading, sendMessage } = useChatApi()

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6">
          <motion.div
            className="absolute inset-0 bg-gray-900/40 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
          />
          
          <motion.div
            className="relative w-full max-w-2xl h-[80vh] bg-white rounded-[2rem] shadow-2xl flex flex-col overflow-hidden border border-gray-100"
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            transition={{ type: "spring", damping: 25, stiffness: 300 }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="px-8 py-6 border-b border-gray-50 flex items-center justify-between bg-white/80 backdrop-blur-md sticky top-0 z-10">
              <div>
                <h2 className="text-xl font-bold text-gray-900">SoulSync</h2>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                  <p className="text-sm text-gray-500">Always here to listen</p>
                </div>
              </div>
              <button 
                className="p-2 rounded-full hover:bg-gray-100 text-gray-400 hover:text-gray-600 transition-colors"
                onClick={onClose} 
                aria-label="Close chat"
              >
                <X size={24} />
              </button>
            </div>

            {/* Body */}
            <div className="flex-1 overflow-hidden flex flex-col bg-[#fcfcfd]">
              <MessageList messages={messages} isLoading={isLoading} />
            </div>

            {/* Footer */}
            <div className="p-6 bg-white border-t border-gray-50">
              <ChatInput onSendMessage={sendMessage} isLoading={isLoading} />
              <p className="mt-4 text-[10px] text-center text-gray-400 uppercase tracking-widest">
                Confidential & Secure AI Support
              </p>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}

ChatModal.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
}

export default ChatModal
