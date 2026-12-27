## 1.4 ➕ Going further: deep learning frameworks

> 🧭 Optional section. It is useful as soon as you write your own networks; you can skip it if you only want to understand the principles.

So far, we have used the `train_model` function (supplied with the book) so as not to clutter the explanations. This section opens the box: what a **framework** provides, what a training loop looks like, and how PyTorch compares with TensorFlow/Keras.

### 1.4.1 What a framework provides

A deep learning framework brings four things that we did by hand in section 1.1, and that it does **for you**:

1. **tensors** (arrays with several dimensions), usable on a processor as well as on a graphics card;
2. **automatic differentiation**: it records the operations performed and computes all the gradients (this is the `backward()` that we compared with our manual backpropagation);
3. ready-made **layers and optimizers** (`Linear`, `Conv2d`, `LSTM`, `Adam`...);
4. the means to **save, load and deploy** models.

### 1.4.2 PyTorch and TensorFlow/Keras

The two dominant frameworks are **PyTorch** (Meta) and **TensorFlow** with its **Keras** interface (Google). This book uses PyTorch, which has become the standard in research and in most recent projects.

| | PyTorch | TensorFlow / Keras |
|---|---|---|
| Style | you write the training loop; the graph is built **at run time** | `model.fit(...)` does everything; the graph can be compiled |
| Debugging | like ordinary Python (`print`, breakpoints) | less direct in compiled mode |
| Flexibility | very high (unusual architectures, research) | high, but the high-level API is more prescriptive |
| Deployment | ONNX export, TorchScript, dedicated servers | very complete deployment ecosystem (mobile, browser) |
| Typical use | research, language models, most new projects | existing production systems, embedded deployment |

The same small network is written like this in Keras (code **not run** here: TensorFlow is not installed in the book's environment):

```python noexec
import keras
model = keras.Sequential([keras.layers.Input((784,)), keras.layers.Dense(64, activation="relu"), keras.layers.Dense(10)])
model.compile(optimizer="adam", loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True), metrics=["accuracy"])
model.fit(x_train, y_train, epochs=5, batch_size=128, validation_data=(x_val, y_val))
```

> 💡 **Which one should you choose?** The choice matters less than people think: the concepts (tensors, gradients, layers, optimizers) are the same, and a network written in one can be translated into the other in an hour. Choose the one your team has mastered, or the one whose ecosystem you need (pretrained models, deployment).

### 1.4.3 A readable training loop

Here is the loop that `train_model` runs, reduced to the essentials: at each **epoch** (one pass over all the data), we shuffle the examples, cut them into **batches**, and for each batch we chain four moves: reset the gradients to zero, compute the loss, backpropagate, update.

```python
set_seed(0)                                                  # before creating the model
model = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 10))
optimizer = torch.optim.Adam(model.parameters(), lr=3e-3)
for epoch in range(3):
    order = torch.randperm(len(xt_p))                        # shuffle the examples
    for start in range(0, len(order), 128):
        batch = order[start:start + 128]
        optimizer.zero_grad()                                # 1. reset the gradients
        loss = nn.functional.cross_entropy(model(xt_p[batch]), yt[batch])   # 2. loss
        loss.backward()                                      # 3. backpropagation
        optimizer.step()                                     # 4. update the weights
    print(f"epoch {epoch + 1}: loss of the last batch = {loss.item():.3f}")
```
<!--output-->
```text
epoch 1: loss of the last batch = 0.414
epoch 2: loss of the last batch = 0.224
epoch 3: loss of the last batch = 0.205
```

These four moves are found in **every** PyTorch training program. Two classic oversights: leaving out `zero_grad()` (the gradients **accumulate** from one batch to the next, and training can diverge) and evaluating the model without `model.eval()` or `torch.no_grad()` (dropout stays active, and memory is wasted storing a useless graph).

### 1.4.4 Processor, graphics card and reproducibility

PyTorch places tensors on a **device**: `cpu` or `cuda` (an NVIDIA graphics card). The code of the previous section runs on either one if you move the model and the data with `.to(device)`. Graphics cards massively speed up large networks (matrix multiplications), but not small ones: for the examples of this chapter, a processor is enough.

```python
print("graphics card available on this machine:", torch.cuda.is_available())
device = "cuda" if torch.cuda.is_available() else "cpu"
model = model.to(device)                   # the data move in the same way: x.to(device)
```
<!--output-->
```text
graphics card available on this machine: False
```

**Reproducibility** requires fixing the seeds of the random generators (`torch.manual_seed`, `np.random.seed`) **before** creating the model and shuffling the batches. Let us check that two training runs with the same seed give exactly the same loss, and that another seed gives a slightly different result:

```python hide
def final_loss(g):
    set_seed(g); m = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 10)); o = torch.optim.Adam(m.parameters(), lr=3e-3)
    for _ in range(3):
        order = torch.randperm(len(xt_p))
        for start in range(0, len(order), 128):
            batch = order[start:start + 128]; o.zero_grad(); p = nn.functional.cross_entropy(m(xt_p[batch]), yt[batch]); p.backward(); o.step()
    with torch.no_grad(): return nn.functional.cross_entropy(m(xv_p), yv).item()
pa, pb, pc = final_loss(0), final_loss(0), final_loss(1)
NUM("repro_a", f"{pa:.6f}"); NUM("repro_b", f"{pb:.6f}"); NUM("repro_c", f"{pc:.6f}"); NUM("repro_ok", pa == pb)
```
<!--output-->
```text
NUM repro_a 0.319800
NUM repro_b 0.319800
NUM repro_c 0.315035
NUM repro_ok True
```

| Training run | Validation loss |
|---|---|
| seed 0, first run | 0.319800 |
| seed 0, second run | 0.319800 |
| seed 1 | 0.315035 |

The first two rows are identical (exact equality: `True`). On a graphics card, some operations remain nondeterministic (the order of the additions varies), and the equality is then only approximate; `torch.use_deterministic_algorithms(True)` forces determinism, at the cost of speed. In all cases, **the result of a network depends on the seed**: to compare two models, you need several seeds (as we did in 1.1.8).

### 1.4.5 Saving and reloading

A trained model is saved in the form of its **state dictionary** (`state_dict`): the values of all its parameters. To reload it, we recreate **the same architecture**, then load the values into it.

```python
path = "model_ch01.pt"
torch.save(model.state_dict(), path)
copy = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 10))   # same architecture
copy.load_state_dict(torch.load(path)); copy.eval()
print("same outputs after reloading:", torch.allclose(model.cpu()(xte_p[:50]), copy(xte_p[:50])))
```
<!--output-->
```text
same outputs after reloading: True
```

```python hide
import os
os.remove(path)
```

To **deploy** a model outside Python (production server, browser, mobile), we export it to a neutral format such as **ONNX**, which fast inference engines can read. Chapter 4 of this volume returns to this when it puts models into production.

> ✅ **Key takeaways.**
> - A framework provides **tensors, automatic differentiation, layers, optimizers** and tools for saving.
> - The PyTorch training loop comes down to four moves: `zero_grad`, loss, `backward`, `step`.
> - Fixing the **seeds** makes a training run reproducible on a processor; comparing models requires several seeds.
> - We save the `state_dict`, and reload it into the same architecture.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.10.
