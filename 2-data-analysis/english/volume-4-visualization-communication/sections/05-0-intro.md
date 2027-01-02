# Chapter 5: Presenting to Nontechnical Audiences

> "What we found matters less than what the other person understood and decided."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch05 as O
D = os.environ["DATA"]
F = O.facts(D)
SIM = O.incremental_simulation(F)
print("promotion days:", F["promo_days"], "| sessions:", F["n_sessions"], "| website orders:", F["n_site_orders"])
O.figures(F, SIM)
```
<!--output-->
```text
promotion days: 153 | sessions: 127022 | website orders: 6078
figure: ch05-room.png
figure: ch05-three-audiences.png
figure: ch05-color-blindness.png
figure: ch05-structure-10min.png
figure: ch05-recommendation-chart.png
figure: ch05-uncertainty.png
figure: ch05-vague-request.png
figure: ch05-power-interest.png
figure: ch05-negotiation.png
figure: ch05-loop.png
```

One Tuesday morning, the owner puts their head around your office door. "The management meeting is **Thursday of next week**. I have put the promotions on the agenda. **You have ten minutes.** The logistics manager will be there, the accountant, and the representative of the bank that handles our account. Tell them what you found, and tell them what we should do."

You have done the hardest part: the analysis is finished, checked by several methods, and you are proud of it. It fills forty pages of results, with a regression, a margin counterfactual, a simulation, and a tipping point. And this is where many analysts **lose** what they have gained: they present **what they did** instead of what **the other person should take away**, they talk about the method when they are asked for a decision, or they mumble "there is some uncertainty" when people expect "here is what to do, and here is the margin of error".

This chapter contains almost no calculation: it is about **speaking**, **listening**, and **preparing**. The first two sections follow your week of preparation; the last two, which are optional, look upstream (understanding what you are being asked) and more widely (negotiating, collaborating, staying honest).

## The path through this chapter

- **5.1 Know your audience.** Who is in the room, what each person knows, wants, and fears; how to say **the same result** to three different people; how to translate jargon into plain sentences; how to make your material readable (color blindness, projection); what changes when you present remotely.
- **5.2 Presenting results and recommendations.** A ten-minute presentation: the **answer first**, three pieces of evidence, a recommendation that can be carried out, the decision you are asking for; how to talk about **uncertainty** without losing the room; how to handle questions, objections, the unwelcome number, and the mistake discovered during the meeting; the five-line meeting recap.
- **5.3 ➕ Gathering requirements, stakeholder interviews, framing the business question.** From "I want a dashboard" to a question you can test; the structured interview; the scoping sheet.
- **5.4 ➕ Cross-cutting skills.** Telling a story, negotiating (saying no without closing the door), collaborating with business teams, handling a disagreement over a number, professional ethics, feedback, career development.

> 💡 **Intuition.** Presenting is **translating**: from your language (the method, the uncertainty, the assumptions) into the other person's (the decision, the risk, the money, the time). A good translation loses nothing important, but it keeps only what is needed to decide.

## The chapter's data

This chapter does not produce a new analysis: it **presents** those of the previous volumes. The numbers used as examples come from the simulated shop (Volume III): the effect of promotions on orders and on margin (Volume III, volume project), late deliveries by carrier and by month (Volume III, chapter 11), website conversion by source (Volume III, chapter 10), and the 2025 budget (Volume III, chapter 7). Everything is **simulated**; the built-in truth is that of Volume III's generators. Every number quoted is recomputed by a block that is run, often a hidden one.

The "promotions" are the three the shop runs every year: the winter sales, the summer sales, and Black Friday week. The data cover three years, 2023 to 2025, that is nine promotions and 153 days.

In the dialogues and scenarios, people are referred to **by their role** (the owner, the logistics manager, the accountant, the lender, who is the bank's representative): no name and no real company appears.
