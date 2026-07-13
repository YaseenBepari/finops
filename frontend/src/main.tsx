import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { App } from "./app/app";
import "./styles/globals.css";

import { DateFilterProvider } from "./contexts/date-filter-context";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <DateFilterProvider>
      <App />
    </DateFilterProvider>
  </StrictMode>,
);
