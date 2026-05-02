import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const settings = [
  { label: "Refresh token rotation", value: "Enabled" },
  { label: "Email verification", value: "Mock enabled" },
  { label: "Password reset", value: "Mock enabled" },
  { label: "Production app policy", value: "Admin required" },
];

export default function SettingsPage() {
  return (
    <DashboardShell
      title="Settings"
      description="Configure security posture, token behavior, policy defaults, and tenant-level platform controls."
    >
      <div className="grid gap-4 md:grid-cols-2">
        {settings.map((setting) => (
          <Card key={setting.label}>
            <CardHeader>
              <CardTitle>{setting.label}</CardTitle>
            </CardHeader>
            <CardContent>
              <Badge tone="active">{setting.value}</Badge>
            </CardContent>
          </Card>
        ))}
      </div>
    </DashboardShell>
  );
}
