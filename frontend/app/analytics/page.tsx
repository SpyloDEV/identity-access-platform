import { ExecutionChart } from "@/components/charts/execution-chart";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const metrics = [
  { label: "Login success rate", value: "99.3%", tone: "active" },
  { label: "Failed login trend", value: "-11%", tone: "active" },
  { label: "Security warnings", value: "7", tone: "warning" },
  { label: "Revoked keys", value: "18", tone: "revoked" },
];

export default function AnalyticsPage() {
  return (
    <DashboardShell
      title="Identity Analytics"
      description="Track login volume, failed authentication, active sessions, revoked keys, and security event trends."
    >
      <div className="grid gap-4 md:grid-cols-4">
        {metrics.map((metric) => (
          <Card key={metric.label}>
            <CardHeader>
              <CardTitle className="text-sm text-muted-foreground">{metric.label}</CardTitle>
            </CardHeader>
            <CardContent className="flex items-center justify-between">
              <span className="text-2xl font-semibold">{metric.value}</span>
              <Badge tone={metric.tone as "active" | "warning" | "revoked"}>{metric.tone}</Badge>
            </CardContent>
          </Card>
        ))}
      </div>
      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Security Events Per Day</CardTitle>
        </CardHeader>
        <CardContent>
          <ExecutionChart />
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
