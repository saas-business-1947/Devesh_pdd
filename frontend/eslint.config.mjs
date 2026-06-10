import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    rules: {
      // Standard client-side data fetching on mount
      "react-hooks/set-state-in-effect": "off",
      "@next/next/no-img-element": "warn",
      "@typescript-eslint/no-explicit-any": "off",
    },
  },
  globalIgnores([
    ".next/**",
    "out/**",
    "build/**",
    "android/**",
    "next-env.d.ts",
  ]),
]);

export default eslintConfig;
