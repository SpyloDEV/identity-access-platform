import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const organizations = [
  { name: "Acme Identity", tenant: "enterprise-eu", members: 42, role: "owner" },
  { name: "Northstar Labs", tenant: "platform-us", members: 18, role: "admin" },
  { name: "Sandbox", tenant: "dev-default", members: 7, role: "developer" },
];

export default function OrganizationsPage() {
  return (
    <DashboardShell
      title="Organizations"
      description="Manage tenant boundaries, organization membership, and role ownership across internal applications."
      action={<Button>Create organization</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Tenant Directory</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Organization</Th>
                <Th>Primary Tenant</Th>
                <Th>Members</Th>
                <Th>Your Role</Th>
              </tr>
            </thead>
            <tbody>
              {organizations.map((organization) => (
                <tr key={organization.name}>
                  <Td className="font-medium">{organization.name}</Td>
                  <Td className="font-mono text-muted-foreground">{organization.tenant}</Td>
                  <Td>{organization.members}</Td>
                  <Td>
                    <Badge tone="active">{organization.role}</Badge>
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
