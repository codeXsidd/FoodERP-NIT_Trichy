/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          800: '#1e293b',
          900: '#0f172a',
          950: '#020617',
        },
        brand: {
          primary: '#1e3a8a', // Dark navy blue
          accent: '#0284c7',  // Clean corporate cyan
        }
      }
    },
  },
  plugins: [],
}
