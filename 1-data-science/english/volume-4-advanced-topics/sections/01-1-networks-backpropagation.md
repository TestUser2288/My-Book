## 1.1 Neural networks and backpropagation

> 💡 **Intuition.** A neural network is a **chain of small calculating machines**. Each one takes some numbers, combines them with a weighted sum, then "bends" the result with a simple function. By chaining a few dozen of these machines, we get a function that can draw almost any boundary. The only difficulty is **setting the weights**: that is the job of **backpropagation**, which is nothing other than the rule for differentiating composite functions, applied methodically.

### 1.1.1 A neuron is a logistic regression

A **neuron** receives a vector $\mathbf x=(x_1,\dots,x_p)$, computes a weighted sum and applies an **activation** function $\varphi$ to it:

$$a=\varphi(z),\qquad z=\mathbf w^\top\mathbf x+b=w_1x_1+\dots+w_px_p+b.$$

If $\varphi$ is the sigmoid $\sigma(z)=\frac1{1+e^{-z}}$, this neuron **is** a logistic regression (Volume II, section 2.2; Volume III, section 2.1): $a$ is a probability. A single neuron therefore draws a **straight** boundary in the feature space. Its power comes from assembly.

### 1.1.2 Activation functions: why bend?

Why not settle for weighted sums? Because chaining linear operations gives... a linear operation: $W_2(W_1\mathbf x)=(W_2W_1)\mathbf x$. Ten layers without activation are worth **a single layer**. It is the nonlinearity of $\varphi$ that gives the network its depth.

Three activations dominate:

| Activation | Formula | Derivative | Remark |
|---|---|---|---|
| **Sigmoid** | $\sigma(z)=\dfrac1{1+e^{-z}}$ | $\sigma(z)\,(1-\sigma(z))$ | output in $(0,1)$; derivative at most $0.25$ |
| **Hyperbolic tangent** | $\tanh(z)$ | $1-\tanh^2(z)$ | output in $(-1,1)$, centered; derivative at most $1$ |
| **ReLU** | $\max(0,z)$ | $1$ if $z>0$, $0$ otherwise | very simple, does not "saturate" for $z>0$ |

```python hide
z = np.linspace(-6, 6, 400)
sig = 1 / (1 + np.exp(-z))
fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.4), sharex=True)
for f, d, name, col in [(sig, sig * (1 - sig), "sigmoid", BLUE), (np.tanh(z), 1 - np.tanh(z) ** 2, "tanh", ORANGE), (np.maximum(0, z), (z > 0).astype(float), "ReLU", AQUA)]:
    axs[0].plot(z, f, color=col, lw=2, label=name); axs[1].plot(z, d, color=col, lw=2, label=name)
axs[0].set_title("activation function"); axs[1].set_title("derivative"); axs[0].set_ylim(-1.3, 2.2); axs[1].set_ylim(-0.05, 1.15)
axs[0].legend(frameon=False, loc="upper left"); axs[0].set_xlabel("z"); axs[1].set_xlabel("z")
style.save(fig, "ch01-activations.png")
NUM("sigmoid_prime_0", 0.25); NUM("sigmoid_prime_5", float(1 / (1 + np.exp(-5)) * (1 - 1 / (1 + np.exp(-5)))))
```
<!--output-->
```text
figure: ch01-activations.png
NUM sigmoid_prime_0 0.25
NUM sigmoid_prime_5 0.006648056670790033
```

![The three most common activations (left) and their derivatives (right). The derivative of the sigmoid never exceeds 0.25 and collapses toward 0 far from the origin; that of the ReLU is 1 wherever the neuron is active.](figures/ch01-activations.png)

The derivative matters as much as the function: it is what carries the learning signal back through the network. We will see in 1.1.6 why the small derivative of the sigmoid is a problem.

### 1.1.3 A network is a series of matrix products

Let us group $m$ neurons into a **layer**: their weights form a matrix $W$ with $m$ rows (one per neuron) and $p$ columns, their biases a vector $\mathbf b$. The layer computes in one go

$$\mathbf a=\varphi(W\mathbf x+\mathbf b).$$

A network with two hidden layers and one output is written $\hat y=f_3\big(f_2(f_1(\mathbf x))\big)$ with $f_k(\mathbf u)=\varphi_k(W_k\mathbf u+\mathbf b_k)$. The **number of parameters** is easy to count: a layer with $p$ inputs and $m$ outputs has $m\,(p+1)$ of them. For a network that reads a flattened image of $784$ pixels, with two hidden layers of $128$ and $64$ neurons and $10$ outputs (one score per digit):

$$128\times(784+1)+64\times(128+1)+10\times(64+1)=100{,}480+8{,}256+650=109{,}386\ \text{parameters}.$$

### 1.1.4 The loss: measuring the error

Training means **minimizing a loss** $L$ that measures the gap between the prediction and reality.

- **Regression**: the squared error $L=\frac12(\hat y-y)^2$.
- **Binary classification**: the cross-entropy $L=-\big[y\ln\hat y+(1-y)\ln(1-\hat y)\big]$ (the opposite of the log-likelihood of logistic regression).
- **Classification with $K$ classes**: we turn the $K$ scores $z_k$ into probabilities with the **softmax** function, $p_k=\dfrac{e^{z_k}}{\sum_j e^{z_j}}$, then we take $L=-\ln p_{y}$, the opposite of the logarithm of the probability given to the correct class.

> 📐 **A useful result: the gradient of softmax + cross-entropy.** For the loss $L=-\ln p_y$, we have $\dfrac{\partial L}{\partial z_k}=p_k-\mathbb 1_{k=y}$. In other words: *predicted probability minus actual probability (0 or 1)*. *Proof.* $L=-z_y+\ln\sum_je^{z_j}$; so $\partial L/\partial z_k=-\mathbb 1_{k=y}+\dfrac{e^{z_k}}{\sum_je^{z_j}}$. $\blacksquare$ For the sigmoid and binary cross-entropy, the result is the same: $\partial L/\partial z=\hat y-y$. This simplicity explains why the two are almost always paired.

### 1.1.5 Backpropagation, entirely by hand

Training by gradient descent requires $\partial L/\partial w$ for **every** weight of the network. The principle of **backpropagation** is the chain rule: if $L$ depends on $z_2$, which depends on $a_1$, which depends on $z_1$, which depends on $w$, then

$$\frac{\partial L}{\partial w}=\frac{\partial L}{\partial z_2}\cdot\frac{\partial z_2}{\partial a_1}\cdot\frac{\partial a_1}{\partial z_1}\cdot\frac{\partial z_1}{\partial w}.$$

We first compute all the values **going forward** (forward pass), then we work out the derivatives **going backward** (backward pass), reusing at each layer the result of the next layer. This is what makes the calculation efficient: a single round trip gives **all** the gradients.

Let us take the smallest interesting network: **two inputs, two hidden neurons (sigmoid), one output neuron (sigmoid)**, with binary cross-entropy. The values are chosen so that the calculations stay readable.

- Input: $\mathbf x=(1,\ 2)$, label $y=1$.
- Hidden layer: $W_1=\begin{pmatrix}0.1&0.3\\0.2&-0.1\end{pmatrix}$, $\mathbf b_1=(0,\ 0.1)$.
- Output: $W_2=(0.4,\ -0.2)$, $b_2=0.05$.

```python hide
sig_ = lambda u: 1 / (1 + np.exp(-u))
x_ = np.array([1.0, 2.0]); W1 = np.array([[0.1, 0.3], [0.2, -0.1]]); b1 = np.array([0.0, 0.1]); W2 = np.array([0.4, -0.2]); b2 = 0.05; y_ = 1.0; eta = 0.5
# forward pass
z1 = W1 @ x_ + b1; a1 = sig_(z1); z2 = W2 @ a1 + b2; a2 = sig_(z2); L0 = -(y_ * np.log(a2) + (1 - y_) * np.log(1 - a2))
# backward pass
d2 = a2 - y_; gW2 = d2 * a1; gb2 = d2
d1 = (W2 * d2) * a1 * (1 - a1); gW1 = np.outer(d1, x_); gb1 = d1
# gradient step
W2n, b2n, W1n, b1n = W2 - eta * gW2, b2 - eta * gb2, W1 - eta * gW1, b1 - eta * gb1
a2n = sig_(W2n @ sig_(W1n @ x_ + b1n) + b2n); L1 = -np.log(a2n)
for k, v in dict(z1a=z1[0], z1b=z1[1], a1a=a1[0], a1b=a1[1], z2=z2, a2=a2, L0=L0, d2=d2, gW2a=gW2[0], gW2b=gW2[1], d1a=d1[0], d1b=d1[1],
                 gW1aa=gW1[0, 0], gW1ab=gW1[0, 1], gW1ba=gW1[1, 0], gW1bb=gW1[1, 1], W2a_n=W2n[0], W2b_n=W2n[1], b2_n=b2n,
                 W1aa_n=W1n[0, 0], W1ab_n=W1n[0, 1], W1ba_n=W1n[1, 0], W1bb_n=W1n[1, 1], b1a_n=b1n[0], b1b_n=b1n[1], a2n=a2n, L1=L1,
                 sp1a=a1[0] * (1 - a1[0]), sp1b=a1[1] * (1 - a1[1])).items():
    NUM(k, float(v))
# check by automatic differentiation (PyTorch)
t = lambda v: torch.tensor(v, dtype=torch.float64, requires_grad=True)
tW1, tb1, tW2, tb2 = t(W1), t(b1), t(W2), t(b2)
tx = torch.tensor(x_, dtype=torch.float64)
output = torch.sigmoid(tW2 @ torch.sigmoid(tW1 @ tx + tb1) + tb2)
(-(torch.log(output))).backward()
ok = all(np.allclose(g.grad.numpy(), v) for g, v in [(tW1, gW1), (tb1, gb1), (tW2, gW2), (tb2, gb2)])
NUM("autograd_ok", ok)
# check by finite differences on one weight
def loss_w1(w):
    W = W1.copy(); W[0, 0] = w
    return -np.log(sig_(W2 @ sig_(W @ x_ + b1) + b2))
NUM("finite_diff_ok", bool(abs((loss_w1(0.1 + 1e-6) - loss_w1(0.1 - 1e-6)) / 2e-6 - gW1[0, 0]) < 1e-8))
```
<!--output-->
```text
NUM z1a 0.7
NUM z1b 0.1
NUM a1a 0.6681877721681662
NUM a1b 0.52497918747894
NUM z2 0.21227927137147845
NUM a2 0.5528714236348129
NUM L0 0.5926298114832312
NUM d2 -0.4471285763651871
NUM gW2a -0.2987658473141781
NUM gW2b -0.2347331967188111
NUM d1a -0.03965366455895319
NUM d1b 0.022300630766207096
NUM gW1aa -0.03965366455895319
NUM gW1ab -0.07930732911790637
NUM gW1ba 0.022300630766207096
NUM gW1bb 0.04460126153241419
NUM W2a_n 0.5493829236570891
NUM W2b_n -0.08263340164059446
NUM b2_n 0.27356428818259354
NUM W1aa_n 0.1198268322794766
NUM W1ab_n 0.3396536645589532
NUM W1ba_n 0.18884968461689647
NUM W1bb_n -0.1223006307662071
NUM b1a_n 0.019826832279476594
NUM b1b_n 0.08884968461689646
NUM a2n 0.6485893510309526
NUM L1 0.43295550363569685
NUM sp1a 0.22171287329310904
NUM sp1b 0.24937604019289197
NUM autograd_ok True
NUM finite_diff_ok True
```

**Forward pass.** We move forward, layer by layer:

| Step | Calculation | Value |
|---|---|---|
| $z_1^{(1)}$ | $0.1\times1+0.3\times2+0$ | $0.7000$ |
| $z_1^{(2)}$ | $0.2\times1-0.1\times2+0.1$ | $0.1000$ |
| $a_1^{(1)}=\sigma(z_1^{(1)})$ | | $0.6682$ |
| $a_1^{(2)}=\sigma(z_1^{(2)})$ | | $0.5250$ |
| $z_2$ | $0.4\times0.6682-0.2\times0.5250+0.05$ | $0.2123$ |
| $\hat y=a_2=\sigma(z_2)$ | | $0.5529$ |
| Loss $L=-\ln\hat y$ | | $0.5926$ |

The network gives class 1 a probability of 55.3%, while the truth is 1: the loss is 0.593.

**Backward pass.** We go back up. At the output, by the result of 1.1.4 (sigmoid and cross-entropy), $\delta_2=\dfrac{\partial L}{\partial z_2}=\hat y-y=-0.4471$. The gradients of the output layer follow immediately, because $z_2=\mathbf w_2^\top\mathbf a_1+b_2$:

$$\frac{\partial L}{\partial W_2}=\delta_2\,\mathbf a_1=(-0.2988,\ -0.2347),\qquad\frac{\partial L}{\partial b_2}=\delta_2=-0.4471.$$

For the hidden layer, the signal $\delta_2$ **travels back** to each hidden neuron, multiplied by the weight that connects them, then by the derivative of the sigmoid $a(1-a)$ (equal to $0.2217$ and $0.2494$):

$$\delta_1^{(j)}=\big(w_2^{(j)}\,\delta_2\big)\cdot a_1^{(j)}\big(1-a_1^{(j)}\big)\quad\Longrightarrow\quad\boldsymbol\delta_1=(-0.0397,\ 0.0223).$$

The gradients of $W_1$ are the outer product $\boldsymbol\delta_1\mathbf x^\top$:

$$\frac{\partial L}{\partial W_1}=\begin{pmatrix}-0.0397&-0.0793\\0.0223&0.0446\end{pmatrix},\qquad\frac{\partial L}{\partial\mathbf b_1}=\boldsymbol\delta_1.$$

**One step of gradient descent** (learning rate $\eta=0.5$): each parameter is decreased by $\eta$ times its gradient. We get $W_2=(0.5494,\ -0.0826)$, $b_2=0.2736$ and $W_1=\begin{pmatrix}0.1198&0.3397\\0.1888&-0.1223\end{pmatrix}$. Let us redo the forward pass with these new weights: the output goes from $0.5529$ to $0.6486$ and the **loss from $0.593$ to $0.433$**. The network has moved closer to the right answer.

> ✅ **Checked twice.** These gradients were recomputed by PyTorch's **automatic differentiation**: the four gradient tensors match the ones computed by hand (`autograd_ok = True`), and a **finite difference** on one weight (we compute $\frac{L(w+\varepsilon)-L(w-\varepsilon)}{2\varepsilon}$) gives the same value (`True`). This last check, called **gradient checking**, is the reflex to have when you write a backpropagation yourself.

Libraries (PyTorch, TensorFlow) do exactly this calculation, on millions of parameters, by automatically building the graph of operations during the forward pass. In practice you will never write backpropagation yourself; but having done it once explains **everything that follows**: why gradients can vanish, why initialization matters, why the ReLU changed the game.

> 📒 **Practice.** Workbook, chapter 1: application 1.1 (the same backpropagation in `numpy`, with gradient checking), exercises 1.1 to 1.4.

### 1.1.6 When gradients vanish (or explode)

In the backward pass, the error signal is **multiplied** at each layer by an activation derivative and by a weight. With $L$ layers, it goes through about $L$ multiplications. For the sigmoid, whose derivative is at most $0.25$, the signal is divided by at least 4 at each layer (unless large weights make up for it): after 10 layers, by more than a million. The first layers **hardly learn anymore**: this is the problem of **vanishing gradients**. Conversely, weights that are too large make them **explode**.

```python hide
def profile(activation, L=10, width=128, init=None, seed_=0):
    torch.manual_seed(seed_); layers = []
    for i in range(L):
        lin = nn.Linear(width if i else 20, width)
        if init == "he": nn.init.kaiming_normal_(lin.weight, nonlinearity="relu"); nn.init.zeros_(lin.bias)
        layers += [lin, activation()]
    m = nn.Sequential(*layers, nn.Linear(width, 1)); xx = torch.randn(64, 20); m(xx).pow(2).mean().backward()
    return np.array([m[2 * i].weight.grad.norm().item() for i in range(L)])
profiles = {"sigmoid": profile(nn.Sigmoid), "tanh": profile(nn.Tanh), "ReLU (default init.)": profile(nn.ReLU), "ReLU (He init.)": profile(nn.ReLU, init="he")}
fig, ax = plt.subplots(figsize=(7.2, 3.6))
for (name, g), col in zip(profiles.items(), [BLUE, ORANGE, AQUA, VIOLET]):
    ax.semilogy(np.arange(1, 11), g, marker="o", ms=4, lw=1.8, color=col, label=name)
ax.set_xlabel("layer (1 = closest to the input)"); ax.set_ylabel("gradient norm (log scale)"); ax.legend(frameon=False, fontsize=8.5)
style.save(fig, "ch01-gradients-depth.png")
for name, key in [("sigmoid", "sig"), ("tanh", "tanh"), ("ReLU (default init.)", "relu"), ("ReLU (He init.)", "relu_he")]:
    NUM("ratio_" + key, float(profiles[name][0] / profiles[name][-1]))
```
<!--output-->
```text
figure: ch01-gradients-depth.png
NUM ratio_sig 1.41074217000638e-09
NUM ratio_tanh 0.002294299424166555
NUM ratio_relu 0.0004316786113928346
NUM ratio_relu_he 0.08649793597165349
```

![Norm of the gradient in each of the 10 layers of a deep network (logarithmic scale). With the sigmoid, the first layer receives a signal about a billion times weaker than the last one.](figures/ch01-gradients-depth.png)

Let us measure it: in a 10-layer network, the ratio between the gradient of the first layer and that of the last is $1.4\times10^{-9}$ with the sigmoid, $2.3\times10^{-3}$ with tanh, $4.3\times10^{-4}$ with the ReLU and the default initialization, and only $0.09$ with the ReLU and **He initialization**. Three remedies have become standard:

1. **The ReLU**: its derivative is 1 for active neurons, so the signal is no longer crushed.
2. **A good initialization.** If the weights are drawn with too small a variance, the signal dies out; too large, it explodes. **Glorot** initialization (variance $\frac{2}{n_{\text{in}}+n_{\text{out}}}$, suited to tanh) and **He** initialization (variance $\frac2{n_{\text{in}}}$, suited to the ReLU) keep the variance of the signal stable from one layer to the next.
3. The **residual connections** (*skip connections*) of deep networks: we add the input of the layer to its output, $\mathbf a=\mathbf x+f(\mathbf x)$, which leaves the gradient a direct path backward (see ResNet, section 1.5).

### 1.1.7 Optimizers: how to go down

The gradient descent of Volume I (section 1.3.3) takes a step in the direction opposite to the gradient. In practice we do not compute the gradient on all the data, but on a small **batch** (*mini-batch*) drawn at random: this is **stochastic gradient descent** (SGD), faster and better suited to large datasets. Three variants are found everywhere:

- **SGD**: $w\leftarrow w-\eta\,g$.
- **With momentum**: we keep a moving average of the gradients, $v\leftarrow\beta v+g$ then $w\leftarrow w-\eta v$; this "velocity" smooths the oscillations and speeds up in narrow valleys.
- **Adam**: it adapts the learning rate **parameter by parameter** by tracking the average of the gradients $m$ and that of their squares $v$:
$$m\leftarrow\beta_1m+(1-\beta_1)g,\quad v\leftarrow\beta_2v+(1-\beta_2)g^2,\quad w\leftarrow w-\eta\,\frac{\hat m}{\sqrt{\hat v}+\varepsilon},$$
where $\hat m$ and $\hat v$ are the averages corrected for their initial bias. The usual values are $\beta_1=0.9$, $\beta_2=0.999$.

```python hide
xt_p, xv_p, xte_p = xt.reshape(len(xt), -1), xv.reshape(len(xv), -1), xte.reshape(len(xte), -1)
mlp = lambda: nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 10))
curves = {}
for name, f in [("SGD", lambda p: torch.optim.SGD(p, lr=0.05)), ("SGD with momentum", lambda p: torch.optim.SGD(p, lr=0.05, momentum=0.9)), ("Adam", lambda p: torch.optim.Adam(p, lr=1e-3))]:
    set_seed(0); m_ = mlp(); curves[name] = train_model(m_, xt_p, yt, xv_p, yv, epochs=10, optimizer=f)
fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.4))
for (name, h), col in zip(curves.items(), [BLUE, ORANGE, AQUA]):
    axs[0].plot(range(1, 11), h["loss"], marker="o", ms=3.5, lw=1.8, color=col, label=name); axs[1].plot(range(1, 11), h["acc_val"], marker="o", ms=3.5, lw=1.8, color=col, label=name)
axs[0].set_title("training loss"); axs[1].set_title("validation accuracy"); axs[0].set_xlabel("epoch"); axs[1].set_xlabel("epoch"); axs[0].legend(frameon=False)
style.save(fig, "ch01-optimizers.png")
for name, key in [("SGD", "sgd"), ("SGD with momentum", "mom"), ("Adam", "adam")]:
    NUM("val_" + key, curves[name]["acc_val"][-1]); NUM("loss1_" + key, curves[name]["loss"][0]); NUM("loss10_" + key, curves[name]["loss"][-1])
```
<!--output-->
```text
figure: ch01-optimizers.png
NUM val_sgd 0.8845
NUM loss1_sgd 2.2470313053131106
NUM loss10_sgd 0.3550329856872559
NUM val_mom 0.9345
NUM loss1_mom 1.3827055535316468
NUM loss10_mom 0.055472042486071585
NUM val_adam 0.919
NUM loss1_adam 1.260920684337616
NUM loss10_adam 0.12132565373182297
```

![Three optimizers on the same network (MNIST, 10 epochs, same data and same initialization). Left, the training loss; right, the validation accuracy.](figures/ch01-optimizers.png)

On the same network, after 10 epochs, plain SGD reaches 88.4% validation accuracy, SGD with momentum 93.5% and Adam 91.9%. The lesson is not that "Adam is the best": SGD with momentum wins here, because **the learning rate was tuned for it** ($0.05$) and not for Adam ($0.001$, its usual value). The **learning rate** is the most influential setting of a training run: too small, we make no progress; too large, the loss oscillates or diverges. Adam is popular because it is **not very sensitive** to this setting, not because it is always better.

### 1.1.8 Regularization: keeping the network from learning by heart

A network has so many parameters that it can **memorize** a training set: the training error drops to zero, while the error on new data stays high (this is the overfitting of Volume III, section 1.3). Four ways to limit it:

- **Weight decay**: we penalize the size of the weights, as Ridge regression does (Volume II, section 1.5), to get smoother functions.
- **Dropout**: at each step, we **switch off at random** a fraction $p$ of the neurons. The network can no longer rely on one particular neuron: it has to spread the information. At prediction time, we switch them all back on (with a scaling that preserves the expected value, see exercise 1.5 of the workbook).
- **Early stopping**: we track the validation error and keep the weights of the best epoch (the same principle as early stopping in boosting, Volume III, section 2.4.5).
- **Batch normalization**: we center and scale the activations of each batch; this stabilizes training and regularizes slightly.

To **see** overfitting, we need little data. Let us train a wide network (512-512) on only 1,000 images, and compare the four variants, **over three seeds** so as not to mistake chance for a real effect.

```python hide
x1, y1 = xi[:1000].reshape(1000, -1), yi[:1000]; xv2, yv2 = xi[2000:8000].reshape(6000, -1), yi[2000:8000]
wide = lambda p=0.0: nn.Sequential(nn.Linear(784, 512), nn.ReLU(), nn.Dropout(p), nn.Linear(512, 512), nn.ReLU(), nn.Dropout(p), nn.Linear(512, 10))
variants = [("no regularization", dict(), 0.0), ("weight decay (0.01)", dict(wd=1e-2), 0.0), ("dropout (0.5)", dict(), 0.5), ("early stopping", dict(patience=5), 0.0)]
results = {}
for name, kw, p in variants:
    accs = []
    for s in range(3):
        set_seed(s); m_ = wide(p); h = train_model(m_, x1, y1, xv2, yv2, epochs=60, lr=1e-3, **kw); accs.append((h["acc_train"][-1], h["acc_val"][-1] if "best_epoch" not in h else accuracy(m_, xv2, yv2)))
        if name == "no regularization" and s == 0: h_none = h
    results[name] = np.array(accs)
for k, (name, a) in enumerate(results.items()):
    NUM(f"reg{k}_train", a[:, 0].mean()); NUM(f"reg{k}_val", a[:, 1].mean()); NUM(f"reg{k}_sd", a[:, 1].std(ddof=1))
list_ = list(results.values()); NUM("reg_gain_dropout", 100 * (list_[2][:, 1].mean() - list_[0][:, 1].mean())); NUM("reg_loss_wd", 100 * (list_[0][:, 1].mean() - list_[1][:, 1].mean()))
fig, ax = plt.subplots(figsize=(7.2, 3.5))
ax.plot(range(1, 61), h_none["acc_train"], color=BLUE, lw=2, label="training"); ax.plot(range(1, 61), h_none["acc_val"], color=ORANGE, lw=2, label="validation")
ax.set_ylim(0.6, 1.02); ax.set_xlabel("epoch"); ax.set_ylabel("accuracy"); ax.legend(frameon=False, loc="lower right"); ax.set_title("1,000 images, no regularization")
style.save(fig, "ch01-overfitting.png")
```
<!--output-->
```text
NUM reg0_train 1.0
NUM reg0_val 0.8910555555555556
NUM reg0_sd 0.0006735753140545991
NUM reg1_train 0.9963333333333333
NUM reg1_val 0.8826111111111111
NUM reg1_sd 0.0016187558093703762
NUM reg2_train 1.0
NUM reg2_val 0.9009444444444444
NUM reg2_sd 0.0025073964658659494
NUM reg3_train 1.0
NUM reg3_val 0.8901111111111111
NUM reg3_sd 0.002036700308869256
NUM reg_gain_dropout 0.9888888888888836
NUM reg_loss_wd 0.8444444444444477
figure: ch01-overfitting.png
```

![Without regularization, training accuracy reaches 100% within a few epochs while validation accuracy levels off: the gap between the two curves measures the overfitting.](figures/ch01-overfitting.png)

| Variant (1,000 images, 3 seeds) | Training accuracy | Validation accuracy (mean ± standard deviation) |
|---|---|---|
| no regularization | 100.0% | 89.1% ± 0.1 |
| weight decay (0.01) | 99.6% | 88.3% ± 0.2 |
| dropout (0.5) | 100.0% | 90.1% ± 0.3 |
| early stopping | 100.0% | 89.0% ± 0.2 |

The network without regularization learns the 1,000 images by heart (100.0% in training) but gets only 89.1% right on new ones. **Dropout** is the most useful variant here: it gains 1.0 validation point, clearly more than the standard deviation between seeds (around 0.1 to 0.3 points). Weight decay with this coefficient (0.01) **costs** 0.8 points: a coefficient that is too strong holds the network back, and it would need tuning. Early stopping changes nothing measurable here. Remember two things: the effect of a regularization depends on its **setting** and on the problem, and you must **measure it over several seeds** before proclaiming that a trick "works".

### 1.1.9 What networks can do, and what they cost

A theoretical result explains the versatility of networks: the **universal approximation theorem** (Cybenko, 1989; Hornik, 1991) states that a network with **a single hidden layer**, if it is wide enough, can approximate any continuous function on a bounded domain, to any desired accuracy. Be careful about what it **does not say**: it does not say how many neurons are needed (possibly an enormous number), nor that gradient descent **will find** the right weights, nor that the network **will generalize**. It is an existence theorem, not a recipe.

Let us see what this gives on MNIST, against the baselines of Volume III. The 784-128-64-10 network of section 1.1.3 is defined and trained like this:

```python
model = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 10))
history = train_model(model, xt_p, yt, xv_p, yv, epochs=25, lr=3e-3)
print(n_parameters(model), "parameters | test accuracy:", round(accuracy(model, xte_p, yte), 4))
```
<!--output-->
```text
109386 parameters | test accuracy: 0.9445
```

The `train_model` function contains the training loop; we will look at it in detail in 1.4.

```python hide
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
NUM("mlp_params", n_parameters(model)); NUM("mlp_test", accuracy(model, xte_p, yte)); NUM("mlp_train", history["acc_train"][-1])
lr_ = LogisticRegression(max_iter=300).fit(xt_p.numpy(), yt.numpy()); NUM("logit_test", lr_.score(xte_p.numpy(), yte.numpy()))
gb_ = lgb.LGBMClassifier(n_estimators=100, num_leaves=31, n_jobs=2, verbose=-1, random_state=0).fit(xt_p.numpy(), yt.numpy()); NUM("lgbm_test", gb_.score(xte_p.numpy(), yte.numpy()))
```
<!--output-->
```text
NUM mlp_params 109386
NUM mlp_test 0.9445
NUM mlp_train 1.0
NUM logit_test 0.891
NUM lgbm_test 0.9495
```

| Model (trained on 8,000 images) | Test accuracy |
|---|---|
| Logistic regression (on the pixels) | 89.1% |
| Boosting (LightGBM, 100 trees) | 95.0% |
| Dense network 784-128-64-10 (109,386 parameters) | 94.5% |

> ⚠️ **The network does not "beat" boosting here.** A multilayer perceptron trained on 8,000 images gets about the same score as a boosting model with its default settings. The advantage of deep learning on images does not come from *dense* layers, but from the **convolutional** layers of the next section, which exploit the structure of the image. A dense network treats the 784 pixels as 784 separate columns, just as boosting would.

> ✅ **Key takeaways.**
> - A **neuron** = weighted sum + activation; a **layer** = a matrix product; a network = layers chained together; its number of parameters can be counted by hand.
> - The **nonlinearity** of activations is indispensable; the **ReLU** and a good **initialization** fight vanishing gradients.
> - **Backpropagation** is the chain rule applied from back to front; with sigmoid (or softmax) and cross-entropy, the output gradient is simply "prediction minus truth".
> - **Adam** is not very sensitive to the learning rate; the **learning rate** is still the decisive setting.
> - Regularization (weight decay, dropout, early stopping) limits overfitting; judge it over **several seeds**.
> - The universal approximation theorem is an existence theorem: it guarantees neither learning nor generalization.

> 📒 **Practice.** Workbook, chapter 1: applications 1.2 and 1.3, exercise 1.5.
