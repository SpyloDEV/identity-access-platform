import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const roles = [
  { name: "owner", users: 2, permissions: 9, scope: "system" },
  { name: "admin", users: 6, permissions: 8, scope: "tenant" },
  { name: "developer", users: 19, permissions: 4, scope: "tenant" },
  { name: "support", users: 11, permissions: 3, scope: "tenant" },
  { name: "viewer", users: 34, permissions: 4, scope: "tenant" },
];

export default function RolesPage() {
  return (
    <DashboardShell
      title="Roles"
      description="Define tenant-aware RBAC roles and manage permission bundles for internal teams."
      action={<Button>Create role</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Role Catalog</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Role</Th>
                <Th>Assigned Users</Th>
                <Th>Permissions</Th>
                <Th>Scope</Th>
              </tr>
            </thead>
            <tbody>
              {roles.map((role) => (
                <tr key={role.name}>
                  <Td className="font-medium">{role.name}</Td>
                  <Td>{role.users}</Td>
                  <Td>{role.permissions}</Td>
                  <Td>
                    <Badge tone={role.scope === "system" ? "production" : "development"}>{role.scope}</Badge>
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
