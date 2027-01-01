## Chapter 5 summary

You can now:

- **classify** a variable (nominal, ordinal, discrete or continuous quantitative, binary, date, text, identifier), give it a **level of measurement** (nominal, ordinal, interval, ratio), and deduce its **legitimate summaries**; explain why the mean of an identifier makes no sense and why that of an opinion scale calls for caution;
- **check** that a technical type matches the statistical type, read a file without losing a zero or a date, and tell apart a cell that is **not applicable**, **deliberately empty**, or **missing**;
- recognize the **grain** of a table and avoid **double counting** (a number of lines is not a number of orders);
- sort a source by its **origin**, its **mode of production**, and its **population**, draw up its **identity card** and check the relationships between tables, **document the rights** (ownership, license, personal data, consent), and be wary of a pseudonymization that could be mistaken for anonymization;
- follow the **steps of a survey** (objective, population, sampling frame, sample, questionnaire, pilot, fieldwork, analysis) and tell apart the **types of questions**;
- **measure** nonresponse by comparing respondents with the people invited, **correct** it by weighting, **bound** it without assumptions, **clean** a survey (duplicates, straight-lining), and give an NPS its **confidence interval**;
- (optional) **word** neutral questions and **test** a wording with a split-ballot, **compare** sampling designs, **size** a sample, name the **survey biases** and measure how large they are;
- (optional) **read** open data along with their description, **query an API** that is paginated and rate-limited, **scrape** a web page **politely**, and check it against another source.

The chapter put numbers on ideas that people like to repeat without measuring them:

| Question | What we measured |
|----------------------|--------------------------------------|
| Mean satisfaction, 958 raw responses | 3.64 out of 5; after cleaning, 3.58 |
| Response rate | 24.0% (931 distinct responses for 3,875 people invited) |
| **Built-in** nonresponse bias | about 0.01 point (truth: 3.607; expected among respondents: 3.615) |
| Bounds on satisfaction **without assumptions** | from 1.63 to 4.67: unusable |
| NPS after cleaning | −21.1 points, interval from −26.5 to −15.7 |
| Customers who are unique on city + birth year | 3.4%: pseudonymization is not anonymization |
| Convenience sample against the truth | \$488 estimated instead of \$342 |
| Responses for a margin of ±3 points (population of 3,875) | 837 |
| Reported share of customers who returned an item, with one third underreporting | 22.6% against a true 34.0% |

The idea of the chapter fits in one sentence: **a number is worth only what produced it**: the measurement (type, level, grain), the source (population, rights), the collection (who responded, how the question was asked). The owner has an answer: yes, the 3.64 rating can be trusted **here**, because we were able to compare the respondents with the people invited, and because we know the built-in truth. Without that comparison, nobody could have said so. In real life, you will not have the truth: you will be left with the comparison with what you know about the nonrespondents, weighting, bounds, and honesty about the limits.

> 🧭 **In practice: five questions before you believe a number.**
> 1. **What does it measure**, on what scale, and does this calculation make sense at this level of measurement?
> 2. **What is the grain** of the table I computed it from, and did I count anything twice?
> 3. **Where do the data come from**, who is not in them, and am I allowed to use them?
> 4. **Who responded** (or was observed), and how do the absent differ?
> 5. **How uncertain is it**: confidence interval, possible bias, and written assumptions?

This chapter completes the foundations. Volume II, *Data Preparation*, takes these data as they arrive, imperfect, and teaches you to **clean, transform, and make them reliable** before the analysis.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (a table's identity card, types at reading, the grain trap, cleaning the survey and the NPS, respondents against people invited, sampling designs, a paginated API, polite scraping) and exercises 5.1 to 5.12.
