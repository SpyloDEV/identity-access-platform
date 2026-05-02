import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const apiKeys = [
  { name: "Production SDK", prefix: "iap_prod_84", app: "Admin Dashboard", scopes: "auth:read users:read", status: "active" },
  { name: "Support Tooling", prefix: "iap_sup_22", app: "Customer API", scopes: "users:read", status: "active" },
  { name: "Legacy Integration", prefix: "iap_old_09", app: "Legacy Portal", scopes: "audit_logs:read", status: "revoked" },
];

export default function ApiKeysPage() {
  return (
    <DashboardShell
      title="API Keys"
      description="Create, rotate, scope, and revoke hashed API keys for apps and tenants without exposing secret material."
      action={<Button>Create key</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Scoped Keys</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Name</Th>
                <Th>Prefix</Th>
                <Th>Application</Th>
                <Th>Scopes</Th>
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {apiKeys.map((key) => (
                <tr key={key.prefix}>
                  <Td className="font-medium">{key.name}</Td>
                  <Td className="font-mono text-muted-foreground">{key.prefix}</Td>
                  <Td>{key.app}</Td>
                  <Td className="font-mono text-xs text-muted-foreground">{key.scopes}</Td>
                  <Td>
                    <Badge tone={key.status === "active" ? "active" : "revoked"}>{key.status}</Badge>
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
