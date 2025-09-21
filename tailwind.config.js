/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/Python02/api/static/**/*.{html,js}",
    "./src/Python02/api/templates/**/*.html"
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Custom colors for task management system
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
  ],
}