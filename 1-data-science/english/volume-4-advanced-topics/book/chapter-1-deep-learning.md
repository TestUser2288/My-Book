# Chapter 1: Deep Learning

> "A neural network is not a brain. It is a long composition of very simple functions, whose parameters we adjust by gradient descent. Everything else is engineering."

The previous volumes built models from **features that we had chosen**: the number of orders, recency, the average order value. The analyst's work was to craft the right columns, then to let a model (a regression, a forest, a boosting model) combine them. Faced with an image, a sound or a sentence, this method hits a wall: there is no "recency" column in a photograph. There are **hundreds of thousands of pixels**, and nobody can write by hand the formula that turns those pixels into "this is a 7".

**Deep learning** answers this wall with a simple idea: **learn the features too**. A network stacks layers; each one transforms the output of the previous one; the first layers learn elementary patterns (edges), the next ones assemble them (loops, corners), and the last ones decide ("it's a 7"). Everything is learned **end to end**, with the same optimization method as logistic regression: gradient descent (Volume I, section 1.3.3).

## The path through this chapter

- **1.1 Neural networks and backpropagation**: the neuron, layers, activation functions, and above all **backpropagation**, which we will compute **entirely by hand** on a small network before leaving it to the machine. Optimizers, vanishing gradients, regularization.
- **1.2 Convolutional networks**: how to exploit the structure of an image (neighborhood, repetition) with very few parameters.
- **1.3 Recurrent networks and LSTMs**: how to read a sequence (the shop's daily sales) while keeping a memory.
- ➕ **1.4 Frameworks**: PyTorch in practice, compared with TensorFlow/Keras.
- ➕ **1.5 Transfer learning, computer vision, document OCR**: reusing a network that is already trained; reading invoices.
- ➕ **1.6 Deep learning for tabular data and time series**: when it is better **not** to use it.

> 🧭 **Honesty as a guiding thread.** Deep learning is spectacular on images, sound and text, but it is neither free nor magic. Every comparison in this chapter is made **against a baseline** (logistic regression, boosting, a naive method) and with the rules of Volume III: untouched test set, several seeds, uncertainty. You will see cases where the network wins clearly, cases where it barely matches a simple method, and cases where it loses.

## The data for this chapter

| Dataset | Content | Used in |
|---|---|---|
| **MNIST** (real) | images of handwritten digits, 28 × 28 pixels; we keep 10,000 of them for training and 2,000 for testing | 1.1, 1.2, 1.5 |
| `daily_sales.csv` (simulated) | three years of the shop's daily sales | 1.3 |
| `customers_ml.csv` (simulated) | the customers of Volume III, with churn as the target | 1.6 |
| invoices (generated) | images of invoices made with a drawing library | 1.5 |

MNIST is a **real** dataset: a public database of handwritten digits (LeCun, Cortes and Burges), obtained through OpenML, free to use for research and teaching. The digits were written by hand by hundreds of people. The other datasets are simulated with fixed seeds, which lets us know the truth.


![Sixteen MNIST images with their labels. Each image is an array of 28 × 28 gray levels.](figures/ch01-digits.png)

An MNIST image is nothing more than that: an array of $28\times28=784$ numbers between 0 and 255. For a model from the previous volumes, these are 784 columns with no individual meaning (pixel (14, 9) says nothing on its own). That is the whole difficulty of computer vision.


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


![Three optimizers on the same network (MNIST, 10 epochs, same data and same initialization). Left, the training loss; right, the validation accuracy.](figures/ch01-optimizers.png)

On the same network, after 10 epochs, plain SGD reaches 88.4% validation accuracy, SGD with momentum 93.5% and Adam 91.9%. The lesson is not that "Adam is the best": SGD with momentum wins here, because **the learning rate was tuned for it** ($0.05$) and not for Adam ($0.001$, its usual value). The **learning rate** is the most influential setting of a training run: too small, we make no progress; too large, the loss oscillates or diverges. Adam is popular because it is **not very sensitive** to this setting, not because it is always better.

### 1.1.8 Regularization: keeping the network from learning by heart

A network has so many parameters that it can **memorize** a training set: the training error drops to zero, while the error on new data stays high (this is the overfitting of Volume III, section 1.3). Four ways to limit it:

- **Weight decay**: we penalize the size of the weights, as Ridge regression does (Volume II, section 1.5), to get smoother functions.
- **Dropout**: at each step, we **switch off at random** a fraction $p$ of the neurons. The network can no longer rely on one particular neuron: it has to spread the information. At prediction time, we switch them all back on (with a scaling that preserves the expected value, see exercise 1.5 of the workbook).
- **Early stopping**: we track the validation error and keep the weights of the best epoch (the same principle as early stopping in boosting, Volume III, section 2.4.5).
- **Batch normalization**: we center and scale the activations of each batch; this stabilizes training and regularizes slightly.

To **see** overfitting, we need little data. Let us train a wide network (512-512) on only 1,000 images, and compare the four variants, **over three seeds** so as not to mistake chance for a real effect.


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


## 1.2 Convolutional networks

> 💡 **Intuition.** To recognize a "7", you should not look at the 784 pixels one by one: you should spot **a horizontal stroke at the top, then a slanted stroke**, wherever they are in the image. A convolutional network encodes exactly this idea: it slides a **small detector** (a filter of $3\times3$ pixels) over the image and records **where** it fires. The same detector is used everywhere, which cuts the number of parameters spectacularly.

### 1.2.1 Why a dense network is a poor fit for images

The network of section 1.1 treats the image as a list of 784 numbers. Two flaws follow.

- **Too many parameters.** A single dense layer of 128 neurons on a $28\times28$ image has $100{,}480$ of them. On a photograph of $1{,}000\times1{,}000$ pixels, that would be **more than 128 million** weights for the first layer alone.
- **No notion of neighborhood.** For a dense network, shuffling the 784 pixels at random (with the same permutation for every image) changes nothing in what it can learn: it does not know that two neighboring pixels look alike. Moreover, a digit **shifted** by two pixels becomes, for the network, an entirely different image.

Yet an image has two obvious properties: what matters is **local** (an edge is made of neighboring pixels) and **repeated** (an edge can appear anywhere).

### 1.2.2 Convolution, entirely by hand

A **convolution** (actually a *cross-correlation*, but everyone says convolution) slides a **filter** $K$ of size $k\times k$ over the image. At each position, we multiply the filter and the area it covers term by term, then we add everything up.

Let us take a $5\times5$ image with a **vertical edge** (dark on the left, light on the right), and a filter that responds to "dark → light" transitions:

$$\text{image}=\begin{pmatrix}0&0&1&1&1\\0&0&1&1&1\\0&0&1&1&1\\0&0&1&1&1\\0&0&1&1&1\end{pmatrix},\qquad K=\begin{pmatrix}-1&0&1\\-1&0&1\\-1&0&1\end{pmatrix}.$$

At the top left, the filter covers columns 1 to 3 of the image, that is, the values $(0,0,1)$ on each row:
$$(-1\times0+0\times0+1\times1)\times3\ \text{rows}=3.$$
One position to the right (columns 2 to 4, values $(0,1,1)$) gives $(0+0+1)\times3=3$; one more to the right (columns 3 to 5, values $(1,1,1)$), $(-1+0+1)\times3=0$. Repeating this over the three rows of positions, we get a $3\times3$ **feature map**:

$$\text{output}=\begin{pmatrix}3&3&0\\3&3&0\\3&3&0\end{pmatrix}.$$

The filter "lights up" (value 3) where the window contains the edge, and stays off (0) where the image is uniform. It has **detected a vertical edge**.


The size of the output comes from a formula worth knowing: for an input of width $n$, a filter of width $k$, a **padding** of $p$ pixels of zeros on each side and a **stride** $s$,

$$\text{output width}=\left\lfloor\frac{n+2p-k}{s}\right\rfloor+1.$$

In our example: $n=5,\ k=3$. Without padding ($p=0,s=1$): $\frac{5-3}{1}+1=3$. With $p=1$: $\frac{5+2-3}{1}+1=5$, the output keeps the size of the input (that is what padding is for). With a stride of 2: $\frac{5-3}{2}+1=2$ (calculations checked by PyTorch: widths of 5 and 2).

A filter is a **small pattern detector**; a convolutional network learns **several** of them per layer (8, 16, 64...), whose weights are learned by backpropagation exactly like those of a dense network. On their own, they discover detectors of edges, corners and textures.

### 1.2.3 Pooling: summarize, tolerate small shifts

After the convolution and the ReLU, we often shrink the map by **pooling**: we cut the map into $2\times2$ windows and keep only **the maximum** (*max pooling*) of each window. On a $4\times4$ map:

$$\begin{pmatrix}1&3&2&0\\4&2&1&1\\0&1&5&2\\2&0&3&6\end{pmatrix}\ \longrightarrow\ \begin{pmatrix}\max(1,3,4,2)&\max(2,0,1,1)\\\max(0,1,2,0)&\max(5,2,3,6)\end{pmatrix}=\begin{pmatrix}4&2\\2&6\end{pmatrix}.$$

The map is four times smaller, and the value we keep answers "did the detector fire *somewhere* in this area?": a pattern shifted by one pixel often gives the same result. This is the first source of **tolerance to shifts**.

### 1.2.4 Parameter sharing and receptive field

Two ideas make convolutional networks efficient.

1. **Parameter sharing.** A $3\times3$ filter has only $9+1=10$ parameters (9 weights and a bias), whatever the size of the image: the **same** filter is applied at every position.
2. **The receptive field.** A neuron in the first layer sees an area of $3\times3$ pixels. A neuron in the second layer sees $3\times3$ neurons of the first, that is, an area of $5\times5$ pixels. Each additional layer of $3\times3$ filters widens the field by 2 pixels; a $2\times2$ pooling **doubles the distance between neighboring neurons**: the layers after it then widen the field twice as fast. By **stacking** layers, deep neurons see large areas: the first layers detect edges, the next ones shapes, the last ones objects.

### 1.2.5 A small convolutional network, step by step

Let us build a tiny network for MNIST: a convolution with 8 $3\times3$ filters, a ReLU, a pooling; a convolution with 16 filters, a ReLU, a pooling; then a dense layer that produces the 10 scores.

```python
cnn = nn.Sequential(
    nn.Conv2d(1, 8, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(8, 16, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
    nn.Flatten(), nn.Linear(16 * 5 * 5, 10))
history_cnn = train_model(cnn, xt, yt, xv, yv, epochs=6, lr=3e-3)
x = xte[:1]
for layer in cnn:
    x = layer(x); print(f"{type(layer).__name__:10s} -> {tuple(x.shape)}")
```
<!--output-->
```text
Conv2d     -> (1, 8, 26, 26)
ReLU       -> (1, 8, 26, 26)
MaxPool2d  -> (1, 8, 13, 13)
Conv2d     -> (1, 16, 11, 11)
ReLU       -> (1, 16, 11, 11)
MaxPool2d  -> (1, 16, 5, 5)
Flatten    -> (1, 400)
Linear     -> (1, 10)
```

Keeping track of **shapes** (*shape bookkeeping*) is the first debugging tool for a network: at each layer, we check that what comes out is what we expected. Here, $28\to26$ ($3\times3$ filter without padding: $28-3+1$), then $26\to13$ (pooling), $13\to11$, $11\to5$ (pooling, rounded down), and finally $16\times5\times5=400$ flattened values.

The number of parameters can be counted by hand: the first convolution has $8\times(1\times3\times3+1)=80$ parameters, the second $16\times(8\times3\times3+1)=1{,}168$, the dense layer $400\times10+10=4{,}010$: **5,258** in all. Compare that with the **109,386** of the dense network of section 1.1.


![The 8 filters of the first layer (red: positive weights, blue: negative), and the feature maps they produce for a test digit. Each filter reacts to a different orientation or area.](figures/ch01-filters-maps.png)

After 6 epochs, this network of 5,258 parameters reaches **96.2%** test accuracy, against **94.5%** for the dense network of 109,386 parameters: **about 21 times fewer parameters for an equivalent or better result**. The filters in the figure are readable: some respond to slanted edges, others to dark or light areas.

### 1.2.6 Robustness to shifts and data augmentation

The real advantage of the convolutional network appears when the images **change a little**. Let us shift the test images horizontally by 0 to 4 pixels, without retraining, and measure the accuracy of the two networks.


![Accuracy of the two networks when the test images are shifted (without retraining). The accuracy of both collapses, but that of the dense network collapses faster.](figures/ch01-shifts.png)

Without any shift, the two networks are close (96.2% and 94.5%). With a shift of 3 pixels, the convolutional network keeps 72.2% accuracy, the dense network only 49.0%. Neither one is **invariant** to shifts (convolution is *equivariant*: shifting the input shifts the map, but pooling and the final dense layer restore only a partial invariance); the convolutional network is simply more tolerant.

The most common remedy is **data augmentation**: we manufacture extra training examples by applying to each image transformations that **do not change the label** (shifts, small rotations, flips if the subject allows it, changes in brightness). Here, we add to each image two copies shifted at random by $-3$ to $+3$ pixels. The convolutional network rises to **97.0%** on the test set (and 93.0% on the images shifted by 3 pixels); the dense network to 94.5% (89.8% when shifted).

> ⚠️ **Augmentation must respect the label.** Turning a "6" upside down makes it a "9"; shifting a digit by a few pixels does not change its meaning. Augmentation transformations are chosen with knowledge of the field, and apply only to the **training** set.

### 1.2.7 The great architectures

Convolutional networks have seen a succession of ever deeper architectures. **LeNet** (1998), for digit recognition, looks a lot like the network of this section. **AlexNet** (2012) won an image recognition competition by such a wide margin that it launched the current wave: more layers, ReLUs, dropout and graphics cards. **VGG** (2014) showed that stacking $3\times3$ filters is enough. **ResNet** (2015) introduced the **residual connections** that make it possible to train networks of more than a hundred layers (we will reuse it in 1.5). The names change; the principle is still that of this section: **local, shared, stacked filters**.

> ✅ **Key takeaways.**
> - A dense network ignores the neighborhood of pixels and has more than a hundred thousand weights; a **convolutional network** exploits the **local** and **repeated** nature of patterns.
> - A convolution slides a filter; the output size is $\lfloor(n+2p-k)/s\rfloor+1$; **pooling** summarizes and brings tolerance to small shifts.
> - **Parameter sharing** drastically reduces their number; stacking layers widens the **receptive field**.
> - Keeping track of the **shapes** at each layer is the first debugging tool.
> - **Data augmentation** (transformations that preserve the label) improves generalization; it applies to the training set only.

> 📒 **Practice.** Workbook, chapter 1: applications 1.4 and 1.5, exercises 1.6 and 1.7.


## 1.3 Recurrent networks and LSTMs

> 💡 **Intuition.** To predict tomorrow's sales, we do not look at a single figure: we read **the sequence** of the previous days (the rhythm of the week, the trend, the last promotion). A recurrent network reads this sequence **one element at a time**, keeping in a **state vector** (its "memory") a summary of what it has already read. At each step, it combines the new input and the old memory to produce the new memory.

### 1.3.1 The simple recurrent network and backpropagation through time

A **recurrent network** (*RNN*) applies **the same transformation** at every time step $t$:

$$h_t=\tanh\!\big(W_x\,x_t+W_h\,h_{t-1}+b\big).$$

The state $h_t$ depends on the input $x_t$ and on the previous state $h_{t-1}$, itself a function of $x_{t-1}$ and $h_{t-2}$, and so on: the network has a **memory** of the whole sequence. The same weights $W_x$, $W_h$ are used at every step, just as the filter of a convolution is used at every position of the image.

We **unroll** the network in time: it becomes a very deep network (one layer per time step) whose layers all share their weights. The backpropagation of section 1.1 applies to it as is; we call it **backpropagation through time** (BPTT). The gradient of the state at time $T$ with respect to an old state $h_t$ is a **product** of $T-t$ factors:

$$\frac{\partial h_T}{\partial h_t}=\prod_{s=t+1}^{T}\operatorname{diag}\!\big(1-h_s^2\big)\,W_h.$$

This is exactly the situation of the vanishing gradients of section 1.1.6, but with the **same** factor $W_h$ repeated: if its eigenvalues are smaller than 1, the product collapses toward zero; if they are larger, it can explode.

### 1.3.2 Measuring how the gradient vanishes over time

Let us measure it. We build an RNN and feed it a sequence of 60 steps; we compute the influence of **each input** $x_t$ on the last output (the size of the gradient of the last output with respect to $x_t$), then we take the geometric mean over 10 random initializations.


![Influence of an input on the last output, by age (logarithmic scale). The simple RNN "forgets" within a few dozen steps; the LSTM whose forget-gate bias is initialized to 1 keeps the trace much better.](figures/ch01-gradient-time.png)

Let us read the figure. For the simple RNN, the influence of an input 10 steps old is already $3.9\times10^{-4}$, and $1.3\times10^{-17}$ at 59 steps: beyond about twenty steps, the network is **blind** to the past. The LSTM is not magic either: with the default initialization, it decays almost as fast ($5.9\times10^{-14}$ at 59 steps). Its strength comes from its **design** (next section) combined with a good initialization: with a forget-gate bias equal to 1, the influence at 59 steps is $8.2\times10^{-7}$, about **$6.3\times10^{10}$ times** that of the RNN.

### 1.3.3 The LSTM: a memory protected by gates

The **LSTM** (*long short-term memory*, Hochreiter and Schmidhuber, 1997) separates two things: a **memory cell** $c_t$, which travels from one step to the next almost untransformed, and an **output state** $h_t$. Three **gates**, sigmoids that produce numbers between 0 and 1, decide what comes in, what stays and what goes out:

| Gate | Formula | Role |
|---|---|---|
| **Forget** $f_t$ | $\sigma(W_f[x_t,h_{t-1}]+b_f)$ | what fraction of the old memory to keep |
| **Input** $i_t$ | $\sigma(W_i[x_t,h_{t-1}]+b_i)$ | what fraction of the new candidate to write |
| **Candidate** $g_t$ | $\tanh(W_g[x_t,h_{t-1}]+b_g)$ | the new information proposed |
| **Output** $o_t$ | $\sigma(W_o[x_t,h_{t-1}]+b_o)$ | what part of the memory to expose |

$$c_t=f_t\odot c_{t-1}+i_t\odot g_t,\qquad h_t=o_t\odot\tanh(c_t).$$

The memory update is **additive** ($c_t=f_t c_{t-1}+\dots$): as long as the forget gate stays close to 1, the information (and the gradient) crosses many steps without being crushed. That is the whole secret.

**One step by hand.** Let us take an LSTM with **a single unit** (all the numbers are scalars), with the input $x_t=1$, the previous state $h_{t-1}=0.5$ and the previous memory $c_{t-1}=0.2$. The weights (input, state, bias) are $(0.5;\,0.3;\,0.1)$ for the input gate, $(0.4;\,0.2;\,0.5)$ for the forget gate, $(0.9;\,-0.4;\,0)$ for the candidate and $(0.7;\,0.6;\,-0.1)$ for the output gate.


| Step | Calculation | Value |
|---|---|---|
| Input $i$ | $\sigma(0.5\cdot1+0.3\cdot0.5+0.1)=\sigma(0.75)$ | 0.679 |
| Forget $f$ | $\sigma(0.4+0.1+0.5)=\sigma(1)$ | 0.731 |
| Candidate $g$ | $\tanh(0.9-0.2+0)=\tanh(0.7)$ | 0.604 |
| Output $o$ | $\sigma(0.7+0.3-0.1)=\sigma(0.9)$ | 0.711 |
| Memory $c_t$ | $f\cdot0.2+i\cdot g$ | 0.557 |
| State $h_t$ | $o\cdot\tanh(c_t)$ | 0.359 |

The calculation, redone with PyTorch's `LSTMCell` after imposing the same weights, gives the same memory and the same state (check: `True`). Notice the forget gate: at 0.73, it keeps almost three quarters of the previous memory.

> 💡 **The GRU.** The *gated recurrent unit* (Cho et al., 2014) is a lighter variant: it merges the cell and the state, and has only two gates (update and reset). It has fewer parameters than the LSTM and often gives comparable results; it is a good first try when data are scarce.

### 1.3.4 Forecasting the shop's daily sales

Back to something concrete. The file `daily_sales.csv` contains three years of the shop's daily sales (1,096 days, 2024 being a leap year), with an indicator of the day's **promotion**. Sales follow a weekly rhythm (Saturday is the strong day), a year-end peak, a slight trend and multiplicative noise. The task: **predict tomorrow's sales** knowing the previous days, tomorrow's calendar and its promotion.

**The split is by time**, as in Volume II (section 4.3.3): we train on 2023-2024 (703 usable days) and test on 2025 (365 days). Never split a time series at random: the future must not leak into training.

Before any network, we need **baselines**:

- the **seasonal naive** forecast: predict the value of the same day of the previous week;
- **boosting on lags**: a `LightGBM` that receives the last 14 days, those of 21 and 28 days ago, the day of the week, the month, the day of the year and the promotion (we left out the 364-day lag, which would have deprived boosting of half its training data);
- a theoretical limit that only a simulation allows: the **perfect forecast**, which knows the exact structure (rhythm, season, trend, promotion) and is wrong only by the irreducible noise.

The LSTM, for its part, receives a **window** of the last 28 days (sales in logarithms, standardized, and the promotion indicator) plus the calendar of the day to predict. Here is the model.

```python
class LSTMForecaster(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.lstm = nn.LSTM(2, hidden, batch_first=True)     # input: (sales, promo) per day
        self.head = nn.Sequential(nn.Linear(hidden + 10, 16), nn.ReLU(), nn.Linear(16, 1))
    def forward(self, window, calendar):
        outputs, _ = self.lstm(window)                       # (batch, 28, hidden)
        return self.head(torch.cat([outputs[:, -1], calendar], dim=1)).squeeze(1)
```

The state at the **last** position summarizes the window; it is concatenated with the calendar (promo, day of the week, season) and passed to a small dense layer. The training (40 epochs of Adam, three different seeds) is that of section 1.4.


![The first 70 days of 2025: actual sales and one-day-ahead forecasts. The seasonal naive copies the previous week, including a promotion peak that is no longer there (mid-February); the LSTM, which knows the day's promotion and the calendar, does not copy it.](figures/ch01-sales-forecasts.png)

The error is measured by the **mean absolute error** (MAE, in dollars per day; the average level of sales in 2025 is \$173):

| Method | MAE (\$/day) | Mean relative error |
|---|---|---|
| Seasonal naive (same day, previous week) | 27.86 | 16.2% |
| Boosting on lags | 21.76 | 12.2% |
| **LSTM** (mean of 3 seeds) | **20.50** (standard deviation 0.39) | 11.3% |
| Perfect forecast (limit of the simulation) | 17.55 | 10.1% |

The LSTM does better than both baselines: clearly better than the naive forecast, **far more modestly** better than boosting. We must stay careful in reading this, for three reasons.

1. **The gap to the limit.** The perfect forecast is still wrong by \$17.55 per day: that is pure noise, impossible to predict. The LSTM stays above this floor (paired gap of \$2.88, 95% interval from 1.73 to 4.15): it recovers a good part of the gap between the naive forecast and the limit, not all of it.
2. **The uncertainty.** The LSTM's seeds give MAEs from 20.15 to 20.93. A **bootstrap by 7-day blocks** (on the average of the three seeds' forecasts, with an MAE of \$20.43; we resample whole weeks to respect the autocorrelation) on the difference of the absolute errors, day by day, gives: boosting minus LSTM = \$1.32 per day, 95% interval from 0.34 to 2.50; naive minus LSTM = \$7.43, from 5.25 to 9.57. Both intervals **exclude zero**: the LSTM's advantage is visible over the test year, very clear against the naive forecast, but **thin** against boosting (the lower bound is close to zero). It does not guarantee that the same would hold in another year, nor against a better-tuned boosting model.
3. **The nature of the data.** The sales are **simulated** with a regular structure (stable weekly rhythm, clear yearly peak). On messier real data, the gap between a good boosting model on lags and an LSTM is often much thinner; and boosting is faster, simpler to tune and easier to explain.

> 💡 **The right reflex.** For a time series, **start with the seasonal naive forecast, then boosting on lags**. Adopt an LSTM only if, on a rigorous time-based split and several seeds, it beats these baselines **convincingly** and the extra cost (training, monitoring, explanation) is worth it. Section 1.6 returns to time series and to modern alternatives.

> ✅ **Key takeaways.**
> - An RNN reads a sequence while keeping a state; **backpropagation through time** unrolls the network and multiplies factors that make the gradient **vanish** (or explode).
> - The **LSTM** protects a memory cell with **gates** (forget, input, output) and an **additive** update; the GRU is a light version of it.
> - Initialization matters: a forget bias close to 1 extends the memory.
> - In forecasting, always compare with a **seasonal naive** forecast and with **boosting on lags**, with a split **by time**, several seeds, and a noise floor when it is known.

> 📒 **Practice.** Workbook, chapter 1: application 1.6, exercises 1.8 and 1.9.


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

```python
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


To **deploy** a model outside Python (production server, browser, mobile), we export it to a neutral format such as **ONNX**, which fast inference engines can read. Chapter 4 of this volume returns to this when it puts models into production.

> ✅ **Key takeaways.**
> - A framework provides **tensors, automatic differentiation, layers, optimizers** and tools for saving.
> - The PyTorch training loop comes down to four moves: `zero_grad`, loss, `backward`, `step`.
> - Fixing the **seeds** makes a training run reproducible on a processor; comparing models requires several seeds.
> - We save the `state_dict`, and reload it into the same architecture.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.10.


## 1.5 ➕ Going further: transfer learning, computer vision and OCR

> 🧭 Optional section. It shows how to reuse a network that is already trained, surveys the tasks of computer vision, then works through a concrete case: reading invoices.

### 1.5.1 Reusing a trained network: transfer

Training a deep convolutional network takes millions of images and days of computing. Fortunately, what it learns is largely **reusable**: the first layers detect edges and textures that are useful for almost any image. **Transfer learning** consists of taking a network **pretrained** on a large dataset (here **ResNet-18**, trained on ImageNet, a million images in 1,000 categories), removing its last layer (the one that produces ImageNet's 1,000 categories) and using what remains as a **feature extractor**: each image becomes a vector of 512 numbers, on which we train a simple model.

There are two variants. **Feature extraction** (the one we use here) freezes the whole network. **Fine-tuning** continues the training of all or some of the layers with a very small learning rate.

```python
import torchvision
resnet = torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1).eval()
resnet.fc = nn.Identity()                                   # remove the classification layer: 512 features remain
mean, std = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1), torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)

def features(x, batch=250):
    output = []
    with torch.no_grad():
        for i in range(0, len(x), batch):
            b = nn.functional.interpolate(x[i:i + batch], size=64, mode="bilinear").repeat(1, 3, 1, 1)   # 28×28 gray -> 64×64 color
            output.append(resnet((b - mean) / std))                                                     # same statistics as ImageNet
    return torch.cat(output).numpy()
```

MNIST images are $28\times28$ gray levels; ResNet expects large color images, normalized like ImageNet. So we enlarge the digits to $64\times64$ and repeat the gray channel three times.

> ⚠️ **An honest test.** ImageNet contains **no handwritten digits**: its features were learned on cats, cars and tools. The more the new task **resembles** the original one, the better transfer works. MNIST is therefore an unfavorable case, which makes it an instructive test: we compare three approaches, depending on the number of training images: a logistic regression on the pixels, a small convolutional network trained **from scratch** (the one of section 1.2) and a logistic regression on the **ResNet features**.


![Accuracy on 1,000 test images by number of training images, for three approaches.](figures/ch01-transfer.png)

| Training images | Logistic regression (pixels) | Small CNN from scratch | Frozen ResNet-18 + regression |
|---|---|---|---|
| 50 | 65.2% | 69.3% | 63.6% |
| 200 | 80.0% | 84.0% | 82.3% |
| 1,000 | 86.8% | 91.9% | 91.3% |
| 2,000 | 87.2% | 94.3% | 92.5% |

Three observations, to be read with the caution due to a single set of 1,000 test images (the standard error of an accuracy is about 1 point here, a little more when the accuracy is low):

1. **With very few images (50), no approach is good**, and the ImageNet features are no better than the raw pixels (63.6% against 65.2%).
2. **With more images, the frozen ResNet pulls ahead of the regression on the pixels**: from 82.3% against 80.0% at 200 images (a gap still barely larger than the uncertainty) to 91.3% against 86.8% at 1,000 images. Its 512 features (edges, curves) are more informative than isolated pixels, **even though it has never seen a digit**.
3. **On this problem, the small CNN trained from scratch does as well, or even better** (94.3% against 92.5% at 2,000 images). Transfer is not an automatic gain: on a simple task far from ImageNet, a small, well-suited network is enough.

Transfer is valuable above all when the task **resembles** the original data (photos of products, plants, documents), when the images are **few** and when you cannot train a large network. In that case it is often the best first approach, before considering fine-tuning. Extracting the features of these 3,000 images takes a few seconds on an ordinary processor.

### 1.5.2 The tasks of computer vision

Image classification is only one task among others. Each has its architectures and its error measure.

| Task | Question | Example models | Usual measure |
|---|---|---|---|
| **Classification** | "What does the image contain?" | ResNet, EfficientNet, Vision Transformer | accuracy, AUC |
| **Detection** | "Which objects, and where?" (boxes) | YOLO, Faster R-CNN | $\mathrm{IoU}$, mean average precision (mAP) |
| **Segmentation** | "Which pixels belong to what?" | U-Net, Mask R-CNN | mean $\mathrm{IoU}$ per class |
| **Text recognition (OCR)** | "Which characters are written?" | Tesseract, document-reading models | character error rate |
| **Generation** | "Produce an image" | diffusion models | human evaluation, distribution metrics |

The $\mathrm{IoU}$ measure (*intersection over union*) compares a predicted box $P$ with the true box $T$: $\mathrm{IoU}=\dfrac{\text{area}(P\cap T)}{\text{area}(P\cup T)}$; it is 1 for a perfect box and 0 for two disjoint boxes; a detection is often counted as correct from 0.5 up. Two $10\times10$ boxes shifted by 5 pixels overlap on $5\times10=50$, their union is $100+100-50=150$: $\mathrm{IoU}=1/3$, a **missed** detection despite a position that looks close.

**Vision Transformers** (2020), which cut the image into small squares treated like the words of a sentence, now rival convolutional networks on large datasets; the attention mechanism they use is presented in chapter 2.

### 1.5.3 A concrete case: reading invoices (OCR)

The shop receives invoices from its suppliers as images, and would like to extract the text. **OCR** (*optical character recognition*) turns an image of text into text. We use **Tesseract**, an open-source engine, through the `pytesseract` library, on invoices **made** with the Pillow drawing library (black text on a white background, five lines: number, date, customer, item, total). Making the images ourselves gives us the **truth** (the exact text), so we can measure the error.


```python
import pytesseract
text = pytesseract.image_to_string(image, lang="eng")       # image: a PIL object; the result is a character string
```

**Measuring the quality of the reading.** We compare the text read with the true text using the **Levenshtein edit distance**: the smallest number of character insertions, deletions and substitutions needed to go from one text to the other. Divided by the length of the true text, it gives the **character error rate** (CER): 0 for a perfect reading, 0.10 if about one character in ten is wrong.

```python
def levenshtein(a, b):
    row = list(range(len(b) + 1))                                # distances from "" to each prefix of b
    for i, ca in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (ca != cb))
    return row[-1]

cer = lambda read, truth: levenshtein(read, truth) / len(truth)
print(levenshtein("INVOICE", "INVOICF"), "error in 7 characters ->", round(cer("INVOICF", "INVOICE"), 3))
```
<!--output-->
```text
1 error in 7 characters -> 0.143
```

Here is an example of a reading, on a clean invoice (we ignore the empty lines that the engine inserts between blocks of text, and show only the lines that differ from the true text):


```text
read : Item C8 x3 $67.52
truth: Item C8 x3   $67.52
```

On this invoice, the edit distance is 2 for 90 true characters: a CER of **0.022**. Every letter and every digit is right; the only errors are two lost spaces, because the engine reduces the three spaces in front of the amount to one. Our function gives the same distances as the `rapidfuzz` library on the four control pairs (check: `True`).

**Preprocessing: help or pitfall?** Common sense says that we should **clean** the image before reading it. Here is the classic preprocessing: a median filter (which erases isolated noise), a **binarization** (each pixel becomes black or white according to a threshold) and a ×2 enlargement.

```python
def preprocess(image):
    smoothed = image.filter(ImageFilter.MedianFilter(3))                     # erases isolated noise
    gray = np.array(smoothed)
    black_white = ((gray > gray.mean() * 0.8) * 255).astype(np.uint8)        # binarization by threshold
    return Image.fromarray(black_white).resize((image.width * 2, image.height * 2))
```

We test it on 8 invoices, in five conditions: clean image, with noise, tilted by 4°, at low resolution (shrunk then enlarged) and blurred.


![Top: the same invoice, clean, tilted and blurred. Bottom: Tesseract's mean character error rate on 8 invoices, with and without preprocessing.](figures/ch01-ocr.png)

| Condition | CER, raw image | CER, after preprocessing | Invoices improved (out of 8) |
|---|---|---|---|
| Clean | 0.024 | 0.033 | 0 |
| Noise | 0.033 | 0.068 | 1 |
| Tilted by 4° | 0.025 | 0.044 | 0 |
| Low resolution | 0.151 | 0.256 | 0 |
| Blurred | 0.336 | 0.335 | 1 |

The lesson is counterintuitive: **preprocessing is not a universal recipe**. Here it does not lower the error clearly in any condition, and it **degrades** the reading markedly at low resolution (0.151 → 0.256): binarization by threshold destroys the gray levels that the engine needed to guess the damaged characters. On the blurred images, the tie between the two averages is misleading: the engine read nothing at all on one raw invoice (a CER of 1), and preprocessing rescued it; on the other seven, preprocessing did harm (0.241 → 0.336). With only 8 invoices, fine differences are fragile; what is solid is the **direction** of the large ones (blur and low resolution cost far more than moderate noise or tilt).

> 💡 **The right reflex in OCR.** (1) Measure the CER on **representative documents** before and after each step; (2) first fix the **quality of the capture** (resolution, lighting, framing) rather than repairing afterward; (3) add **business checks** (a total must be the sum of its lines; a date must exist); (4) keep a human for the doubtful cases. The most costly reading errors (a `0` read as `O` in an amount) are not the ones that the CER penalizes most.

> ✅ **Key takeaways.**
> - **Transfer** reuses a pretrained network as a (frozen) feature extractor or **fine-tunes** it; it is valuable when data are few **and** close to the original task.
> - It is not a free lunch: on a simple, distant task (here, digits), a small network trained from scratch can do just as well.
> - The tasks of computer vision (classification, detection, segmentation, OCR) each have their models and their measures (accuracy, $\mathrm{IoU}$, CER).
> - OCR is measured by the **CER** (Levenshtein distance); preprocessing must be **tested**, because it can degrade the reading.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercise 1.11.


## 1.6 ➕ Going further: deep learning for tabular data and time series

> 🧭 Optional section. It answers a question you will ask yourself: "if deep learning is so powerful, why keep boosting for my tables?"

### 1.6.1 Why tables are difficult ground for networks

Images, sounds and texts have a **structure** that networks exploit: the neighborhood of pixels, the order of words. A table of customers has none: the "age" column is not a neighbor of the "city" column, the columns are of different kinds (amounts, counts, categories), often **skewed** (a few customers spend enormously) and with missing values. Decision trees cope with this naturally (Volume III, section 2.4.6): a threshold on a skewed feature does not depend on its scale, a category is split into groups. A network requires every column to be **prepared** (standardized, imputed, encoded), and it is sensitive to useless features.

This does not mean that a network is unusable: we know how to give it **embeddings** for the categorical features.

### 1.6.2 Embeddings for categories

Encoding a city with 0/1 columns (*one-hot*) creates as many columns as there are cities. An **embedding** associates with each category a **small vector of learned numbers** (4 values, for example), exactly like the weights of a layer: two cities with similar behavior end up with similar vectors. This is the idea which, applied to words, will be at the heart of chapter 2.

The model below combines one embedding per categorical column with the standardized numerical features, then two dense hidden layers:

```python
class TabularNet(nn.Module):
    def __init__(self, n_categories, n_num):
        super().__init__()
        self.embed = nn.ModuleList([nn.Embedding(n, min(8, n)) for n in n_categories])   # one vector per category
        n_in = sum(min(8, n) for n in n_categories) + n_num
        self.dense = nn.Sequential(nn.Linear(n_in, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
    def forward(self, x_num, x_cat):
        vectors = [e(x_cat[:, i]) for i, e in enumerate(self.embed)]
        return self.dense(torch.cat(vectors + [x_num], dim=1)).squeeze(1)        # churn score (logit)
```

### 1.6.3 The match: logistic regression, network, boosting

We go back to the `customers_ml.csv` dataset of Volume III: predicting the **90-day churn** of 12,000 customers. Three columns are **left out**: `orders_after_target` and `spend_6m` contain the future (a target leak: Volume III, section 1.1.6), and `true_segment` is the hidden truth of the simulation. Missing values are replaced by the median of the **training set** (with a "missing" indicator), the numerical features are standardized, and the four categorical features receive an embedding (or, for logistic regression, a 0/1 encoding).

The comparison uses **5-fold cross-validation repeated twice** (10 evaluations, same folds for the three models) and the **AUC**, the measure of Volume III (section 5.1.4). The boosting model is scikit-learn's `HistGradientBoosting`, with its default settings: we are comparing a **reasonable** network with an **untuned** boosting model, not a network with the best of its competitors.


| Model | Mean AUC (10 evaluations) | Standard deviation between evaluations |
|---|---|---|
| Logistic regression | 0.8627 | 0.0119 |
| Network with embeddings | 0.8694 | 0.0095 |
| Boosting (`HistGradientBoosting`, default settings) | 0.8959 | 0.0083 |

The comparison is **paired**: the three models see the same folds, and we compare their gaps fold by fold. Since the training sets of cross-validation overlap, the ordinary $t$ test would be too optimistic; we use the Nadeau and Bengio correction (Volume III, section 1.4.2), in its approximate form for repeated cross-validation (ratio of test to training sizes equal to $1/4$).

| AUC gap | Mean gap | $p$ (corrected $t$ test) |
|---|---|---|
| Boosting − network | 0.0265 | $2.0\times10^{-5}$ |
| Boosting − logistic regression | 0.0332 | $1.5\times10^{-5}$ |
| Network − logistic regression | 0.0067 | 0.10 |

Boosting does better than the network in 10 out of 10 evaluations, and the AUC gap (0.027) is far larger than what the randomness of the folds explains. On the other hand, the network does not clearly stand out from logistic regression ($p\approx0.10$): the embedding and the two hidden layers add almost nothing on these data. This is no accident of the example: on medium-sized tables, with heterogeneous features and a structure made mostly of thresholds and simple interactions, **boosted trees remain, in practice, hard to beat**, and they train faster and are easier to tune. The result depends on the dataset: on huge datasets, with many high-cardinality categories, or when the network must be trained **jointly** with text or images, it becomes competitive.

> 💡 **The practical rule.** For a table: logistic regression, then boosting. Add a network only (a) if boosting has reached its limit and you have large volumes, (b) if you combine the table with other types of data (text, images), or (c) if a specific architecture justifies it. And in all cases, **compare with the same rigor** as here.

### 1.6.4 Time series: beyond the LSTM

We saw in 1.3 an LSTM forecasting sales. The field is wider, and the message stays the same: **classical methods are serious opponents** (Volume II, chapter 4).

- There are networks **designed for forecasting**: N-BEATS (2019), **temporal convolutional** networks, the *Temporal Fusion Transformer*, PatchTST (2023). They shine above all when we forecast **many series at once** (thousands of products), as the model shares what it learns between series.
- **Foundation models** for time series, pretrained on very large collections (for example Chronos and TimesFM, 2024), forecast a series **without training** on your data. Their real value depends on the data and has to be measured.
- Several comparative studies have shown that simple linear models on the window of lags match or exceed *transformer*-type architectures on benchmark datasets: complexity does not always buy accuracy.

In all cases, the evaluation procedure is that of Volume II (section 4.3.3: split by time; section 4.3.4: simple baselines), plus a rolling-origin validation when the series is long enough (section 4.3.6). **No result in this subsection is run**: these are landmarks, not measurements made by the book.

> ✅ **Key takeaways.**
> - On **tables**, logistic regression and **boosting** remain the references; a network with **embeddings** can match them, rarely surpass them, on medium-sized data.
> - The comparison is made **on paired folds**, with the **corrected** $t$ test of Nadeau and Bengio.
> - An **embedding** is a vector of numbers learned for each value of a categorical feature.
> - For time series, start with the classical baselines; deep learning is justified above all for **many series** or **multimodal data**.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercise 1.12.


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
