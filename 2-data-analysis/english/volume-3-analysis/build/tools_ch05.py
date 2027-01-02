"""Tools of chapter 5 (time series): loading, seasonal indices, baseline forecasts, error measures.
Shared by the book (hidden blocks) and the workbook. Nothing is computed at import."""
import os
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
DATA = os.environ.get("DATA", "data")


def read(name, **kw):
    return pd.read_csv(os.path.join(DATA, name), **kw)


def days(incidents=False):
    """daily series (date as index); `incidents=True` loads the version with injected incidents (the day 2025-10-20 appears twice)"""
    j = read("daily_incidents.csv" if incidents else "daily_activity.csv", parse_dates=["date"])
    return j.set_index("date")


def monthly(daily, how="sum"):
    return daily.resample("MS").agg(how)


def seasonal_indices(m, period=12, multiplicative=True):
    """seasonal indices by the classical method: ratio (or gap) to the centered 2 x period moving average, averaged by position, normalized (mean 1 or sum 0)"""
    k = period
    mm = m.rolling(k, center=True).mean().rolling(2, center=True).mean().shift(-1) if k % 2 == 0 else m.rolling(k, center=True).mean()
    r = (m / mm) if multiplicative else (m - mm)
    pos = m.index.month if k == 12 else np.arange(len(m)) % k
    idx = r.groupby(pos).mean()
    return idx / idx.mean() if multiplicative else idx - idx.mean()


def mae(y, f):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(f))))


def rmse(y, f):
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(f)) ** 2)))


def mape(y, f):
    y, f = np.asarray(y, float), np.asarray(f, float)
    return float(np.mean(np.abs(y - f) / np.abs(y)) * 100)


def mase(y, f, train, m=1):
    """mean absolute error divided by that of the (seasonal, period m) naive forecast on the training data"""
    train = np.asarray(train, float)
    scale = np.mean(np.abs(train[m:] - train[:-m]))
    return mae(y, f) / scale


def naive_forecast(train, h):
    return np.repeat(train.iloc[-1], h)


def seasonal_naive_forecast(train, h, m=12):
    v = train.iloc[-m:].values
    return np.array([v[i % m] for i in range(h)])


# ------------------------------------------------------------------ data of the chapter
def load():
    """(j, m): clean daily series and monthly series of revenue, with tax"""
    j = days().asfreq("D")
    return j, monthly(j["revenue"])


def robust_residuals(ji):
    """incidents: robust model (weekday, month, promotion, trend) on the log of revenue; returns the robust z-score (MAD) of each day"""
    import statsmodels.formula.api as smf
    base = days().asfreq("D")
    y = np.log(ji[~ji.index.duplicated()]["revenue"].asfreq("D"))
    d = pd.DataFrame({"y": y})
    d["dow"], d["month"], d["t"] = d.index.dayofweek, d.index.month, np.arange(len(d)) / 365.25
    d["promo"] = base["promo_active"].values
    r = smf.rlm("y ~ C(dow) + C(month) + promo + t", d).fit()
    res = d["y"] - r.fittedvalues
    mad = np.median(np.abs(res - np.median(res))) * 1.4826
    z = (res - np.median(res)) / mad
    z.attrs["mad"] = float(mad)
    return z


def monthly_forecasts(m, train_end="2024-12-01", horizon=12):
    """six forecasts of monthly revenue over `horizon` months after `train_end`; returns (dict, train, test)"""
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    tr, te = m[:train_end], m[pd.Timestamp(train_end) + pd.offsets.MonthBegin(1):][:horizon]
    F = {}
    F["naive (last month)"] = naive_forecast(tr, horizon)
    F["seasonal naive"] = seasonal_naive_forecast(tr, horizon)
    g = tr.iloc[-12:].sum() / tr.iloc[-24:-12].sum()
    F["seasonal naive × growth"] = F["seasonal naive"] * g
    F["mean of the last 12 months"] = np.repeat(tr.iloc[-12:].mean(), horizon)
    idx = seasonal_indices(tr)
    des = tr / idx.reindex(tr.index.month).values
    b = np.polyfit(np.arange(len(tr)), des.values, 1)
    F["linear trend × indices"] = np.polyval(b, np.arange(len(tr), len(tr) + horizon)) * idx.reindex(te.index.month).values
    hw = ExponentialSmoothing(tr, trend="add", seasonal="mul", seasonal_periods=12, initialization_method="estimated").fit()
    F["Holt-Winters"] = hw.forecast(horizon).values
    return F, tr, te


def error_table(F, tr, te):
    rows = [(k, mae(te, v), rmse(te, v), mape(te, v), mase(te, v, tr, 12), (np.sum(v) / te.sum() - 1) * 100) for k, v in F.items()]
    return pd.DataFrame(rows, columns=["method", "MAE", "RMSE", "MAPE %", "MASE", "bias %"]).set_index("method")


def forecasts_28d(y, o, H=28):
    """forecasts for the H days after date `o` (last known day) by five simple methods on the daily series y"""
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    tr = y[:o]
    fut_idx = pd.date_range(o + pd.Timedelta(days=1), periods=H, freq="D")
    f = {}
    f["seasonal naive (7 days)"] = np.tile(tr.iloc[-7:].values, H // 7)
    dows = fut_idx.dayofweek
    f["mean of last 4 same weekdays"] = np.array([tr.iloc[-28:][tr.iloc[-28:].index.dayofweek == d].mean() for d in dows])
    ly = y.reindex(fut_idx - pd.Timedelta(days=364)).values
    f["same day last year"] = ly
    ratio = tr.iloc[-28:].sum() / y.reindex(tr.index[-28:] - pd.Timedelta(days=364)).sum()
    f["last year × recent level"] = ly * ratio
    hw = ExponentialSmoothing(tr.iloc[-120:], seasonal="mul", seasonal_periods=7, initialization_method="estimated").fit()
    f["Holt-Winters (7 days)"] = hw.forecast(H).values
    return f, fut_idx


def origins(y, start="2025-01-07", end="2025-12-02", step=7, H=28):
    """evaluates the five methods at several origins; returns (daily MAE, relative error on the total of the H days) by method and by origin"""
    mae_o, tot_o = {}, {}
    for o in pd.date_range(start, end, freq=f"{step}D"):
        fut = y[o + pd.Timedelta(days=1): o + pd.Timedelta(days=H)]
        if len(fut) < H:
            continue
        f, _ = forecasts_28d(y, o, H)
        for k, v in f.items():
            mae_o.setdefault(k, {})[o] = mae(fut, v)
            tot_o.setdefault(k, {})[o] = (v.sum() / fut.sum() - 1) * 100
    return pd.DataFrame(mae_o), pd.DataFrame(tot_o)


# ------------------------------------------------------------------ section 5.3
def trend_index_forecast(s, train_end, horizon=12):
    """monthly revenue: linear trend of the deseasonalized series × seasonal indices (learned on the training data only)"""
    tr = s[:train_end]
    idx = seasonal_indices(tr)
    des = tr / idx.reindex(tr.index.month).values
    b = np.polyfit(np.arange(len(tr)), des.values, 1)
    fut = pd.date_range(pd.Timestamp(train_end) + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    return pd.Series(np.polyval(b, np.arange(len(tr), len(tr) + horizon)) * idx.reindex(fut.month).values, index=fut)


def revenue_by_channel():
    """monthly revenue by channel (columns Shop, Social, Website)"""
    x = read("order_lines.csv").merge(read("orders.csv")[["order_id", "order_date", "channel"]], on="order_id")
    x["month"] = pd.to_datetime(x["order_date"]).dt.to_period("M").dt.to_timestamp()
    return x.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum")


def error_by_horizon(y, horizons=(7, 14, 28, 56, 84), start="2025-01-07", end="2025-10-07", step=7):
    """mean absolute relative error (%) on the TOTAL of the next h days, for two methods: flat recent level, and last year × recent level"""
    res = {("recent level (flat)", h): [] for h in horizons}
    res.update({("last year × recent level", h): [] for h in horizons})
    for o in pd.date_range(start, end, freq=f"{step}D"):
        fut = y[o + pd.Timedelta(days=1): o + pd.Timedelta(days=max(horizons))]
        if len(fut) < max(horizons):
            continue
        tr = y[:o]
        level = tr.iloc[-28:].mean()
        ly = y.reindex(fut.index - pd.Timedelta(days=364)).values
        ratio = tr.iloc[-56:].sum() / y.reindex(tr.index[-56:] - pd.Timedelta(days=364)).sum()
        for h in horizons:
            r = fut.iloc[:h].sum()
            res[("recent level (flat)", h)].append(abs(level * h - r) / r * 100)
            res[("last year × recent level", h)].append(abs(ly[:h].sum() * ratio - r) / r * 100)
    t = pd.Series({k: np.mean(v) for k, v in res.items()})
    return t.unstack(0)[["recent level (flat)", "last year × recent level"]]


def compare_sarima_hw(y, start="2025-01-07", end="2025-12-02", step=14, H=28, window=180):
    """SARIMA (1,1,1)(0,1,1,7) on the log of daily revenue versus Holt-Winters (7 days): daily MAE and error on the total of the H days, at several origins"""
    import statsmodels.api as sm
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    out = {"SARIMA": [], "Holt-Winters": [], "SARIMA total": [], "Holt-Winters total": []}
    for o in pd.date_range(start, end, freq=f"{step}D"):
        fut = y[o + pd.Timedelta(days=1): o + pd.Timedelta(days=H)]
        if len(fut) < H:
            continue
        tr = y[:o].iloc[-window:]
        p = np.exp(sm.tsa.SARIMAX(np.log(tr), order=(1, 1, 1), seasonal_order=(0, 1, 1, 7)).fit(disp=False, maxiter=50).forecast(H).values)
        q = ExponentialSmoothing(tr, seasonal="mul", seasonal_periods=7, initialization_method="estimated").fit().forecast(H).values
        out["SARIMA"].append(mae(fut, p)); out["Holt-Winters"].append(mae(fut, q))
        out["SARIMA total"].append(abs(p.sum() - fut.sum()) / fut.sum() * 100); out["Holt-Winters total"].append(abs(q.sum() - fut.sum()) / fut.sum() * 100)
    return pd.DataFrame(out)
