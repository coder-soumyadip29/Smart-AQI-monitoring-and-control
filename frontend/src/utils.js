export const aqiColor = (aqi) => (aqi == null ? "#64748b" : aqi <= 100 ? "#22c55e" : aqi <= 200 ? "#f59e0b" : "#ef4444");
export const aqiLabel = (aqi) =>
  aqi == null ? "No data" : aqi <= 50 ? "Good" : aqi <= 100 ? "Moderate" : aqi <= 150 ? "Unhealthy (sensitive)" : aqi <= 200 ? "Unhealthy" : aqi <= 300 ? "Very unhealthy" : "Hazardous";
export const fmtTime = (ts) => new Date(ts * 1000).toLocaleTimeString([], { hour12: false });
