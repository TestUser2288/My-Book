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

```python hide
import torch.nn.functional as Fn
img = torch.tensor([[0, 0, 1, 1, 1]] * 5, dtype=torch.float32).reshape(1, 1, 5, 5)
K = torch.tensor([[-1, 0, 1]] * 3, dtype=torch.float32).reshape(1, 1, 3, 3)
conv_output = Fn.conv2d(img, K)
NUM("conv_ok", bool(torch.equal(conv_output[0, 0], torch.tensor([[3.0, 3, 0]] * 3))))
# pooling by hand: 4x4 map, 2x2 windows
fmap = torch.tensor([[1, 3, 2, 0], [4, 2, 1, 1], [0, 1, 5, 2], [2, 0, 3, 6]], dtype=torch.float32).reshape(1, 1, 4, 4)
pool = Fn.max_pool2d(fmap, 2)
NUM("pool_ok", bool(torch.equal(pool[0, 0], torch.tensor([[4.0, 2], [2, 6]]))))
# output size and padding
NUM("size_pad", Fn.conv2d(img, K, padding=1).shape[-1]); NUM("size_stride2", Fn.conv2d(img, K, stride=2).shape[-1])
```
<!--output-->
```text
NUM conv_ok True
NUM pool_ok True
NUM size_pad 5
NUM size_stride2 2
```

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

```python hide
NUM("cnn_params", n_parameters(cnn)); NUM("ratio_params", n_parameters(model) / n_parameters(cnn)); NUM("cnn_test", accuracy(cnn, xte, yte)); NUM("cnn_val_last", history_cnn["acc_val"][-1])
mlp_img = nn.Sequential(nn.Flatten(), *model)                  # the dense network of 1.1, applied to images (N, 1, 28, 28)
NUM("mlp_test_img", accuracy(mlp_img, xte, yte))
# --- figure: learned filters and feature maps
filters = cnn[0].weight.detach()[:, 0]
fmaps = torch.relu(cnn[0](xte[3:4])).detach()[0]
fig, axs = plt.subplots(3, 8, figsize=(10.4, 4.3))
for k in range(8):
    axs[0, k].imshow(filters[k], cmap="RdBu_r", vmin=-filters.abs().max(), vmax=filters.abs().max()); axs[0, k].axis("off")
    axs[1, k].imshow(fmaps[k], cmap="gray_r"); axs[1, k].axis("off")
    axs[2, k].axis("off")
axs[0, 0].set_title("8 learned 3×3 filters", loc="left", fontsize=9, color=INK2); axs[1, 0].set_title("their maps for the digit below (after ReLU)", loc="left", fontsize=9, color=INK2)
axs[2, 3].imshow(xte[3, 0], cmap="gray_r"); axs[2, 3].set_title(f"input: a {int(yte[3])}", fontsize=9, color=INK2)
style.save(fig, "ch01-filters-maps.png")
```
<!--output-->
```text
NUM cnn_params 5258
NUM ratio_params 20.803727653100037
NUM cnn_test 0.962
NUM cnn_val_last 0.9605
NUM mlp_test_img 0.9445
figure: ch01-filters-maps.png
```

![The 8 filters of the first layer (red: positive weights, blue: negative), and the feature maps they produce for a test digit. Each filter reacts to a different orientation or area.](figures/ch01-filters-maps.png)

After 6 epochs, this network of 5,258 parameters reaches **96.2%** test accuracy, against **94.5%** for the dense network of 109,386 parameters: **about 21 times fewer parameters for an equivalent or better result**. The filters in the figure are readable: some respond to slanted edges, others to dark or light areas.

### 1.2.6 Robustness to shifts and data augmentation

The real advantage of the convolutional network appears when the images **change a little**. Let us shift the test images horizontally by 0 to 4 pixels, without retraining, and measure the accuracy of the two networks.

```python hide
def shift(x, dx): return torch.roll(x, shifts=dx, dims=3)
dec = {dx: (accuracy(cnn, shift(xte, dx), yte), accuracy(mlp_img, shift(xte, dx), yte)) for dx in range(5)}
for dx, (a, b) in dec.items(): NUM(f"shift{dx}_cnn", a); NUM(f"shift{dx}_mlp", b)
fig, ax = plt.subplots(figsize=(6.4, 3.5))
ax.plot(list(dec), [v[0] for v in dec.values()], marker="o", color=BLUE, lw=2, label="convolutional network"); ax.plot(list(dec), [v[1] for v in dec.values()], marker="o", color=ORANGE, lw=2, label="dense network")
ax.set_xlabel("horizontal shift of the test images (pixels)"); ax.set_ylabel("accuracy"); ax.legend(frameon=False); ax.set_xticks(range(5))
style.save(fig, "ch01-shifts.png")
# augmentation: each training image is duplicated with two random shifts in [-3, 3] pixels (vertical and horizontal)
def augment(x, seed_):
    g = torch.Generator().manual_seed(seed_); output = x.clone()
    for i in range(len(x)):
        d = torch.randint(-3, 4, (2,), generator=g); output[i] = torch.roll(x[i], shifts=(int(d[0]), int(d[1])), dims=(1, 2))
    return output
xa = torch.cat([xt, augment(xt, 1), augment(xt, 2)]); ya = torch.cat([yt, yt, yt])
set_seed(0); cnn_a = nn.Sequential(nn.Conv2d(1, 8, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(400, 10)); train_model(cnn_a, xa, ya, xv, yv, epochs=6, lr=3e-3)
set_seed(0); mlp_a = nn.Sequential(nn.Flatten(), nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 10)); train_model(mlp_a, xa, ya, xv, yv, epochs=15, lr=3e-3)
NUM("aug_cnn", accuracy(cnn_a, xte, yte)); NUM("aug_mlp", accuracy(mlp_a, xte, yte)); NUM("aug_cnn_shift3", accuracy(cnn_a, shift(xte, 3), yte)); NUM("aug_mlp_shift3", accuracy(mlp_a, shift(xte, 3), yte))
```
<!--output-->
```text
NUM shift0_cnn 0.962
NUM shift0_mlp 0.9445
NUM shift1_cnn 0.9545
NUM shift1_mlp 0.918
NUM shift2_cnn 0.903
NUM shift2_mlp 0.722
NUM shift3_cnn 0.722
NUM shift3_mlp 0.4905
NUM shift4_cnn 0.504
NUM shift4_mlp 0.313
figure: ch01-shifts.png
NUM aug_cnn 0.97
NUM aug_mlp 0.9455
NUM aug_cnn_shift3 0.93
NUM aug_mlp_shift3 0.8985
```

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
