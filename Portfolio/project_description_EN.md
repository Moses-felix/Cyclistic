# Cyclistic: customer analysis — Tableau

*Version française : [description_projet.md](description_projet.md)*

## Short text (portfolio card)
6.1 million real Divvy trips over a rolling 12 months. Members vs casual riders: hours, days, seasons, durations. Python pipeline refreshed automatically.

## Long text (project page, Tableau Public, GitHub)
**Business question.** Cyclistic, a Chicago bike-share network (Google Data Analytics certificate case study), wants to convert its casual riders into annual members. How do the two groups use the service differently?

**What I did.**
- **Took over an existing dashboard** (original design: Jhermien Paul Alejandria):
  - the published workbook was unusable (missing extract and images, a 4-day sample);
  - I rebuilt it on the **real Divvy data** and translated it into French;
  - I fixed the KPIs, which went blank as soon as a filter was applied (LOD + context filters).
- **Python pipeline**:
  - automatic download of the public monthly files;
  - documented cleaning (duplicates, durations under 1 min or over 24 h…) with a quality report per month;
  - aggregation of 6.1 M trips into ~35,000 rows, with a weighted average duration;
  - 11 blocking checks.
- **Automation**: a daily Windows task detects new months, updates the `.twbx` extract (Hyper API) and copies the data to OneDrive. Optionally, GitHub Actions and Google Sheets take over for an online refresh with the PC off.
- **Documentation**: French and English PDFs whose figures are recomputed from the data on every build.

**Findings (Nov 2025 – Oct 2026).**
- Members take 65% of trips. They ride on weekdays (Tuesday is busiest), with a morning peak at 8 am and another at 5 pm: commuting.
- Casual riders ride mostly in the afternoon, and Saturday is their busiest day. Weekends account for 38% of their trips, vs 24% for members.
- Their trips last 18.0 min on average, vs 12.1 min for members (× 1.5): leisure use.
- Summer accounts for 40% of trips, winter 8%. Electric bikes carry 71% of trips.

**Tools.** Tableau Desktop Public Edition, Python (pandas, Tableau Hyper API, ReportLab), Windows Task Scheduler, OneDrive, GitHub Actions, Google Sheets.

## Interview questions to prepare
1. Why aggregate the data, and how do you compute a correct average duration after aggregation?
2. Why did the `{MAX(...)}`-based KPIs go blank with filters, and what does a context filter change?
3. Which cleaning rules did you apply and why (< 1 min, > 24 h)?
4. Which marketing actions do you recommend based on these results?
