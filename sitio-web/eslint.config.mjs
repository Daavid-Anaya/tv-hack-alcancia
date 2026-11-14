import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

// Hexagonal architecture boundaries: dependencies must point inward
// (app → application → domain). Infrastructure implements application ports.
const FRAMEWORK_IMPORTS = ["next", "next/*", "react", "react/*", "react-dom", "react-dom/*"];

const restrictLayers = (layers, message) => [
  "error",
  {
    patterns: [
      {
        group: [...FRAMEWORK_IMPORTS, ...layers.flatMap((layer) => [`@/${layer}/*`, `**/${layer}/**`])],
        message,
      },
    ],
  },
];

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    files: ["src/domain/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-imports": restrictLayers(
        ["application", "infrastructure", "app", "components"],
        "Domain must stay pure: no framework, application, infrastructure or UI imports.",
      ),
    },
  },
  {
    files: ["src/application/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-imports": restrictLayers(
        ["infrastructure", "app", "components"],
        "Application depends only on domain and its own ports, never on adapters or UI.",
      ),
    },
  },
  // Override default ignores of eslint-config-next.
  globalIgnores([
    // Default ignores of eslint-config-next:
    ".next/**",
    "out/**",
    "build/**",
    "next-env.d.ts",
  ]),
]);

export default eslintConfig;
