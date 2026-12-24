module.exports = {
  content: [
    "./docs/index.html",
    "./docs/assets/**/*.js"
  ],
  theme: {
    extend: {}
  },
  plugins: [],
  safelist: [
    "hidden",
    "flex",
    "grid",
    "block",
    "inline-flex",
    "relative",
    "absolute",
    "fixed",
    "sticky",
    "w-full",
    "min-w-0",
    "flex-1",
    "overflow-hidden",
    "overflow-x-auto",
    "overflow-y-auto"
  ]
};
