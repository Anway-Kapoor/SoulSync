import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown } from 'lucide-react'
import { useState } from 'react'

const faqs = [
  {
    question: 'Is this a replacement for professional therapy?',
    answer: 'No, SoulSync is a supportive tool designed to provide guidance and coping strategies. For serious mental health concerns, we recommend consulting with a licensed mental health professional.'
  },
  {
    question: 'How does the AI understand mental health?',
    answer: 'Our AI is trained on evidence-based mental health resources and cognitive behavioral therapy techniques. It uses natural language processing to understand context and provide empathetic, helpful responses.'
  },
  {
    question: 'Is my conversation truly confidential?',
    answer: 'Absolutely. We do not store your personal information or share your conversations. All data is processed securely and remains completely private.'
  },
  {
    question: 'What if I\'m in crisis?',
    answer: 'If you\'re experiencing a crisis, our system will detect concerning language and immediately provide crisis helpline numbers and resources. Always call 988 (Suicide & Crisis Lifeline) in emergencies.'
  },
  {
    question: 'Can I use this service multiple times?',
    answer: 'Yes! SoulSync is available 24/7 with no limits. Use it as often as you need support, guidance, or just someone to talk to.'
  },
  {
    question: 'What topics can I discuss?',
    answer: 'You can discuss anxiety, stress, depression, relationship issues, work challenges, and general mental wellness. Our AI is designed to handle a wide range of emotional and mental health topics.'
  }
]

function FAQ() {
  const [openIndex, setOpenIndex] = useState(null)

  const toggleFAQ = (index) => {
    setOpenIndex(openIndex === index ? null : index)
  }

  return (
    <section className="py-28 px-6 relative overflow-hidden" id="faq">
      {/* Background decoration */}
      <div className="absolute top-0 right-0 w-[40%] h-[40%] rounded-full blur-[120px] -z-10" style={{ backgroundColor: 'rgba(246, 206, 224, 0.5)' }} />
      
      <div className="max-w-3xl mx-auto">
        <motion.div
          className="text-center mb-20"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        >
          <span className="inline-block px-5 py-2 rounded-full bg-brand-50/80 backdrop-blur-sm text-brand-700 text-sm font-semibold mb-8 tracking-wide">
            ( FAQ )
          </span>
          <h2 className="text-4xl md:text-6xl font-bold text-gray-900 tracking-tight leading-tight font-display" style={{ letterSpacing: '-0.02em' }}>
            Your Questions Answered
          </h2>
        </motion.div>

        <div className="space-y-5">
          {faqs.map((faq, index) => (
            <motion.div
              key={index}
              className="border border-gray-200/50 rounded-3xl overflow-hidden bg-white/80 backdrop-blur-sm shadow-sm hover:shadow-lg hover:shadow-brand-500/5 transition-all duration-300"
              initial={{ opacity: 0, y: 15 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: index * 0.08, ease: [0.16, 1, 0.3, 1] }}
            >
              <button
                className="w-full px-8 py-7 flex items-center justify-between text-left hover:bg-brand-50/30 transition-all duration-300 group"
                onClick={() => toggleFAQ(index)}
              >
                <span className="text-lg font-semibold text-gray-900 pr-4 tracking-tight">{faq.question}</span>
                <motion.div
                  animate={{ rotate: openIndex === index ? 180 : 0 }}
                  transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
                  className="flex-shrink-0"
                >
                  <ChevronDown 
                    className="text-brand-500 group-hover:text-brand-600 transition-colors" 
                    size={22} 
                  />
                </motion.div>
              </button>
              <AnimatePresence>
                {openIndex === index && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
                  >
                    <div className="px-8 pb-7 text-gray-600 leading-relaxed font-light border-t border-gray-100/50 pt-6">
                      {faq.answer}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default FAQ
