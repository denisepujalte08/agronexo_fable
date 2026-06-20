import { useEffect, useState } from "react";
import { api } from "../api/client";
import MapaResultados from "../components/MapaResultados.jsx";

export default function Dashboard() {
  const [lotes, setLotes] = useState([]);
  const [loteActivo, setLoteActivo] = useState(null);
  const [vuelos, setVuelos] = useState([]);
  const [nombreLote, setNombreLote] = useState("");
  const [cultivo, setCultivo] = useState("soja");
  const [archivo, setArchivo] = useState(null);
  const [indice, setIndice] = useState("ndvi");
  const [analisis, setAnalisis] = useState(null); // { id, estado, progreso }
  const [diagnostico, setDiagnostico] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.lotes().then(setLotes).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    if (loteActivo) {
      api.vuelos(loteActivo.id).then(setVuelos).catch((e) => setError(e.message));
      setDiagnostico(null);
      setAnalisis(null);
    }
  }, [loteActivo]);

  // Polling de estado (RNF-04)
  useEffect(() => {
    if (!analisis || analisis.estado === "listo" || analisis.estado === "error") return;
    const intervalo = setInterval(async () => {
      try {
        const estado = await api.estado(analisis.id);
        setAnalisis((prev) => ({ ...prev, ...estado }));
        if (estado.estado === "listo") {
          const diag = await api.diagnostico(analisis.id);
          setDiagnostico(diag);
        }
      } catch (e) {
        setError(e.message);
      }
    }, 3000);
    return () => clearInterval(intervalo);
  }, [analisis?.id, analisis?.estado]);

  async function crearLote() {
    try {
      const lote = await api.crearLote({ nombre: nombreLote, cultivo });
      setLotes([...lotes, lote]);
      setNombreLote("");
    } catch (e) {
      setError(e.message);
    }
  }

  async function subirYAnalizar() {
    setError(null);
    try {
      const vuelo = await api.crearVuelo(loteActivo.id, {
        fecha: new Date().toISOString(),
        estadio_fenologico: "R3",
      });
      await api.subirArchivo(loteActivo.id, vuelo.id, archivo);
      const { analisis_id } = await api.analizar(vuelo.id, indice);
      setAnalisis({ id: analisis_id, estado: "pendiente", progreso: 0 });
      setDiagnostico(null);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <div className="card">
        <h2>Mis lotes</h2>
        <input
          placeholder="Nombre del lote"
          value={nombreLote}
          onChange={(e) => setNombreLote(e.target.value)}
        />
        <select value={cultivo} onChange={(e) => setCultivo(e.target.value)}>
          <option value="soja">Soja</option>
          <option value="algodon">Algodón</option>
          <option value="girasol">Girasol</option>
          <option value="sorgo">Sorgo</option>
        </select>
        <button onClick={crearLote} disabled={!nombreLote}>Crear lote</button>
        <ul className="lista">
          {lotes.map((l) => (
            <li key={l.id} onClick={() => setLoteActivo(l)}>
              <span>{l.nombre}</span>
              <span className="badge">{l.cultivo || "sin cultivo"}</span>
            </li>
          ))}
        </ul>
      </div>

      {loteActivo && (
        <div className="card">
          <h2>Nuevo análisis — {loteActivo.nombre}</h2>
          <input type="file" accept=".tif,.tiff" onChange={(e) => setArchivo(e.target.files[0])} />
          <select value={indice} onChange={(e) => setIndice(e.target.value)}>
            <option value="ndvi">NDVI</option>
            <option value="ndre">NDRE</option>
            <option value="savi">SAVI</option>
            <option value="exg">ExG</option>
          </select>
          <button onClick={subirYAnalizar} disabled={!archivo}>
            Subir y analizar
          </button>

          {analisis && analisis.estado !== "listo" && (
            <>
              <p style={{ marginTop: 12, fontSize: 14 }}>
                Estado: <span className="badge">{analisis.estado}</span>
              </p>
              <div className="progreso">
                <div style={{ width: `${analisis.progreso || 0}%` }} />
              </div>
            </>
          )}
        </div>
      )}

      {diagnostico && (
        <>
          <div className="card">
            <h2>Resultados</h2>
            <MapaResultados analisisId={analisis.id} />
          </div>
          <div className="card">
            <h2>Diagnóstico</h2>
            {diagnostico.eficiencia.ahorro_pct != null && (
              <p style={{ marginBottom: 12 }}>
                Área prescrita: {diagnostico.eficiencia.area_prescrita_ha?.toFixed(1)} ha de{" "}
                {diagnostico.eficiencia.area_total_ha?.toFixed(1)} ha — ahorro estimado de
                insumos: <strong>{diagnostico.eficiencia.ahorro_pct}%</strong>
              </p>
            )}
            <ul className="lista">
              {diagnostico.zonas.map((z) => (
                <li key={z.zona_id} style={{ display: "block" }}>
                  <strong>
                    {z.clase} — {z.area_ha?.toFixed(2)} ha
                  </strong>
                  <p style={{ fontSize: 14, margin: "4px 0" }}>{z.diagnostico}</p>
                  <p style={{ fontSize: 14, color: "#2d5a2d" }}>{z.accion}</p>
                </li>
              ))}
            </ul>
          </div>
        </>
      )}

      {error && <p className="error-msg">{error}</p>}
    </>
  );
}
