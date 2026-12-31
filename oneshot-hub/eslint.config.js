import js from '@eslint/js';
import tseslint from 'typescript-eslint';
export default tseslint.config(js.configs.recommended,...tseslint.configs.recommended,{files:['src/**/*.{ts,tsx}'],languageOptions:{globals:{window:'readonly',document:'readonly',navigator:'readonly',localStorage:'readonly',fetch:'readonly',URLSearchParams:'readonly',URL:'readonly',Intl:'readonly',HTMLInputElement:'readonly'}},rules:{'no-undef':'off'}});
