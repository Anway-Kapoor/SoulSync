export const API_CONFIG = {
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'
}

export const CRISIS_RESOURCES = {
  suicideLifeline: {
    name: 'Suicide & Crisis Lifeline',
    number: '988',
    description: '24/7 free and confidential support'
  },
  crisisTextLine: {
    name: 'Crisis Text Line',
    number: 'Text HOME to 741741',
    description: 'Free, 24/7 crisis support via text'
  }
}
