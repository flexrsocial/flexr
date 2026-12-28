// Lint fuer das ausgelieferte JavaScript unter frontend/.
//
// Aufgesetzt am 28.12.2026. Vorher gab es keinen: Die CI prueft seit dem
// 22.09.2026 Backend (pytest) und Android (Gradle), das JavaScript lief
// ungeprueft mit - obwohl die Web-App unter frontend/app/index.html die
// groesste einzelne Codemenge des Projekts ist.
//
// Zwei Dinge sind hier ungewoehnlich und beabsichtigt:
//
// 1. `sourceType: "script"`. Nichts hier ist ein ES-Modul; alles laeuft als
//    klassisches Skript im Browser, meist in einer eigenen Klammer-Funktion.
//    Mit "module" wuerde ESLint `await` auf oberster Ebene erlauben und
//    `this` anders behandeln als der Browser es tut.
//
// 2. eslint-plugin-html. Der Grossteil des Codes steht INLINE in <script>-
//    Bloecken (allein app/index.html ueber 10.000 Zeilen). Ein Lint nur ueber
//    die eigenstaendigen .js-Dateien wuerde genau die Datei auslassen, auf die
//    es am meisten ankommt.
import globals from "globals";
import js from "@eslint/js";
import html from "eslint-plugin-html";

// Namen, die eine Datei benutzt, aber eine andere definiert. Ohne diese Liste
// meldet no-undef jede Verwendung, obwohl sie beabsichtigt ist.
const projektGlobals = {
  FlexrI18n: "readonly",   // i18n.js
  t: "readonly",           // i18n-app.js
};

export default [
  {
    // Hier liegt kein JavaScript, das uns gehoert: Python, Kotlin, Swift,
    // Gradle-Zeug und Fremdcode. Bewusst vollstaendig aufgezaehlt statt per
    // Negativ-Muster - so faellt beim Dazukommen eines Verzeichnisses auf,
    // dass jemand eine Entscheidung treffen muss.
    ignores: [
      "**/node_modules/**",
      "backend/**",
      "android/**",
      "android-native/**",
      "ios/**",
      "docs/**",
    ],
  },
  js.configs.recommended,
  {
    files: ["frontend/**/*.js", "frontend/**/*.html"],
    plugins: { html },
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "script",
      globals: { ...globals.browser, ...projektGlobals },
    },
    rules: {
      // Leere catch-Bloecke sind hier durchgehend Absicht: localStorage im
      // privaten Modus, JSON.parse auf einer Fehlerantwort. Andere leere
      // Bloecke bleiben gemeldet - die waeren tatsaechlich verdaechtig.
      "no-empty": ["error", { allowEmptyCatch: true }],
      // Funktionsargumente, die nur der Signatur wegen dastehen, und die
      // Fehlervariable eines catch sind kein toter Code.
      "no-unused-vars": ["error", { args: "none", caughtErrors: "none" }],
    },
  },
  {
    // Der Service Worker laeuft nicht im Fenster, sondern im Worker-Kontext.
    files: ["frontend/sw.js"],
    languageOptions: { globals: { ...globals.serviceworker } },
  },
  {
    // deploy/ecosystem.config.js ist die PM2-Konfiguration: Sie laeuft unter
    // Node und ist CommonJS (module.exports), nicht Browser-JavaScript. Ohne
    // diesen Block liest ESLint sie als ES-Modul mit Browser-Globals und
    // meldet `module` als undefiniert.
    files: ["deploy/**/*.js"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "commonjs",
      globals: { ...globals.node },
    },
  },
];
