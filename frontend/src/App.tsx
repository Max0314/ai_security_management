import { type ReactElement, useState } from "react";
import { AppShell, type PageKey } from "./layouts/AppShell";
import { AuditPage } from "./features/audit/AuditPage";
import { DashboardPage } from "./features/dashboard/DashboardPage";
import { PluginManagementPage } from "./features/plugins/PluginManagementPage";
import { RiskEventsPage } from "./features/risks/RiskEventsPage";
import { RulesPage } from "./features/rules/RulesPage";
import { SettingsPage } from "./features/settings/SettingsPage";

const pages: Record<PageKey, ReactElement> = {
  dashboard: <DashboardPage />,
  plugins: <PluginManagementPage />,
  risks: <RiskEventsPage />,
  rules: <RulesPage />,
  audit: <AuditPage />,
  settings: <SettingsPage />
};

export default function App() {
  const [activePage, setActivePage] = useState<PageKey>("dashboard");

  return (
    <AppShell activePage={activePage} onPageChange={setActivePage}>
      {pages[activePage]}
    </AppShell>
  );
}
