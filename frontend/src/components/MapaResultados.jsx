import { useEffect, useState } from "react";
import { MapContainer, TileLayer, GeoJSON } from "react-leaflet";
import { api } from "../api/client";

const COLORES = {
  critico: "#c0392b",
  bajo: "#e67e22",
  normal: "#7dcea0",
  alto: "#1e8449",
};

export default function MapaResultados({ analisisId }) {
  const [datos, setDatos] = useState(null);

  useEffect(() => {
    api
      .geojsonUrl(analisisId)
      .then(({ url }) => fetch(url))
      .then((r) => r.json())
      .then(setDatos)
      .catch(console.error);
  }, [analisisId]);

  if (!datos) return <p>Cargando mapa…</p>;

  // Centro aproximado a partir del primer feature
  const primera = datos.features?.[0]?.geometry?.coordinates?.[0]?.[0]?.[0];
  const centro = primera ? [primera[1], primera[0]] : [-27.45, -58.98];

  return (
    <div className="mapa">
      <MapContainer center={centro} zoom={15} style={{ height: "100%" }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="© OpenStreetMap"
        />
        <GeoJSON
          data={datos}
          style={(f) => ({
            color: COLORES[f.properties.clase] || "#888",
            fillColor: COLORES[f.properties.clase] || "#888",
            fillOpacity: 0.45,
            weight: 1,
          })}
          onEachFeature={(f, layer) => {
            layer.bindPopup(
              `<b>${f.properties.clase}</b><br/>` +
                `Área: ${f.properties.area_ha?.toFixed(2)} ha<br/>` +
                `Índice promedio: ${f.properties.indice_promedio?.toFixed(3)}`
            );
          }}
        />
      </MapContainer>
    </div>
  );
}
