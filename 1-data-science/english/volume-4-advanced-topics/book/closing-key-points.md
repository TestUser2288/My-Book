# Key points

> "A model that always answers is not a model that is always right."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (deploying a model with a pipeline and monitoring) and a **self-assessment** of forty questions are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eight steps, from the structure of the project to the go-live report, then forty questions with their answers.

## The key points, chapter by chapter

| Chapter | What you should take away |
|----------|----------------------------------------|
| **1. Deep learning** | A network is a stack of **simple differentiable functions** that **backpropagation** adjusts by gradient descent; we know how to compute it by hand and check it. Gradients can vanish (ReLU, initialization), the **learning rate** remains decisive, **regularization** is judged over several seeds. **Convolutional** networks exploit neighboring pixels, **recurrent** networks an ordered sequence. On a table, **boosting** remains hard to beat. |
| **2. NLP and language models** | All the progress in text processing is a better way of **turning words into vectors**: counting, TF-IDF, embeddings, **attention**. A simple baseline (TF-IDF + logistic regression) and a **test that breaks out of the mold** are worth more than a large model judged on sentences similar to the training data. A language model **predicts a next token**; **pretraining** brings the generalization; hallucination, confidentiality and cost remain limits. A **RAG** is evaluated link by link, and the security of an **agent** is in its harness. |
| **3. Big data and distributed computing** | **Distributing is a means, not an end**: its cost is measured in data that travel (the **shuffle**). One machine that is enough is better than ten that coordinate; DuckDB or pandas is often enough. **MapReduce** works because the combination is **associative**; **Amdahl's law** puts a bound on the gain. With Spark, we read the **plan**; we deal with **key skew** and **small files**. Under "at least once", we write **idempotent** processing. |
| **4. MLOps** | **An ML model fails silently.** A single **pipeline** for training and serving, **tests** that block, **validated** inputs, deployment **in stages** with **rollback**, four layers of **monitoring**. **Feature drift** and **concept drift** do not show up in the same indicators: the PSI spots the first, only the performance (or the calibration) spots the second. |
| **5. Data engineering** | Data is reliable only if **every transformation is explicit, measured and replayable**. **Nothing is lost silently** (conservation equation), a load is **replayable** (key, merge), quality is **measured** by dimension, reconciliation is judged by **precision and recall** with a review queue. A bare hash does not protect: we need a **secret key**. |
| **➕ 6. Cloud platforms** | The cloud **trades investment for dependence and vigilance**. We reason with **thresholds** (reserve the base, rent the peak), we watch the **egress fees**, we apply **least privilege**, and the prices in the chapter are **invented**: it is the assumptions that matter. |
| **➕ 7. Demo applications** | A successful demo is shown **without lying** and repeated **without its author**. Bounded inputs, **uncertainty** on display, an explanation whose sum reproduces the score, tests **without a browser**, secrets outside the code. When another program needs the model, we move to an **API**. |
| **Project (workbook)** | Structure and configure → tested pipeline → track the runs and register → serve through an API that validates → log and monitor → measure the drift and decide on retraining → automate → **go-live report** (go / no-go). |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The structure of the data dictates the architecture.** Pixels, sequences, text: a network is a good fit when it knows how to exploit a structure; on a table, a simple baseline remains formidable.
> 2. **We measure before we believe.** A simple baseline, a test that breaks out of the mold, a difference quoted with its uncertainty: the figures in this volume sometimes contradict the enthusiasm.
> 3. **The cost of data or of a computation is the cost of moving it.** Shuffles between machines, egress fees, training-serving skew: whatever travels costs money and gets distorted.
> 4. **Whatever learns or computes goes through a single path.** One pipeline, one data contract, one registry: two paths always end up diverging.
> 5. **The most serious failures are silent.** A unit defect, a concept drift, an empty result: no exception, but a degraded decision. We test the inputs, we monitor the outputs.
> 6. **Everything can be replayed, everything can be withdrawn.** Idempotence, version aliases, rollback, fixed seeds and pinned versions: we put into production only what we can redo and undo.

## And now?

You now know how to **train a network, process text, scale up, deploy and monitor a model**, and make the data that feed it reliable. The next volumes continue according to the plan of the series; in the meantime, the best training is to take **one of your own datasets** and go through the steps of the project: simple baseline, tested pipeline, serving, monitoring.

> ✅ **Key takeaway, quite simply.** A model in production is not a file: it is **a tested pipeline, data under control, a service that validates, monitoring that watches and a way to roll back**. The model is only one of the building blocks.
