/* ── Sidebar Entry Point (Side Panel) ──
   Chrome sidePanel entry for the Jarvis AI copilot.
*/
import React from "react";
import { Sidebar } from "./components/Sidebar";
import "./styles/global.css";

function SidebarPanel() {
  return (
    <div className="h-screen w-full overflow-hidden bg-surface-dark noise-bg">
      <Sidebar />
    </div>
  );
}

export default SidebarPanel;
