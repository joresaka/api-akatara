def double_exponential_smoothing(data, alpha, beta):
    if not data or len(data) < 2:
        raise ValueError("Minimal data harus 2 titik")

    level = data[0]
    trend = data[1] - data[0]
    forecast = []

    for t in range(len(data)):
        if t > 0:
            prev_level = level
            level = alpha * data[t] + (1 - alpha) * (level + trend)
            trend = beta * (level - prev_level) + (1 - beta) * trend
        forecast.append(level + trend)

    return forecast
