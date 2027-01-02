# Volume IV: Advanced and Modern Topics

*Deep learning, language models, big data, putting models into production and data engineering.* English edition, the main version of the series: a book (217 pages) and an exercises and applications workbook (147 pages). The French version is in `../../french/volume-4-sujets-avances`.

- `sections/`: source of the book. `workbook/`: source of the exercises and applications.
- `book/`: generated files (assembled Markdown and PDFs). Do not edit by hand.
- `build/`: scripts. `figures/`: charts. Terms and names follow `../GLOSSARY.md`.
- `data/`: datasets, generated with fixed seeds by `build/shop_data4.py`, plus a subset of MNIST (`build/download_mnist.py`). The customer reviews are written in English (about 6% in French), so a few text results differ from those of the French version.

**Contents**

| Chapter | Topics |
|---|---|
| Introduction | who the volume is for, map of the chapters; data and environment (everything runs offline) |
| 1. Deep learning | neuron, backpropagation by hand, optimizers, regularization; convolutional networks; recurrent networks and LSTM; ➕ frameworks (PyTorch), ➕ transfer, vision and OCR, ➕ networks against boosting on tables and series |
| 2. NLP and language models | TF-IDF and embeddings; attention and transformers; language models and decoding; ➕ text mining and sentiment; ➕ Hugging Face, LoRA, RAG, prompts, agents |
| 3. Big data and distributed computing | when to distribute, MapReduce, Amdahl's law, Parquet; Spark (plans, joins, skew); ➕ Hadoop, Kafka, streaming |
| 4. MLOps | pipelines and tests; deployment (validated API, versions); monitoring; ➕ orchestration, tracking and registry, CI/CD and containers, drift |
| 5. Data engineering | rerunnable ETL/ELT; quality; reconciliation; ➕ governance and pseudonymization; ➕ scraping and APIs |
| ➕ 6. Cloud platforms | economic model, service families, costs, security, choice (made-up prices) |
| ➕ 7. Demo applications | Streamlit, Shiny, tests without a browser, from prototype to real use |
| Closing pages (book) | key points |
| Workbook | exercises and applications for every chapter; a project, "deploy a model with a pipeline and monitoring"; 40 self-assessment questions |

```bash
bash setup-env.sh                  # once: Python environment (PyTorch CPU, Spark...), system tools
python build/download_models.py    # once: Hugging Face models and torchvision weights (about 820 MB, not in the repository)
make check   # reruns all the code without writing anything (0 errors expected; about 18 min)
make pdf     # assembles book/ and builds both PDFs
```

**Not executed** (the text says so each time): Docker, Kubernetes, Airflow, Kafka, Hadoop, TensorFlow, cloud services.
