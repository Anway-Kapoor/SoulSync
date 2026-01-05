import { motion } from 'framer-motion'
import { Brain, Shield, Clock, Heart, Lightbulb, Users } from 'lucide-react'

const features = [
  {
    icon: Brain,
    title: 'AI-Powered Insights',
    description: 'Advanced AI trained on mental health best practices to provide personalized support and guidance.'
  },
  {
    icon: Shield,
    title: '100% Confidential',
    description: 'Your conversations are completely private and secure. We prioritize your privacy above all.'
  },
  {
    icon: Clock,
    title: '24/7 Availability',
    description: 'Get support whenever you need it, day or night. No appointments necessary.'
  },
  {
    icon: Heart,
    title: 'Compassionate Care',
    description: 'Empathetic responses designed to make you feel heard, understood, and supported.'
  },
  {
    icon: Lightbulb,
    title: 'Evidence-Based',
    description: 'Grounded in cognitive behavioral therapy (CBT) and proven mental health techniques.'
  },
  {
    icon: Users,
    title: 'Crisis Detection',
    description: 'Automatic detection of crisis situations with immediate resources and helpline information.'
  }
]

function Features() {
  return (
    <section className="py-28 px-6 relative overflow-hidden" id="features">
      <div className="max-w-6xl mx-auto relative">
        <motion.div
          className="text-center mb-24"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        >
          <span className="inline-block px-5 py-2 rounded-full bg-brand-50/80 backdrop-blur-sm text-brand-700 text-sm font-semibold mb-8 tracking-wide">
            ( Approach )
          </span>
          <h2 className="text-4xl md:text-6xl font-bold text-gray-900 mb-8 tracking-tight leading-tight font-display" style={{ letterSpacing: '-0.02em' }}>
            Your Path to Wellness
          </h2>
          <p className="text-lg md:text-xl text-gray-600 max-w-2xl mx-auto leading-relaxed font-light">
            Discover how our AI companion supports your mental health journey with compassionate, intelligent care.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              className="group relative p-10 rounded-3xl transition-all duration-500 hover:shadow-2xl hover:shadow-brand-500/10 hover:-translate-y-2 overflow-hidden"
              style={{ backgroundColor: 'rgba(255, 255, 255, 0.3)', border: '1px solid rgba(255, 255, 255, 0.5)' }}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.7, delay: index * 0.1, ease: [0.16, 1, 0.3, 1] }}
            >
              
              <div className="relative z-10">
                <motion.div 
                  className="w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-50 to-brand-100 shadow-sm border border-brand-200/30 flex items-center justify-center mb-8 text-brand-600 group-hover:scale-110 group-hover:bg-gradient-to-br group-hover:from-brand-500 group-hover:to-brand-600 group-hover:text-white transition-all duration-500"
                  whileHover={{ rotate: [0, -10, 10, 0] }}
                  transition={{ duration: 0.5 }}
                >
                  <feature.icon size={30} strokeWidth={2} />
                </motion.div>
                <h3 className="text-xl font-bold text-gray-900 mb-4 tracking-tight">{feature.title}</h3>
                <p className="text-gray-600 leading-relaxed font-light">{feature.description}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default Features
