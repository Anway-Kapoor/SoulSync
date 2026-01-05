import { motion } from 'framer-motion'
import { MessageCircle, CheckCircle, Sparkles, TrendingUp } from 'lucide-react'

const steps = [
  {
    number: '01',
    icon: MessageCircle,
    title: 'Start Chatting',
    description: 'Click "Start Chatting" and share what\'s on your mind in a safe, judgment-free space.'
  },
  {
    number: '02',
    icon: CheckCircle,
    title: 'Receive Support',
    description: 'Our AI analyzes your message and provides compassionate, personalized responses based on proven techniques.'
  },
  {
    number: '03',
    icon: Sparkles,
    title: 'Get Insights',
    description: 'Receive actionable guidance, coping strategies, and resources tailored to your specific needs.'
  },
  {
    number: '04',
    icon: TrendingUp,
    title: 'Track Progress',
    description: 'Build healthier habits and emotional resilience through consistent, supportive conversations.'
  }
]

function HowItWorks() {
  return (
    <section className="py-28 px-6 relative overflow-hidden" id="how-it-works">
      {/* Decorative background */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[60%] h-[60%] rounded-full blur-[150px] -z-10" style={{ backgroundColor: 'rgba(246, 206, 224, 0.3)' }} />
      
      <div className="max-w-6xl mx-auto">
        <motion.div
          className="text-center mb-24"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        >
          <span className="inline-block px-5 py-2 rounded-full bg-brand-50/80 backdrop-blur-sm text-brand-700 text-sm font-semibold mb-8 tracking-wide">
            ( How It Works )
          </span>
          <h2 className="text-4xl md:text-6xl font-bold text-gray-900 mb-8 tracking-tight leading-tight font-display" style={{ letterSpacing: '-0.02em' }}>
            Every Step Mapped Out
          </h2>
          <p className="text-lg md:text-xl text-gray-600 max-w-2xl mx-auto leading-relaxed font-light">
            Getting support is simple and straightforward. Here's how SoulSync helps you.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-16 relative">
          {/* Connecting line for desktop */}
          <div className="hidden lg:block absolute top-20 left-0 w-full h-0.5 bg-gradient-to-r from-transparent via-brand-200/50 to-transparent -z-10" />
          
          {steps.map((step, index) => (
            <motion.div
              key={index}
              className="relative flex flex-col items-center text-center group"
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.7, delay: index * 0.15, ease: [0.16, 1, 0.3, 1] }}
            >
              <motion.div 
                className="w-20 h-20 rounded-full bg-gradient-to-br from-brand-50 to-brand-100 border-4 border-white shadow-xl shadow-brand-500/10 flex items-center justify-center mb-8 text-brand-600 z-10 group-hover:scale-110 group-hover:shadow-2xl group-hover:shadow-brand-500/20 transition-all duration-500"
                whileHover={{ rotate: 360 }}
                transition={{ duration: 0.6 }}
              >
                <step.icon size={32} strokeWidth={2} />
              </motion.div>
              <div className="absolute -top-6 text-8xl font-black text-brand-50/30 -z-10 select-none">
                {step.number}
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-4 tracking-tight">{step.title}</h3>
              <p className="text-gray-600 leading-relaxed font-light">{step.description}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default HowItWorks
