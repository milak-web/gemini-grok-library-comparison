# Gemini vs Grok — independent library project

[Live site](https://milak-web.github.io/gemini-grok-library-comparison/) · [GitHub repository](https://github.com/milak-web/gemini-grok-library-comparison)

The user supplied FolioDesk as Gemini's implementation and library-manager.html as Grok's implementation of the same library borrowing prompt. This project is separate from the previous Codex–DeepSeek comparison.

`npm start` serves http://127.0.0.1:18949. `npm test` runs the common logic tests and additional diagnostics. `npm run report` generates the printable report. Python and Node.js are used; no npm packages need installing.

Home, Gemini, Grok, and Results stay visible in the top navigation. App frames remain loaded when switching views. Grok's initial demo administrator is username `admin`, password `admin`.

Both app HTML files are preserved byte for byte in dist/ and originals/. Hash equality is asserted by the test harness. The shared fixture has three titles and one copy each. Grok tests run as a locally authorized administrator; login is verified separately. Browser checks are recorded separately from Node logic tests. No model generation time, cost, or loading speed is invented.

These are browser-local demonstrations. Grok's role and password data are not server-enforced. Neither app has a shared database. Keep all data fictional when demonstrating them.

For GitHub Pages, publish the contents of dist/ at the repository site root; all app and report links are relative and work with a repository URL prefix.

The full source is on `main`; GitHub Pages publishes `gh-pages` from its root. After changes, run tests and regenerate the report, commit and push `main`, then run `git subtree push --prefix dist origin gh-pages`.
