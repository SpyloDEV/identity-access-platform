import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const events = [
  { type: "login_success", user: "owner@identity.local", severity: "info", ip: "127.0.0.1", time: "2m ago" },
  { type: "role_assigned", user: "admin@identity.local", severity: "info", ip: "10.0.0.5", time: "18m ago" },
  { type: "suspicious_login_detected", user: "viewer@identity.local", severity: "warning", ip: "203.0.113.41", time: "1h ago" },
  { type: "api_key_revoked", user: "owner@identity.local", severity: "info", ip: "127.0.0.1", time: "3h ago" },
];

export default function SecurityEventsPage() {
  return (
    <DashboardShell
      title="Security Events"
      description="Review authentication, session, API key, and policy signals emitted by the identity control plane."
    >
      <Card>
        <CardHeader>
          <CardTitle>Event Timeline</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Event</Th>
                <Th>User</Th>
                <Th>Severity</Th>
                <Th>IP</Th>
                <Th>Time</Th>
              </tr>
            </thead>
            <tbody>
              {events.map((event) => (
                <tr key={`${event.type}-${event.time}`}>
                  <Td className="font-mono font-medium">{event.type}</Td>
                  <Td>{event.user}</Td>
                  <Td>
                    <Badge tone={event.severity === "warning" ? "warning" : "active"}>{event.severity}</Badge>
                  </Td>
                  <Td className="font-mono text-muted-foreground">{event.ip}</Td>
                  <Td>{event.time}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
