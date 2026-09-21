/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: '#121212',
        card: '#1e1e1e',
        accent: '#bb86fc',
        'accent-hover': '#9955e8',
        'rating-green': '#4caf50',
        'rating-yellow': '#ffb300',
        'rating-red': '#f44336',
        'rating-blue': '#2196f3',
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [],
}
