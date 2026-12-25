# English edition: design

## Intent
English becomes the **main version** of both series (Data Science, then Data Analyst). The French version is kept beside it.
Current scope: **Data Science, volume 1 only**. Other volumes follow later, one at a time.

## Layout
    1-data-science/
      plan/
      english/volume-1-foundations/        (main version)
      french/volume-1-fondations/ ... volume-5-risque-assurance/
`2-data-analysis/` gets the same layout when its translation starts.

## Decisions by the author
- Translate everything the reader sees: prose, code names, comments, data, database tables, chart labels, PDF styling.
- Names change too: people, products, file and folder names are English in the English version.
- All money is in **$**, in the French version as well.
- English is the main version: README leads with English; later corrections start in English and are carried to French.
- Chapter 1 is shown to the author before the rest is translated. Nothing is pushed before that approval.

## Calls made by the builder
- American English; "you"; same fictional shop, "the owner"; cities stay City A, City B...
- Only the currency symbol changes. Amounts are not converted, so every number stays the same.
- The $ change in French is done volume by volume, with each translation (volume 1 now).
- Same chapters, section numbers, exercise numbers, random seeds and results as the French version.
- English category labels keep the French alphabetical order where sorting affects results.
- A literal dollar in Markdown prose is written `\$`, because `$` opens a formula; in chart text it is escaped for matplotlib.
- One shared glossary, `1-data-science/english/GLOSSARY.md`, is binding for every translated volume.

## Approaches considered
1. Prose only, French code and data: quicker, but English readers meet `montant` and `livraison`. Rejected by the author.
2. Full translation in a separate self-contained volume folder: **chosen**.
3. One bilingual source with a language switch: less duplication, but it entangles text, code and outputs. Rejected.

## Done when
- `make check` reports 0 errors in both versions of volume 1, and numerical outputs match between them.
- No French remains in the English volume (text, code, charts, PDF), and no euro sign remains in either version of volume 1.
- Both PDFs of each version build, and their pages have been looked at.
- README links and build scripts point to the new locations.
