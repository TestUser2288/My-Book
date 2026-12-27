## Chapter 1 summary

You can now:

- **compute by hand** a neuron, a layer and a complete **backpropagation** on a small network (and check the result by automatic differentiation and by finite differences); **count** the parameters of a network;
- **choose** an activation and a loss to suit the desired output (sigmoid, softmax, linear), **recognize** vanishing gradients and remedy them (ReLU, He initialization), **tune** an optimizer (the learning rate is still decisive) and **regularize** (weight decay, dropout, early stopping), judging over several seeds;
- **explain** why a **convolutional** network suits images (local and shared filters, pooling, receptive field), **track the shapes** layer by layer, and **augment** the data while respecting the label;
- **explain** a **recurrent** network, how the gradient vanishes over time, the **gates** of an LSTM (with one step computed by hand), and **forecast** a series while comparing it with a seasonal naive forecast and with boosting on lags, on a split by time;
- (optionally) **write** a PyTorch training loop, fix the seeds, save a model; **reuse** a pretrained network; **measure** an OCR reading by its character error rate; **compare** a network with boosting on a table using a corrected paired test.

The following table sums up **what we measured**, not what you read in enthusiastic articles:

| Problem | Simple baseline | Network | Measured verdict |
|---|---|---|---|
| MNIST digits (8,000 images) | boosting: 95.0% | dense network: 94.5%; **convolutional network: 96.2%** | the convolutional network does slightly better, with 5,258 parameters against 109,386 for the dense one |
| Digits shifted by 3 pixels | — | convolutional: 72.2%; dense: 49.0% | the convolutional network is more tolerant, without being invariant |
| Daily sales | seasonal naive: \$27.86; boosting: \$21.76 | LSTM: \$20.50 | the LSTM wins, on regular simulated data; noise floor: \$17.55 |
| Customer churn (AUC) | boosting: 0.8959 | network: 0.8694 | boosting does better |
| Digits, 2,000 images | regression on pixels: 87.2% | frozen ResNet: 92.5%; small CNN: 94.3% | transfer helps, but does not match a small, well-suited CNN |

The guiding thread of the chapter fits in one sentence: **deep learning is the right answer when the data have a structure** (neighboring pixels, ordered sequences) that the architecture knows how to exploit, and not necessarily elsewhere. In all cases, **the discipline of Volume III stays the same**: a baseline to beat, an honest split, several seeds, a stated uncertainty.

Chapter 2 turns to **text**: how a network represents words with embeddings (the idea seen in 1.6), the **attention** mechanism and language models; chapter 4 returns to the **export** and **putting into production** of a model like those of this chapter.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (backpropagation in `numpy`, optimizers, regularization, convolution by hand, data augmentation, LSTM against GRU, OCR of tilted invoices, network against boosting by data size) and exercises 1.1 to 1.12.
