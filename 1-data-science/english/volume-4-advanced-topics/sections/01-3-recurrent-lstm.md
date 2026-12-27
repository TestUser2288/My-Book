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

```python hide
T = 60
def profile(layer, g):
    set_seed(g); x_ = torch.randn(1, T, 1, requires_grad=True)
    o, _ = layer(x_); o[0, -1].sum().backward()
    return x_.grad[0, :, 0].abs().numpy()[::-1]          # index 0 = the last step

def geometric_mean(factory):
    P = []
    for s in range(10):
        set_seed(s); c = factory(); P.append(profile(c, 100 + s))
    return np.exp(np.log(np.array(P) + 1e-30).mean(0))

def forget_1():
    c = nn.LSTM(1, 16, batch_first=True)
    with torch.no_grad(): c.bias_hh_l0[16:32] += 1.0      # bias of the forget gate
    return c

prof = {"RNN": geometric_mean(lambda: nn.RNN(1, 16, batch_first=True)),
        "LSTM (default initialization)": geometric_mean(lambda: nn.LSTM(1, 16, batch_first=True)),
        "LSTM (forget bias = 1)": geometric_mean(forget_1),
        "GRU": geometric_mean(lambda: nn.GRU(1, 16, batch_first=True))}
for key, name in zip(["rnn", "lstm", "lstm1", "gru"], prof):
    for lag in (10, 30, 59): NUM(f"grad_{key}_{lag}", f"{prof[name][lag]:.6e}")
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for (name, v), col in zip(prof.items(), [ORANGE, BLUE, AQUA, VIOLET]):
    ax.semilogy(range(T), v, color=col, lw=2, label=name)
ax.set_xlabel("age of the input (number of steps before the output)"); ax.set_ylabel("influence on the output (log scale)")
ax.legend(frameon=False, fontsize=8)
style.save(fig, "ch01-gradient-time.png")
```
<!--output-->
```text
NUM grad_rnn_10 3.901116e-04
NUM grad_rnn_30 1.083158e-09
NUM grad_rnn_59 1.298511e-17
NUM grad_lstm_10 2.601283e-04
NUM grad_lstm_30 3.252010e-08
NUM grad_lstm_59 5.873334e-14
NUM grad_lstm1_10 2.752742e-03
NUM grad_lstm1_30 1.654323e-04
NUM grad_lstm1_59 8.230160e-07
NUM grad_gru_10 6.303457e-04
NUM grad_gru_30 1.836118e-07
NUM grad_gru_59 8.177216e-13
figure: ch01-gradient-time.png
```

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

```python hide
w = {"i": (0.5, 0.3, 0.1), "f": (0.4, 0.2, 0.5), "g": (0.9, -0.4, 0.0), "o": (0.7, 0.6, -0.1)}
x1, h0, c0 = 1.0, 0.5, 0.2
sig = lambda z: 1 / (1 + np.exp(-z))
pre = {k: w[k][0] * x1 + w[k][1] * h0 + w[k][2] for k in w}
i_, f_, g_, o_ = sig(pre["i"]), sig(pre["f"]), np.tanh(pre["g"]), sig(pre["o"])
c1 = f_ * c0 + i_ * g_; h1 = o_ * np.tanh(c1)
for key, v in zip(["i", "f", "g", "o", "c1", "h1"], [i_, f_, g_, o_, c1, h1]): NUM(f"lstm_{key}", f"{v:.6f}")
cell = nn.LSTMCell(1, 1)                                # PyTorch's gate order is i, f, g, o
with torch.no_grad():
    cell.weight_ih[:, 0] = torch.tensor([w[k][0] for k in "ifgo"]); cell.weight_hh[:, 0] = torch.tensor([w[k][1] for k in "ifgo"])
    cell.bias_ih[:] = torch.tensor([w[k][2] for k in "ifgo"]); cell.bias_hh[:] = 0
ht, ct = cell(torch.tensor([[x1]]), (torch.tensor([[h0]]), torch.tensor([[c0]])))
NUM("lstm_ok", bool(abs(ht.item() - h1) < 1e-6 and abs(ct.item() - c1) < 1e-6))
```
<!--output-->
```text
NUM lstm_i 0.679179
NUM lstm_f 0.731059
NUM lstm_g 0.604368
NUM lstm_o 0.710950
NUM lstm_c1 0.556685
NUM lstm_h1 0.359395
NUM lstm_ok True
```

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

```python hide
import lightgbm as lgb
vd = pd.read_csv("data/daily_sales.csv", parse_dates=["date"]); vd["ly"] = np.log(vd.sales)
tr_i = vd[vd.date < "2025-01-01"].index; te_i = vd[vd.date >= "2025-01-01"].index
yv_ = vd.sales.values
mae = lambda a, b: float(np.mean(np.abs(a - b)))
mape = lambda a, b: float(np.mean(np.abs(a - b) / a) * 100)
# baselines
p_sn = vd.sales.shift(7).values[te_i]
F = pd.DataFrame({f"lag{k}": vd.ly.shift(k) for k in list(range(1, 15)) + [21, 28]})
F["dow"] = vd.weekday; F["promo"] = vd.promo; F["month"] = vd.month; F["doy"] = vd.date.dt.dayofyear
ok = F.notna().all(axis=1); itr = [i for i in tr_i if ok[i]]
gb = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, n_jobs=2, verbose=-1, random_state=0).fit(F.loc[itr], vd.ly[itr])
p_gb = np.exp(gb.predict(F.loc[te_i]))
# perfect forecast: known structure of the simulation (see shop_data4.py)
t_ = np.arange(len(vd)); doy = vd.date.dt.dayofyear.values
weekly = np.array([0.75, 0.80, 0.85, 0.95, 1.15, 1.45, 1.05])[vd.weekday.values]
yearly = 1 + 0.35 * np.exp(-0.5 * ((doy - 350) / 12.0) ** 2) + 0.12 * np.sin(2 * np.pi * (doy - 100) / 365)
p_or = (120 * (1 + 0.0004 * t_) * weekly * yearly * (1 + 0.25 * vd.promo.values))[te_i]
# LSTM
mu, sg = vd.ly[tr_i].mean(), vd.ly[tr_i].std(); z = ((vd.ly - mu) / sg).values; promo = vd.promo.values.astype(float); dow = np.eye(7)[vd.weekday.values]
W = 28
def windows(idx):
    X = np.stack([np.column_stack([z[i - W:i], promo[i - W:i]]) for i in idx])
    C = np.column_stack([promo[idx], dow[idx], np.sin(2 * np.pi * doy[idx] / 365), np.cos(2 * np.pi * doy[idx] / 365)])
    return torch.tensor(X, dtype=torch.float32), torch.tensor(C, dtype=torch.float32), torch.tensor(z[idx], dtype=torch.float32)
itr2 = [i for i in tr_i if i >= W]; Xtr, Ctr, ytr = windows(itr2); Xte, Cte, yte_ = windows(list(te_i))
NUM("n_sales_days", len(vd)); NUM("n_tr_sales", len(itr2)); NUM("n_te_sales", len(te_i))
class LSTMForecaster(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.lstm = nn.LSTM(2, hidden, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden + 10, 16), nn.ReLU(), nn.Linear(16, 1))
    def forward(self, window, calendar):
        outputs, _ = self.lstm(window)
        return self.head(torch.cat([outputs[:, -1], calendar], dim=1)).squeeze(1)
preds = []
for s in range(3):
    set_seed(s); net_ = LSTMForecaster(); opt = torch.optim.Adam(net_.parameters(), 2e-3)
    for e in range(40):
        net_.train(); perm = torch.randperm(len(Xtr))
        for i in range(0, len(Xtr), 64):
            idx = perm[i:i + 64]; opt.zero_grad(); nn.functional.mse_loss(net_(Xtr[idx], Ctr[idx]), ytr[idx]).backward(); opt.step()
    net_.eval()
    with torch.no_grad(): preds.append(np.exp(net_(Xte, Cte).numpy() * sg + mu))
p_ls = np.mean(preds, axis=0)
maes_ls = [mae(yv_[te_i], p) for p in preds]
NUM("sales_level", yv_[te_i].mean())
for key, p in [("sn", p_sn), ("gb", p_gb), ("or", p_or), ("ls", p_ls)]:
    NUM(f"mae_{key}", mae(yv_[te_i], p)); NUM(f"mape_{key}", mape(yv_[te_i], p))
NUM("mae_ls_mean", np.mean(maes_ls)); NUM("mape_ls_mean", np.mean([mape(yv_[te_i], p) for p in preds])); NUM("mae_ls_sd", np.std(maes_ls, ddof=1)); NUM("mae_ls_min", min(maes_ls)); NUM("mae_ls_max", max(maes_ls))
# bootstrap by 7-day blocks on the (paired) difference of absolute errors
def boot(pa, pb, B=2000, block=7, seed_=0):
    ea = np.abs(yv_[te_i] - pa); eb = np.abs(yv_[te_i] - pb); dif = ea - eb; n = len(dif); nb = int(np.ceil(n / block))
    rng_ = np.random.default_rng(seed_); m = []
    for _ in range(B):
        start = rng_.integers(0, n - block + 1, nb); m.append(np.concatenate([dif[d_:d_ + block] for d_ in start])[:n].mean())
    return dif.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
for key, (pa, pb) in {"gb_ls": (p_gb, p_ls), "sn_ls": (p_sn, p_ls), "ls_or": (p_ls, p_or)}.items():
    m_, lo, hi = boot(pa, pb); NUM(f"boot_{key}_m", m_); NUM(f"boot_{key}_lo", lo); NUM(f"boot_{key}_hi", hi)
fig, ax = plt.subplots(figsize=(8.4, 3.5))
sl = slice(0, 70); days = vd.date.values[te_i][sl]
ax.plot(days, yv_[te_i][sl], color=MUTED, lw=1.2, label="actual sales")
ax.plot(days, p_sn[sl], color=ORANGE, lw=1.2, label="seasonal naive (day − 7)")
ax.plot(days, p_gb[sl], color=VIOLET, lw=1.2, label="boosting on lags")
ax.plot(days, p_ls[sl], color=BLUE, lw=1.8, label="LSTM")
ax.set_ylabel("sales ($)"); ax.legend(frameon=False, fontsize=8, ncol=2); fig.autofmt_xdate()
style.save(fig, "ch01-sales-forecasts.png")
NUM("ratio_lstm1_rnn", float(prof["LSTM (forget bias = 1)"][59] / prof["RNN"][59]))
```
<!--output-->
```text
NUM n_sales_days 1096
NUM n_tr_sales 703
NUM n_te_sales 365
NUM sales_level 173.49123287671233
NUM mae_sn 27.859178082191782
NUM mape_sn 16.193180673496233
NUM mae_gb 21.755758256584095
NUM mape_gb 12.18650589790395
NUM mae_or 17.553936401720502
NUM mape_or 10.139549832131738
NUM mae_ls 20.43083538767308
NUM mape_ls 11.294166700389322
NUM mae_ls_mean 20.504804087542862
NUM mape_ls_mean 11.34320052007132
NUM mae_ls_sd 0.394886096553187
NUM mae_ls_min 20.145834145296618
NUM mae_ls_max 20.92778539267085
NUM boot_gb_ls_m 1.3249228689110197
NUM boot_gb_ls_lo 0.3391369036866613
NUM boot_gb_ls_hi 2.504488033140399
NUM boot_sn_ls_m 7.428342694518703
NUM boot_sn_ls_lo 5.2509049041430185
NUM boot_sn_ls_hi 9.574821510461438
NUM boot_ls_or_m 2.8768989859525775
NUM boot_ls_or_lo 1.7267612393306828
NUM boot_ls_or_hi 4.148645408040373
figure: ch01-sales-forecasts.png
NUM ratio_lstm1_rnn 63381536768.0
```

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
