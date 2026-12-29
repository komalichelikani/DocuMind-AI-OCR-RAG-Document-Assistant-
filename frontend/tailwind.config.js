/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark premium color palette
        dark: {
          900: '#0B0F19',
          800: '#111827',
          700: '#1F2937',
          600: '#374151',
        },
        gray: {
          // Extend default gray scale with missing shades
          250: '#D1D5DB',  // Used as subtle light text (between gray-200 and gray-300)
          850: '#1a2130',  // Used as subtle dark borders / backgrounds
        },
        brand: {
          500: '#3B82F6', // Cobalt blue
          600: '#2563EB',
          cyan: '#06B6D4',
          indigo: '#6366F1',
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
