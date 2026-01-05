import { motion } from 'framer-motion'
import { Mail, Phone, Github, Linkedin, Twitter } from 'lucide-react'

function Footer() {
  return (
    <footer className="border-t pt-24 pb-12 px-6" style={{ borderTopColor: 'rgba(103, 26, 60, 0.2)' }}>
      <div className="max-w-6xl mx-auto">
        <motion.div
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-12 mb-20"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        >
          <div className="lg:col-span-1">
            <h3 className="text-2xl font-bold bg-gradient-to-r from-brand-600 to-brand-400 bg-clip-text text-transparent mb-6 tracking-tight">
              SoulSync
            </h3>
            <p className="text-gray-600 mb-8 leading-relaxed font-light">
              AI-powered mental health support, available whenever you need it. Nurturing your healing with compassion.
            </p>
            <div className="flex items-center gap-3">
              <motion.a 
                href="#" 
                className="w-11 h-11 rounded-full bg-white border border-gray-200 flex items-center justify-center text-gray-500 hover:text-white hover:bg-brand-500 hover:border-brand-500 transition-all shadow-sm hover:shadow-md hover:shadow-brand-500/20" 
                aria-label="Twitter"
                whileHover={{ scale: 1.1, y: -2 }}
                whileTap={{ scale: 0.95 }}
              >
                <Twitter size={18} />
              </motion.a>
              <motion.a 
                href="#" 
                className="w-11 h-11 rounded-full bg-white border border-gray-200 flex items-center justify-center text-gray-500 hover:text-white hover:bg-brand-500 hover:border-brand-500 transition-all shadow-sm hover:shadow-md hover:shadow-brand-500/20" 
                aria-label="LinkedIn"
                whileHover={{ scale: 1.1, y: -2 }}
                whileTap={{ scale: 0.95 }}
              >
                <Linkedin size={18} />
              </motion.a>
              <motion.a 
                href="#" 
                className="w-11 h-11 rounded-full bg-white border border-gray-200 flex items-center justify-center text-gray-500 hover:text-white hover:bg-brand-500 hover:border-brand-500 transition-all shadow-sm hover:shadow-md hover:shadow-brand-500/20" 
                aria-label="GitHub"
                whileHover={{ scale: 1.1, y: -2 }}
                whileTap={{ scale: 0.95 }}
              >
                <Github size={18} />
              </motion.a>
            </div>
          </div>

          <div>
            <h4 className="text-sm font-bold text-gray-900 uppercase tracking-wider mb-6 opacity-70">Product</h4>
            <ul className="space-y-4">
              <li><a href="#features" className="text-gray-600 hover:text-brand-600 transition-colors font-light">Features</a></li>
              <li><a href="#how-it-works" className="text-gray-600 hover:text-brand-600 transition-colors font-light">How It Works</a></li>
              <li><a href="#faq" className="text-gray-600 hover:text-brand-600 transition-colors font-light">FAQ</a></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-bold text-gray-900 uppercase tracking-wider mb-6 opacity-70">Resources</h4>
            <ul className="space-y-4">
              <li><a href="#" className="text-gray-600 hover:text-brand-600 transition-colors font-light">Privacy Policy</a></li>
              <li><a href="#" className="text-gray-600 hover:text-brand-600 transition-colors font-light">Terms of Service</a></li>
              <li><a href="#" className="text-gray-600 hover:text-brand-600 transition-colors font-light">Crisis Resources</a></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-bold text-gray-900 uppercase tracking-wider mb-6 opacity-70">Contact</h4>
            <ul className="space-y-4">
              <li className="flex items-center gap-3 text-gray-600 font-light">
                <Mail size={18} className="text-brand-500 flex-shrink-0" />
                <a href="mailto:support@SoulSync.ai" className="hover:text-brand-600 transition-colors">support@SoulSync.ai</a>
              </li>
              <li className="flex items-center gap-3 text-gray-600 font-light">
                <Phone size={18} className="text-brand-500 flex-shrink-0" />
                <span>988 (Crisis Lifeline)</span>
              </li>
            </ul>
          </div>
        </motion.div>

        <div className="pt-10 border-t border-gray-200/50 flex flex-col md:flex-row items-center justify-between gap-6">
          <p className="text-sm text-gray-500 font-light">
            © 2026 SoulSync. All rights reserved.
          </p>
          <p className="text-xs text-gray-500 max-w-md text-center md:text-right font-light leading-relaxed">
            Disclaimer: This is an AI support tool, not a replacement for professional therapy. If you are in immediate danger, please call emergency services.
          </p>
        </div>
      </div>
    </footer>
  )
}

export default Footer
