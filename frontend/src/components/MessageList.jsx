import { useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import PropTypes from 'prop-types'
import Message from './Message'
import TypingIndicator from './TypingIndicator'

function MessageList({ messages, isLoading }) {
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  return (
    <div className="flex-1 overflow-y-auto px-6 py-8 space-y-6 scroll-smooth">
      <AnimatePresence mode="popLayout">
        {messages.map((message, index) => (
          <Message key={`${message.timestamp.getTime()}-${index}`} message={message} index={index} />
        ))}
      </AnimatePresence>
      {isLoading && <TypingIndicator />}
      <div ref={messagesEndRef} className="h-4" />
    </div>
  )
}

MessageList.propTypes = {
  messages: PropTypes.arrayOf(
    PropTypes.shape({
      role: PropTypes.string.isRequired,
      content: PropTypes.string.isRequired,
      timestamp: PropTypes.instanceOf(Date).isRequired,
    })
  ).isRequired,
  isLoading: PropTypes.bool.isRequired,
}

export default MessageList
