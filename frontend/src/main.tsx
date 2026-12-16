/** Browser entry point that mounts the single-page application. */
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./ui/App";
import "./ui/styles.css";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error("Required root element #root was not found.");
}

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
