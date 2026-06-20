import { useState } from "react";
import { api, setToken } from "../api/client";

export default function Login({ onLogin }) {
  const [modo, setModo] = useState("login");
  const [email, setEmail] = useState("");
  const [nombre, setNombre] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);

  async function enviar() {
    setError(null);
    try {
      if (modo === "registro") {
        await api.registro({ email, nombre, password });
      }
      const { access_token } = await api.login({ email, password });
      setToken(access_token);
      onLogin();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="app" style={{ maxWidth: 400, paddingTop: 80 }}>
      <div className="card">
        <h2>{modo === "login" ? "Ingresar a AgroNexo" : "Crear cuenta"}</h2>
        {modo === "registro" && (
          <input placeholder="Nombre" value={nombre} onChange={(e) => setNombre(e.target.value)} />
        )}
        <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input
          placeholder="Contraseña"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button onClick={enviar}>{modo === "login" ? "Ingresar" : "Registrarse"}</button>
        <p style={{ marginTop: 12, fontSize: 14 }}>
          {modo === "login" ? "¿No tenés cuenta? " : "¿Ya tenés cuenta? "}
          <a href="#" onClick={() => setModo(modo === "login" ? "registro" : "login")}>
            {modo === "login" ? "Registrate" : "Ingresá"}
          </a>
        </p>
        {error && <p className="error-msg">{error}</p>}
      </div>
    </div>
  );
}
