import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const sessions = [
  { device: "Chrome on Windows", ip: "127.0.0.1", country: "DE", lastSeen: "2 minutes ago", status: "active" },
  { device: "Safari on macOS", ip: "198.51.100.22", country: "US", lastSeen: "1 hour ago", status: "active" },
  { device: "Firefox on Linux", ip: "203.0.113.41", country: "NL", lastSeen: "yesterday", status: "revoked" },
];

export default function SessionsPage() {
  return (
    <DashboardShell
      title="Sessions"
      description="Track refresh-token backed sessions, device metadata, last activity, and revocation state."
      action={<Button variant="secondary">Revoke others</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Active Devices</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Device</Th>
                <Th>IP</Th>
                <Th>Country</Th>
                <Th>Last Seen</Th>
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {sessions.map((session) => (
                <tr key={`${session.device}-${session.ip}`}>
                  <Td className="font-medium">{session.device}</Td>
                  <Td className="font-mono text-muted-foreground">{session.ip}</Td>
                  <Td>{session.country}</Td>
                  <Td>{session.lastSeen}</Td>
                  <Td>
                    <Badge tone={session.status === "active" ? "active" : "revoked"}>{session.status}</Badge>
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
