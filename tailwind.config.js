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
          DEFAULT: "#10243E",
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
          DEFAULT: "#C8A96B",
          light: "#E6D4AF",
          dark: "#A78645",
        },
        "brand-blue": "#2563EB",
        "brand-green": "#16784A",
        "brand-red": "#C23B33",
        "brand-bg": "#F4F6F8",
        "brand-text": "#1E293B",
        canvas: "#F8FAFC",
        ink: "#0F172A",
        line: "#E4E7EC",
      },
      fontFamily: {
        sans: ["Inter", "Manrope", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["Manrope", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      maxWidth: {
        site: "1280px",
        content: "1120px",
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.04)",
        "card-hover": "0 12px 32px rgba(15, 23, 42, 0.10)",
        "shell": "0 1px 3px rgba(15, 23, 42, 0.06)",
      },
      borderRadius: {
        sm: "6px",
        md: "10px",
        lg: "14px",
        xl: "18px",
        "2xl": "24px",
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
