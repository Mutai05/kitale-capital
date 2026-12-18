/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./apps/**/*.py",
    "./apps/**/*.html",
    "./static/src/js/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        // Kitale Capital brand palette
        navy: {
          DEFAULT: "#14243A",
          50: "#e8edf4",
          100: "#c5d1e3",
          200: "#9fb2cd",
          300: "#7892b7",
          400: "#5878a5",
          500: "#3f608e",
          600: "#334f78",
          700: "#273d5e",
          800: "#1b2c45",
          900: "#14243A",
        },
        gold: {
          DEFAULT: "#C5A46D",
          light: "#d9c09a",
          dark: "#a8873e",
        },
        "brand-blue": "#1D4ED8",
        "brand-green": "#15803D",
        "brand-red": "#DC2626",
        "brand-bg": "#F5F7FA",
        "brand-text": "#202B38",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      maxWidth: {
        site: "1360px",
      },
      boxShadow: {
        card: "0 1px 3px 0 rgba(0, 0, 0, 0.08), 0 1px 2px 0 rgba(0, 0, 0, 0.04)",
        "card-hover": "0 4px 12px 0 rgba(0, 0, 0, 0.12)",
      },
    },
  },
  plugins: [
    require("daisyui"),
    require("@tailwindcss/typography"),
  ],
  daisyui: {
    themes: [
      {
        kitalecapital: {
          primary: "#14243A",
          "primary-content": "#ffffff",
          secondary: "#C5A46D",
          "secondary-content": "#14243A",
          accent: "#1D4ED8",
          "accent-content": "#ffffff",
          neutral: "#202B38",
          "neutral-content": "#ffffff",
          "base-100": "#F5F7FA",
          "base-200": "#edf0f4",
          "base-300": "#dde2ea",
          "base-content": "#202B38",
          info: "#1D4ED8",
          success: "#15803D",
          warning: "#D97706",
          error: "#DC2626",
        },
      },
    ],
    darkTheme: false,
    base: true,
    styled: true,
    utils: true,
    logs: false,
  },
};
