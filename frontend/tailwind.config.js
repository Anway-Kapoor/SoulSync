/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#fad4e5',
          100: '#f6cee0',
          200: '#f3b3d1',
          300: '#ed8db8',
          400: '#e45c96',
          500: '#992759',
          600: '#671a3c',
          700: '#4d1430',
          800: '#330d1f',
          900: '#1a0710',
        },
        accent: {
          50: '#fff5f0',
          100: '#ffe8d4',
          200: '#ffd1a9',
          300: '#ffba7e',
          400: '#ffa353',
          500: '#ff8c28',
          600: '#cc7020',
          700: '#995418',
          800: '#663810',
          900: '#331c08',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'Helvetica Neue', 'Arial', 'Noto Sans', 'sans-serif'],
        display: ['Funnel Display', 'Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
