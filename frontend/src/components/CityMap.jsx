import { CircleMarker, MapContainer, Polyline, Popup, TileLayer, Tooltip } from "react-leaflet";
import { aqiColor } from "../utils";

export default function CityMap({ nodes, gateway }) {
  const gw = gateway || { lat: 22.6, lng: 88.37, name: "Gateway" };
  const list = Object.entries(nodes || {}).filter(([, n]) => n.location);
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <h2 className="mb-2 text-sm font-semibold text-slate-200">Smart City LoRa Mesh</h2>
      <div className="h-96">
        <MapContainer center={[gw.lat, gw.lng]} zoom={11} scrollWheelZoom={false}>
          <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          {list.map(([id, n]) => (
            <Polyline key={`l-${id}`} positions={[[n.location.lat, n.location.lng], [gw.lat, gw.lng]]}
                      pathOptions={{ color: "#38bdf8", weight: 2, dashArray: "6 6" }} />
          ))}
          <CircleMarker center={[gw.lat, gw.lng]} radius={11} pathOptions={{ color: "#fff", fillColor: "#6366f1", fillOpacity: 1, weight: 3 }}>
            <Tooltip permanent direction="top" offset={[0, -10]}>Gateway</Tooltip>
          </CircleMarker>
          {list.map(([id, n]) => {
            const aqi = n.latest?.aqi;
            return (
              <CircleMarker key={id} center={[n.location.lat, n.location.lng]} radius={13}
                            pathOptions={{ color: "#fff", weight: 2, fillColor: aqiColor(aqi), fillOpacity: 0.95 }}>
                <Popup>
                  <b>{n.location.name}</b><br />
                  AQI: <b>{aqi ?? "--"}</b> (PM2.5 {n.latest?.pm25 ?? "--"})<br />
                  RSSI: {n.latest?.rssi ?? "--"} dBm<br />
                  Battery: {n.latest?.battery ?? "--"}%<br />
                  Source: {n.source}
                </Popup>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>
      <div className="mt-2 flex gap-4 text-xs text-slate-400">
        <span><i className="mr-1 inline-block h-2 w-2 rounded-full bg-green-500" />Good/Moderate (&le;100)</span>
        <span><i className="mr-1 inline-block h-2 w-2 rounded-full bg-amber-500" />Unhealthy (&le;200)</span>
        <span><i className="mr-1 inline-block h-2 w-2 rounded-full bg-red-500" />Danger (&gt;200)</span>
      </div>
    </div>
  );
}
