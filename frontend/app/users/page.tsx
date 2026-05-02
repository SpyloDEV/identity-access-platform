import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const users = [
  { name: "Demo Owner", email: "owner@identity.local", role: "owner", status: "active", verified: true },
  { name: "Security Admin", email: "admin@identity.local", role: "admin", status: "active", verified: true },
  { name: "Platform Developer", email: "developer@identity.local", role: "developer", status: "active", verified: true },
  { name: "Read Only Viewer", email: "viewer@identity.local", role: "viewer", status: "inactive", verified: false },
];

export default function UsersPage() {
  return (
    <DashboardShell
      title="Users"
      description="Inspect user lifecycle state, verification status, tenant memberships, and role assignments."
      action={<Button>Invite user</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Directory</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>User</Th>
                <Th>Email</Th>
                <Th>Role</Th>
                <Th>Status</Th>
                <Th>Email</Th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.email}>
                  <Td className="font-medium">{user.name}</Td>
                  <Td>{user.email}</Td>
                  <Td>
                    <Badge tone="active">{user.role}</Badge>
                  </Td>
                  <Td>
                    <Badge tone={user.status === "active" ? "active" : "inactive"}>{user.status}</Badge>
                  </Td>
                  <Td>{user.verified ? "Verified" : "Pending"}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
