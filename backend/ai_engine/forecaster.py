"""Pure maths (no Firebase): smooth the readings, fit a line, predict ahead."""
import numpy as np
from sklearn.linear_model import LinearRegression


def moving_average(values, window=3):
    v = np.asarray(values, dtype=float)
    if len(v) < window:
        return v
    return np.convolve(v, np.ones(window) / window, mode="valid")


def forecast(values, smooth_window=3, horizon=5):
    """values = last N AQI readings, oldest first.
    Returns {"slope": AQI change per step, "predicted": AQI `horizon` steps ahead,
             "smoothed_aqi": latest smoothed value} or None if too little data."""
    if len(values) < smooth_window + 2:
        return None
    sm = moving_average(values, smooth_window)
    # each smoothed point sits in the CENTRE of its window on the raw time axis
    x = (np.arange(len(sm)) + (smooth_window - 1) / 2).reshape(-1, 1)
    model = LinearRegression().fit(x, sm)
    slope = float(model.coef_[0])
    predicted = float(model.predict([[len(values) - 1 + horizon]])[0])
    return {"slope": slope,
            "predicted": min(500.0, max(0.0, predicted)),
            "smoothed_aqi": float(sm[-1])}
