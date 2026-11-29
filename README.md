# PortfolioChat

A React portfolio with topic shortcuts and a chat interface. Replies are drawn from the profile in `src/profile.js`, so the site runs on static hosting without a backend or API key.

## Local development

```sh
npm ci
npm test
npm run dev
```

Edit the portfolio profile and chat replies in `src/profile.js`. AI experience and the associated case studies are in `src/ai-experience.js`.

## Résumé

Edit `resume/resume.json` and regenerate both public downloads with the optional Python tooling:

```sh
python -m pip install -r resume/requirements.txt
python resume/generate.py
```

The generator writes the PDF and editable DOCX to `public/`.

## GitHub Pages

Push the project to your GitHub repository’s `main` branch. In **Settings → Pages**, select **GitHub Actions** as the source. Run **Deploy portfolio to GitHub Pages** from the **Actions** tab if the initial push occurred before Pages was configured. The workflow builds the site and publishes `dist/`. The relative Vite base supports repository sites and root sites.
