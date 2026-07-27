import { lazy, Suspense, useState } from "react";
import { Spin } from "antd";
import { AppShell, type PageKey } from "./layouts/AppShell";
import { RulesPage } from "./features/rules/RulesPage";

const DashboardPage = lazy(() =>
  import("./features/dashboard/DashboardPage").then((module) => ({
    default: module.DashboardPage
  }))
);
const PluginManagementPage = lazy(() =>
  import("./features/plugins/PluginManagementPage").then((module) => ({
    default: module.PluginManagementPage
  }))
);
const RiskEventsPage = lazy(() =>
  import("./features/risks/RiskEventsPage").then((module) => ({
    default: module.RiskEventsPage
  }))
);
const AuditPage = lazy(() =>
  import("./features/audit/AuditPage").then((module) => ({ default: module.AuditPage }))
);
const SettingsPage = lazy(() =>
  import("./features/settings/SettingsPage").then((module) => ({
    default: module.SettingsPage
  }))
);

function renderPage(activePage: PageKey) {
  switch (activePage) {
    case "dashboard":
      return <DashboardPage />;
    case "plugins":
      return <PluginManagementPage />;
    case "risks":
      return <RiskEventsPage />;
    case "audit":
      return <AuditPage />;
    case "settings":
      return <SettingsPage />;
    default:
      return <RulesPage />;
  }
}

export default function App() {
  const [activePage, setActivePage] = useState<PageKey>("rules");

  return (
    <AppShell activePage={activePage} onPageChange={setActivePage}>
      <Suspense fallback={<div className="page-loading"><Spin /></div>}>
        {renderPage(activePage)}
      </Suspense>
    </AppShell>
  );
}
