# Publishing for free: dashboard, documents, video and portfolio

*Version française : [guide_publication.md](guide_publication.md)*

| What | Where (free) | Why |
|---|---|---|
| Interactive dashboard | **Tableau Public** | the only free host for Tableau workbooks, viewable without an account |
| Code, notebook, data, docs | **GitHub** (public repository) | shows your method; data recruiters look there |
| Demo video | **YouTube** as "unlisted" (or Vimeo) | mobile-friendly streaming, without using your site's bandwidth |
| PDF documentation | your site (`docs/` folder) or GitHub | light, downloadable files |
| Portfolio | **Netlify** (your current site) | ties everything together |

## 1. Tableau Public
1. Open the workbook in **Tableau Desktop Public Edition** (the Free Edition cannot publish).
2. *Server > Tableau Public > Save to Tableau Public*, with the title "Cyclistic : analyse des clients (FR)".
3. On the published page, open **Settings**: add the description (`Portfolio/project_description_EN.md`, or `Portfolio/description_projet.md` in French) and allow downloads if you wish.
4. Click **Share** and copy the link. It is used for the "View the dashboard" button and the embed code.

To update the online version, repeat step 2: publishing replaces the previous version.

## 2. GitHub
1. Create a public repository `cyclistic-analyse-clients-tableau`.
2. Push the project folder. The `.gitignore` excludes the log, backups, the `Data Source/Brut` cache (Divvy zips) and the Google key.
3. GitHub rejects files over 100 MB. Thanks to aggregation, the `.twbx` (< 2 MB) and the CSV go through without trouble. For a heavier file (video, old .pbix), use a **Release**: *Releases > Draft a new release* tab, then drag the file in as an attachment.
4. GitHub displays `README.md` (English) as the repository home page. It links to `LISEZMOI.md` (French), and vice versa.

## 3. Video
- Record 60 to 90 seconds: the business problem, one page, one filter, one insight. On Windows, use Win + Alt + R (Xbox Game Bar) or the Snipping Tool.
- Upload it to YouTube as **unlisted**, then embed it:
  ```html
  <iframe src="https://www.youtube-nocookie.com/embed/VIDEO_ID" title="Cyclistic demo"
          loading="lazy" allowfullscreen style="width:100%;aspect-ratio:16/9;border:0"></iframe>
  ```
- Avoid hosting an MP4 directly on Netlify: on the free plan, each GB served to visitors uses credits, and the site is paused when they run out.
- For a silent preview on the project card, a short GIF or WebM (< 3 MB) is enough.

## 4. Netlify portfolio
1. Add the card and, if you like, the embedded dashboard: `Portfolio/integration_portfolio.html`.
2. Copy `Docs/Documentation_Cyclistic_FR.pdf` and `Docs/Documentation_Cyclistic_EN.pdf` to your site's `docs/` folder, and the screenshots to `images/`.
3. Keep images light (WebP, ≤ 300 KB) and group your changes into a single deploy: on the current free plan, each production deploy also uses credits.

## 5. Option: fully automatic online refresh (Google Sheets + GitHub Actions)
This project lends itself to full automation: the Divvy data is public, and GitHub Actions can download it itself, without your PC.

1. Create an empty Google Sheet. In Google Cloud, create a **service account**, enable the Google Sheets and Google Drive APIs, then download the JSON key. It is excluded by `.gitignore`: never publish it.
2. Share the Google Sheet with the service account's email, with Editor rights.
3. Run the notebook once with `GOOGLE_SHEET_ID` and `CLE_COMPTE_SERVICE` filled in. The `trajets_agreges` and `qualite` tabs are created.
4. In Tableau:
   - *Data > New Data Source > Google Drive* → `trajets_agreges` tab;
   - then *Data > Replace Data Source* (old source → new one);
   - check that the fields are recognised: `ride_date` as a date, `rides` and `total_minutes` as numbers.
5. Publish with **"Keep my data in sync"** ticked.
6. Copy `Automatisation/actualisation_mensuelle.yml` to `.github/workflows/` and add the `GOOGLE_SHEET_ID` and `GCP_SA_KEY` secrets. GitHub checks every day whether Divvy has published a new month and updates the Google Sheet; Tableau Public re-reads the data within 24 hours.
