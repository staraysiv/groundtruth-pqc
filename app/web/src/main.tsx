import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./fonts.css";
import "./styles.css";
import { savedTheme } from "./lib";

document.documentElement.dataset.theme = savedTheme();

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
