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

```python hide
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
t0 = time.time()
F_te = features(xte[:1000]); F_tr = features(xi[:2000])
sizes = [50, 200, 1000, 2000]; curve = {"pixels": [], "scratch": [], "ResNet": []}
for n in sizes:
    pix = LogisticRegression(max_iter=500).fit(xi[:n].reshape(n, -1).numpy(), yi[:n].numpy()).score(xte[:1000].reshape(1000, -1).numpy(), yte[:1000].numpy())
    sc = StandardScaler().fit(F_tr[:n])
    tl = LogisticRegression(max_iter=1000, C=0.1).fit(sc.transform(F_tr[:n]), yi[:n].numpy()).score(sc.transform(F_te), yte[:1000].numpy())
    set_seed(0); cn = nn.Sequential(nn.Conv2d(1, 8, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(400, 10))
    train_model(cn, xi[:n], yi[:n], xte[1000:1500], yte[1000:1500], epochs=40, lr=3e-3); scr = accuracy(cn, xte[:1000], yte[:1000])
    for key, v in zip(["pixels", "scratch", "ResNet"], [pix, scr, tl]): curve[key].append(v)
    NUM(f"tl_pix_{n}", pix); NUM(f"tl_scratch_{n}", scr); NUM(f"tl_res_{n}", tl)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for (name, v), col, lab in zip(curve.items(), [MUTED, BLUE, ORANGE], ["logistic regression on the pixels", "small CNN trained from scratch", "frozen ResNet-18 + logistic regression"]):
    ax.plot(sizes, v, marker="o", color=col, lw=2, label=lab)
ax.set_xscale("log"); ax.set_xticks(sizes); ax.set_xticklabels([f"{n:,}" for n in sizes]); ax.set_xlabel("training images"); ax.set_ylabel("accuracy (1,000 test images)"); ax.legend(frameon=False, fontsize=8)
style.save(fig, "ch01-transfer.png")
```
<!--output-->
```text
NUM tl_pix_50 0.652
NUM tl_scratch_50 0.693
NUM tl_res_50 0.636
NUM tl_pix_200 0.8
NUM tl_scratch_200 0.84
NUM tl_res_200 0.823
NUM tl_pix_1000 0.868
NUM tl_scratch_1000 0.919
NUM tl_res_1000 0.913
NUM tl_pix_2000 0.872
NUM tl_scratch_2000 0.943
NUM tl_res_2000 0.925
figure: ch01-transfer.png
```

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

```python hide
from PIL import Image, ImageDraw, ImageFont, ImageFilter
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
rng_ocr = np.random.default_rng(0)
def invoice(i):
    day, month = int(rng_ocr.integers(1, 28)), int(rng_ocr.integers(1, 13))
    lines = [f"INVOICE No. 2025-{i:04d}", f"Date: {month:02d}/{day:02d}/2025", f"Customer: City {chr(65 + int(rng_ocr.integers(0, 8)))}",
             f"Item {rng_ocr.choice(['A', 'B', 'C', 'D'])}{int(rng_ocr.integers(1, 9))} x{int(rng_ocr.integers(1, 4))}   ${rng_ocr.uniform(5, 120):.2f}", f"TOTAL: ${rng_ocr.uniform(20, 400):.2f}"]
    im = Image.new("L", (620, 200), 255); dr = ImageDraw.Draw(im)
    for k, l in enumerate(lines): dr.text((15, 10 + 36 * k), l, font=font, fill=0)
    return im, "\n".join(lines)
def degrade(im, mode):
    if mode == "clean": return im
    if mode == "noise": return Image.fromarray(np.clip(np.array(im).astype(float) + rng_ocr.normal(0, 45, (200, 620)), 0, 255).astype(np.uint8))
    if mode == "rotation": return im.rotate(4, fillcolor=255)
    if mode == "low resolution": return im.resize((155, 50)).resize((620, 200))
    if mode == "blur": return im.filter(ImageFilter.GaussianBlur(2.2))
import pytesseract
image = invoice(1)[0]
def read_invoice(im):                                    # remove the empty lines that the engine inserts between blocks
    return "\n".join(l.strip() for l in pytesseract.image_to_string(im, lang="eng").splitlines() if l.strip())
```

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

```python hide
from rapidfuzz.distance import Levenshtein
pairs = [("kitten", "sitting"), ("TOTAL DUE", "TOTAL  DUE"), ("", "abc"), ("2025", "2O25")]
NUM("lev_ok", all(levenshtein(a, b) == Levenshtein.distance(a, b) for a, b in pairs))
invoice_demo, truth_demo = invoice(1)
read_demo = read_invoice(invoice_demo)
NUM("cer_demo", cer(read_demo, truth_demo)); NUM("lev_demo", levenshtein(read_demo, truth_demo)); NUM("length_demo", len(truth_demo))
```
<!--output-->
```text
NUM lev_ok True
NUM cer_demo 0.022222222222222223
NUM lev_demo 2
NUM length_demo 90
```

```python hide-code
for read_l, truth_l in zip(read_demo.split("\n"), truth_demo.split("\n")):
    if read_l != truth_l: print(f"read : {read_l}\ntruth: {truth_l}")
```
<!--output-->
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

```python hide
data_f = [invoice(i) for i in range(1, 9)]
modes = ["clean", "noise", "rotation", "low resolution", "blur"]; keys = ["clean", "noise", "rotation", "low", "blur"]
t0 = time.time(); ocr = {}
for mode, key in zip(modes, keys):
    raw, pre = [], []
    for im, truth in data_f:
        d_ = degrade(im, mode)
        raw.append(cer(read_invoice(d_), truth)); pre.append(cer(read_invoice(preprocess(d_)), truth))
    ocr[mode] = (np.mean(raw), np.mean(pre), int(np.sum(np.array(pre) < np.array(raw))))
    NUM(f"ocr_{key}_raw", ocr[mode][0]); NUM(f"ocr_{key}_pre", ocr[mode][1]); NUM(f"ocr_{key}_better", ocr[mode][2])
    if mode == "blur": NUM("ocr_blur_unread", int(np.sum(np.array(raw) == 1))); NUM("ocr_blur_raw_others", np.mean([c for c in raw if c < 1])); NUM("ocr_blur_pre_others", np.mean([p for c, p in zip(raw, pre) if c < 1]))
fig = plt.figure(figsize=(9.2, 4.6)); gs = fig.add_gridspec(2, 3, height_ratios=[0.75, 1.25], hspace=0.12)
for k, (mode, t) in enumerate([("clean", "clean"), ("rotation", "tilted by 4°"), ("blur", "blurred")]):
    ax = fig.add_subplot(gs[0, k]); ax.imshow(degrade(data_f[0][0], mode), cmap="gray", vmin=0, vmax=255); ax.set_title(t, fontsize=9, color=INK2); ax.axis("off")
ax = fig.add_subplot(gs[1, :]); x_ = np.arange(5)
ax.bar(x_ - 0.19, [ocr[m][0] for m in modes], 0.38, color=BLUE, label="raw image"); ax.bar(x_ + 0.19, [ocr[m][1] for m in modes], 0.38, color=ORANGE, label="after preprocessing")
ax.set_xticks(x_); ax.set_xticklabels(modes); ax.set_ylabel("mean CER"); ax.legend(frameon=False)
style.save(fig, "ch01-ocr.png")
```
<!--output-->
```text
NUM ocr_clean_raw 0.02361179706685325
NUM ocr_clean_pre 0.03334962478220905
NUM ocr_clean_better 0
NUM ocr_noise_raw 0.03333401928907547
NUM ocr_noise_pre 0.06801182587699442
NUM ocr_noise_better 1
NUM ocr_rotation_raw 0.025000685955742136
NUM ocr_rotation_pre 0.04444547337805765
NUM ocr_rotation_better 0
NUM ocr_low_raw 0.1514401640806135
NUM ocr_low_pre 0.25557939251759476
NUM ocr_low_better 0
NUM ocr_blur_raw 0.33576007326007323
NUM ocr_blur_pre 0.3347779561262707
NUM ocr_blur_better 1
NUM ocr_blur_unread 1
NUM ocr_blur_raw_others 0.24086865515436945
NUM ocr_blur_pre_others 0.3360544217687075
figure: ch01-ocr.png
```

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
