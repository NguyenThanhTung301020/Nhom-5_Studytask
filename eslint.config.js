// Cấu hình ESLint ([D3] mục 9, bước 1). Chạy: npm run lint
// Chỉ bắt lỗi logic (biến chưa khai báo, dùng sai hook, …), không ép kiểu trình bày để không phải sửa hàng loạt tệp.
import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'

export default [
   { ignores: ['do-phu/', '.venv/', 'node_modules/', 'dist/', 'reset-worker/', 'du-lieu-thu/', 'docs/', '.claude/', 'playwright-report/', 'test-results/'] },

  js.configs.recommended,

  {
    files: ['**/*.{js,jsx,mjs}'],
    languageOptions: { ecmaVersion: 'latest', sourceType: 'module', parserOptions: { ecmaFeatures: { jsx: true } } },
    linterOptions: { reportUnusedDisableDirectives: 'warn' },
    rules: {
      // Biến thừa chỉ cảnh báo: dọn dần khi sửa tới tệp đó
      'no-unused-vars': ['warn', { args: 'none', caughtErrors: 'none', ignoreRestSiblings: true }],
      // catch rỗng được dùng có chủ ý (bỏ qua lỗi localStorage, âm báo, …)
      'no-empty': ['error', { allowEmptyCatch: true }],
      // Biểu thức chính quy bỏ ký tự BOM đầu tệp CSV có chủ ý
      'no-irregular-whitespace': ['error', { skipRegExps: true }],
    },
  },

  // Mã chạy trên trình duyệt
  {
    files: ['app.js', 'main.jsx', 'components/**/*.{js,jsx}', 'pages/**/*.{js,jsx}', 'utils/**/*.js'],
    // Bootstrap và Chart.js nạp bằng thẻ <script> trong index.html
    languageOptions: { globals: { ...globals.browser, Chart: 'readonly', bootstrap: 'readonly' } },
    plugins: { 'react-hooks': reactHooks },
    rules: {
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'warn',
    },
  },

  // Service worker của PWA ([D3] mục 17), chạy trong ngữ cảnh service worker, không có window
  {
    files: ['public/sw.js'],
    languageOptions: { sourceType: 'script', globals: { ...globals.serviceworker } },
  },

  // Kiểm thử và script chạy bằng Node
  {
    files:  ['tests/**/*.mjs', 'scripts/**/*.mjs', '*.config.js', '*.config.mjs'],
    languageOptions: { globals: { ...globals.node } },
  },
]
