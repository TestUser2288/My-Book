## Chapter 2 summary

You can now:

- **write and read formulas**: relative, absolute and mixed references, named ranges, Excel tables that grow by themselves;
- **aggregate under conditions** (`SUMIFS`, `COUNTIFS`, `AVERAGEIFS`) and **decide** (`IF`, `IFS`, `AND`, `OR`, `IFERROR`, knowing that the last one hides every error);
- **look up** a value in another table (`VLOOKUP` and its pitfalls, `INDEX+MATCH`, `XLOOKUP`), checking that the key is **unique**;
- **clean text** and **handle dates** (serial numbers, `EOMONTH`, `DATEDIF`, working days), and spot a **day/month inversion**;
- **recognize Excel's errors** (`#N/A`, `#REF!`, `#DIV/0!`, `#VALUE!`...) and find your way in an Excel set to another language;
- **build a pivot table**, group dates, show proportions, understand that a calculated field gives a **ratio of sums**, and **cross-check** the table by another path;
- **import and clean a messy export** with Power Query (replayable steps), setting the delimiter, the **encoding** and the **regional settings**, counting the rows at each step and **checking a total**;
- **structure a workbook** (README, data, calculations, presentation), keep **tidy data**, separate the **assumptions** from the formulas, maintain a **control sheet** and recognize the classic spreadsheet errors;
- (optionally) describe a star-shaped **data model**, write **DAX measures**, place **macros** and **Office Scripts**, decide **when to leave Excel**; place **Google Sheets** (`QUERY`, `IMPORTRANGE`, `ARRAYFORMULA`) and **Data Studio** (formerly Looker Studio).

The chapter has put numbers on habits that often remain slogans. All these numbers were **cross-checked with a second tool** (pandas or SQL).

| What we measured | Result |
|---|---|
| The owner's workbook | 29,827 rows, 12,946 orders, 3,875 customers, **\$1,324,763.72** |
| 25 checked formulas (LibreOffice) against pandas | largest gap zero to the cent |
| Row-by-row recalculation against the `amount` column | a gap of **8 cents** (rounding at the line) |
| `SUM` over a range 800 rows too short | **\$33,638.83** gone, no message |
| 2025 gross margin | \$639,810.88 (**48.30%** of revenue) |
| Pivot table: 18 cells (category × channel), 72 cells (category × month) | zero gap against `SUMIFS` |
| 500 rows copied twice | total inflated by **\$20,866.33**, duplicates detected by the controls |
| Register export: 289 raw rows → sales rows | **280** (3 at the top, 1 header, 4 repeated headers, 1 total removed) |
| Repair of the missing amounts against the export's total | a gap of **\$2.62**: an ignored discount |
| Join on the item name (not unique) | 280 rows → **560**, total doubled |
| 2026 margin depending on the volume assumption | \$699,147.47 (+5%) or \$665,854.73 (stable) |
| Website revenue, three tools (formula, SQL, pandas) | **\$617,715.45** everywhere |

The thread running through the chapter fits in one sentence: **a spreadsheet number is reliable only if it can be cross-checked**. Cross-checking takes several forms: a total compared with an independent source, the number of rows before and after each transformation, the same query in two tools, a control sheet. Whatever functions you master, the discipline stays the same.

> ⚠️ **What this chapter could not check.** Excel was not installed: the formulas were computed with LibreOffice, which may differ from Excel (in one case, the square root of a negative number gives `#VALUE!` instead of `#NUM!`, and a numeric key is compared with text more leniently). The format codes of `TEXT` depend on Excel's language. **Real pivot tables**, **Power Query**, **Power Pivot and DAX**, **VBA**, **Office Scripts**, **Google Sheets** and **Data Studio** were not run: the corresponding scripts are marked "not run", with the expected result recomputed with pandas or SQL. The menus and labels of the "screenshots" (drawn mock-ups) are **to be checked** in your version.

Chapter 3 teaches **SQL**, the language of databases. There you will find most of the questions of this chapter again ("how much, for which category, in which month?"), written this time in a language that handles millions of rows without difficulty, that **replays** exactly and that depends on no menu.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (explore and check the workbook, aggregate under conditions, enrich by lookup, clean text and dates, cross-check a pivot table, replay a Power Query chain, audit a workbook, triangulate Excel, SQL and pandas) and exercises 2.1 to 2.12.
