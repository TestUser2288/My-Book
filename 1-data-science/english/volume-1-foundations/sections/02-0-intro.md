# Chapter 2: Probability

> "Chance is not disorder:
> it is an order that appears when you look **enough times**."

In chapter 1, all our numbers were known with certainty. Real data never are: tomorrow the owner may sell 12 items, or maybe 25. A customer will click on the ad, or not. A payment will be legitimate or fraudulent. **Probability** is the mathematical language of this uncertainty, and **statistics** (chapter 3) is its mirror image: starting from what we observe, work back to what is going on "behind the scenes".

## The path through this chapter

- **2.1 Probability and Bayes' theorem**: computing chances, and updating your beliefs when you learn something new. This is the heart of reasoning under uncertainty, and it is subtler than it looks.
- **2.2 Random variables and common distributions**: giving chance a "face" with the Bernoulli, binomial, Poisson, uniform, exponential and normal distributions, and knowing which one to choose.
- **2.3 Expected value, variance, covariance**: summing up a distribution in a few numbers, and measuring how two variables move together.
- **2.4 The law of large numbers and the central limit theorem**: the two results that make statistics possible. Why an average over many observations becomes reliable, and why the bell curve is everywhere.
- ➕ **Going further**: measure theory (what "probability" really means) and stochastic processes (chance that evolves over time).

> 💡 **Two ways to look at a probability.**
> - **Frequentist**: $P(\text{heads})=0.5$ means that, over a very large number of tosses, about half come up heads.
> - **Bayesian**: $P(\text{the delivery will arrive tomorrow})=0.8$ expresses a **degree of belief**, even for an event that will happen only once.
>
> The rules of calculation are the same in both cases. We will use both interpretations, depending on the situation.

> 💡 **Seeing is believing: simulation.** Many results in this chapter can be proved. But you can also **see them** by letting the computer "play" thousands of times: the proof helps you *understand why*, the simulation helps you *believe it*. The figures and orders of magnitude in this chapter come from such simulations, drawn with a fixed **seed**: with the same seed, you get exactly the same numbers. The book shows the results; the corresponding code is in the **Exercises and Applications Workbook**, which goes with every chapter.

> 📒 **Practice.** Chapter 2 of the workbook contains six guided applications (classifying reviews with Bayes, seeing the paradoxes by simulation, choosing a sample size, Markov chains, diversification, spending "with zeros") and ten solved exercises. Each section of this chapter ends by telling you which ones go with it.

```python hide
# Regenerates the chapter's figures (script build/fig_ch02.py) so that they stay in sync with the text.
import subprocess, sys
subprocess.run([sys.executable, "build/fig_ch02.py"], check=True)
```
