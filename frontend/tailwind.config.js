/**** Tailwind CSS Config ****/
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        navy: '#0b1b34',
        gold: '#c8a44b',
        slate: '#1b2b4b',
        brand: {
          bg: '#061323',
          bg2: '#0C1E36',
          card: 'rgba(255,255,255,0.08)',
          stroke: 'rgba(255,255,255,0.16)',
          text: '#F1F6FF',
          muted: '#AFC0D6',
          gold: '#F4B400',
          teal: '#2CD4D9',
          violet: '#7C8CFF',
        }
      },
      boxShadow: {
        glow: '0 10px 30px rgba(44, 212, 217, 0.20)',
        gold: '0 10px 30px rgba(244, 180, 0, 0.25)',
      },
      backdropBlur: {
        xs: '2px',
      },
      backgroundImage: {
        'brand-gradient': 'radial-gradient(60% 60% at 50% 10%, #0B1B2B 0%, transparent 60%), linear-gradient(180deg, #08131F 0%, #0A1625 100%)'
      },
      fontFamily: {
        serif: ['Georgia', 'Times New Roman', 'serif']
      }
    },
  },
  plugins: [require('@tailwindcss/typography')],
}
