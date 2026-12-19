"""Convert raw pollutant values into an AQI number (US EPA style breakpoints)."""

PM25_BP = [(0.0, 12.0, 0, 50), (12.1, 35.4, 51, 100), (35.5, 55.4, 101, 150),
           (55.5, 150.4, 151, 200), (150.5, 250.4, 201, 300),
           (250.5, 350.4, 301, 400), (350.5, 500.4, 401, 500)]
PM10_BP = [(0, 54, 0, 50), (55, 154, 51, 100), (155, 254, 101, 150),
           (255, 354, 151, 200), (355, 424, 201, 300),
           (425, 504, 301, 400), (505, 604, 401, 500)]


def _linear(value, table):
    if value <= 0:
        return 0
    for lo, hi, a_lo, a_hi in table:
        if value <= hi:
            return round((a_hi - a_lo) / (hi - lo) * (value - lo) + a_lo)
    return 500


def aqi_from_pm25(pm25): return _linear(pm25, PM25_BP)
def aqi_from_pm10(pm10): return _linear(pm10, PM10_BP)


def aqi_from_gas(gas_raw):
    """MQ-135 is not calibrated, so this is a simple demo mapping.
    ~200 raw = clean air (AQI 0), ~2000 raw = AQI ~243, 4095 = 500+."""
    return max(0, min(500, round((gas_raw - 300) / 3500 * 500)))


def overall_aqi(pm25, pm10, gas_raw):
    """Like real AQI: the WORST pollutant decides."""
    return max(aqi_from_pm25(pm25), aqi_from_pm10(pm10), aqi_from_gas(gas_raw))
