/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          900: "#09090b",
          850: "#121214",
          800: "#18181b",
          700: "#27272a",
        },
        cyber: {
          neon: "#00ffcc",
          blue: "#00d2ff",
          purple: "#9d4edd",
          red: "#ff3366",
        }
      }
    },
  },
  plugins: [],
}
