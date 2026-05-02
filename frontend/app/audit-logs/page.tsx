import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const logs = [
  { action: "organization_created", actor: "owner@identity.local", target: "Acme Identity", time: "today" },
  { action: "application_created", actor: "owner@identity.local", target: "Admin Dashboard", time: "today" },
  { action: "api_key_rotated", actor: "admin@identity.local", target: "Production SDK", time: "yesterday" },
  { action: "policy_violation_created", actor: "developer@identity.local", target: "production app", time: "yesterday" },
];

export default function AuditLogsPage() {
  return (
    <DashboardShell
      title="Audit Logs"
      description="Immutable administrative activity trail for tenant, app, RBAC, policy, and API key changes."
    >
      <Card>
        <CardHeader>
          <CardTitle>Administrative Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Action</Th>
                <Th>Actor</Th>
                <Th>Target</Th>
                <Th>Time</Th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={`${log.action}-${log.target}`}>
                  <Td className="font-mono font-medium">{log.action}</Td>
                  <Td>{log.actor}</Td>
                  <Td>{log.target}</Td>
                  <Td>{log.time}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
