import { useState } from "react";
import { getToken, setToken } from "./api/client";
import Login from "./pages/Login.jsx";
import Dashboard from "./pages/Dashboard.jsx";

export default function App() {
  const [logueado, setLogueado] = useState(!!getToken());

  if (!logueado) return <Login onLogin={() => setLogueado(true)} />;

  return (
    <div className="app">
      <div className="header">
        <h1>AgroNexo</h1>
        <button
          onClick={() => {
            setToken(null);
            setLogueado(false);
          }}
        >
          Salir
        </button>
      </div>
      <Dashboard />
    </div>
  );
}
