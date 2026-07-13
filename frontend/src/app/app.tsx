import { RouterProvider } from "react-router-dom";

import { router } from "./router";
import { ThemeProvider } from "./theme-provider";

/** Application root that composes global providers. */
export function App() {
  return (
    <ThemeProvider>
      <RouterProvider router={router} />
    </ThemeProvider>
  );
}
