import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const applications = [
  { name: "Admin Dashboard", client: "app_demo_dashboard", env: "production", status: "active" },
  { name: "Customer API", client: "app_demo_customer_api", env: "staging", status: "active" },
  { name: "Developer Console", client: "app_dev_console", env: "development", status: "active" },
  { name: "Legacy Portal", client: "app_legacy_portal", env: "production", status: "inactive" },
];

export default function ApplicationsPage() {
  return (
    <DashboardShell
      title="Applications"
      description="Register OAuth clients, redirect URLs, origins, tenant scope, and environment controls for SaaS apps."
      action={<Button>Register app</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>OAuth Client Registry</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Application</Th>
                <Th>Client ID</Th>
                <Th>Environment</Th>
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {applications.map((application) => (
                <tr key={application.client}>
                  <Td className="font-medium">{application.name}</Td>
                  <Td className="font-mono text-muted-foreground">{application.client}</Td>
                  <Td>
                    <Badge tone={application.env as "production" | "staging" | "development"}>
                      {application.env}
                    </Badge>
                  </Td>
                  <Td>
                    <Badge tone={application.status === "active" ? "active" : "inactive"}>
                      {application.status}
                    </Badge>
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
