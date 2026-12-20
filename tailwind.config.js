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
        // ── Brand palette ────────────────────────────────────────────
        navy: {
          DEFAULT: "#10243E",
          50:  "#EEF2F7",
          100: "#D1DBE9",
          200: "#A3B7D2",
          300: "#7593BC",
          400: "#4770A5",
          500: "#2D5590",
          600: "#234579",
          700: "#1A3561",
          800: "#122549",
          900: "#0A1631",
        },
        gold: {
          DEFAULT: "#F0BA4A",
          light:   "#F9D988",
          muted:   "#EBCB7F",
          dark:    "#C28A1D",
          xdark:   "#8B5D0B",
        },
        emerald: {
          DEFAULT: "#08785F",
          light:   "#DDF3E9",
          dark:    "#075B49",
          xdark:   "#064638",
        },
        coral: {
          DEFAULT: "#C95F46",
          light:   "#FCE8E0",
        },

        // ── Semantic surface / text tokens ────────────────────────────
        canvas:   "#F8FAFC",   // page background
        surface:  "#FFFFFF",   // card / panel
        "surface-raised": "#F1F5F9",  // table row hover, input bg
        ink:      "#0F172A",   // primary headings
        body:     "#334155",   // body copy
        muted:    "#64748B",   // secondary / hint text
        faint:    "#94A3B8",   // placeholder / disabled
        line:     "#E2E8F0",   // default border
        "line-md":"#CBD5E1",   // focus border

        // ── Functional colours ────────────────────────────────────────
        "brand-bg":    "#F7F8F5",
        "brand-text":  "#233044",
        "brand-blue":  "#2764A5",
        "brand-green": "#08785F",
        "brand-red":   "#B23C40",
        "brand-amber": "#9A5708",
      },

      fontFamily: {
        sans:    ["Inter",   "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["Manrope", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        mono:    ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },

      fontSize: {
        "2xs": ["11px", "16px"],
        xs:    ["12px", "18px"],
        sm:    ["13px", "20px"],
        base:  ["15px", "24px"],
        lg:    ["17px", "26px"],
        xl:    ["19px", "28px"],
        "2xl": ["22px", "30px"],
        "3xl": ["26px", "34px"],
        "4xl": ["32px", "40px"],
        "5xl": ["40px", "48px"],
        "6xl": ["52px", "60px"],
      },

      maxWidth: {
        site:    "1280px",
        content: "1100px",
        prose:   "72ch",
      },

      boxShadow: {
        // layered shadows for depth
        card:       "0 1px 2px rgba(15,23,42,0.04), 0 4px 16px rgba(15,23,42,0.06)",
        "card-hover":"0 8px 28px rgba(15,23,42,0.12)",
        shell:      "0 1px 3px rgba(15,23,42,0.08)",
        "shell-lg": "0 4px 24px rgba(15,23,42,0.10)",
        modal:      "0 20px 60px rgba(15,23,42,0.24)",
        input:      "0 1px 2px rgba(15,23,42,0.04) inset",
        "input-focus": "0 0 0 3px rgba(37,99,235,0.14)",
        none:       "none",
      },

      borderRadius: {
        DEFAULT: "8px",
        sm:  "5px",
        md:  "8px",
        lg:  "12px",
        xl:  "16px",
        "2xl":"22px",
        "3xl":"28px",
      },

      spacing: {
        "4.5": "18px",
        "13":  "52px",
        "15":  "60px",
        "18":  "72px",
      },

      transitionDuration: {
        DEFAULT: "150ms",
        fast:    "100ms",
        medium:  "250ms",
        slow:    "400ms",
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
          // Core DaisyUI semantic tokens → brand palette
          "primary":          "#10243E",
          "primary-content":  "#FFFFFF",
          "secondary":        "#F0BA4A",
          "secondary-content":"#10243E",
          "accent":           "#08785F",
          "accent-content":   "#FFFFFF",
          "neutral":          "#1E293B",
          "neutral-content":  "#FFFFFF",
          "base-100":         "#F7F8F5",
          "base-200":         "#EFF2ED",
          "base-300":         "#DDE4DE",
          "base-content":     "#1E293B",
          "info":             "#0EA5E9",
          "info-content":     "#FFFFFF",
          "success":          "#16784A",
          "success-content":  "#FFFFFF",
          "warning":          "#B45309",
          "warning-content":  "#FFFFFF",
          "error":            "#C23B33",
          "error-content":    "#FFFFFF",
          "--rounded-btn":    "8px",
          "--rounded-box":    "12px",
          "--rounded-badge":  "9999px",
          "--animation-btn":  "0.1s",
        },
      },
    ],
    darkTheme: false,
    base:   true,
    styled: true,
    utils:  true,
    logs:   false,
  },
};
