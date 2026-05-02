import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const permissions = [
  "users:read",
  "users:write",
  "roles:manage",
  "apps:manage",
  "api_keys:manage",
  "audit_logs:read",
  "security_events:read",
  "sessions:manage",
  "analytics:read",
];

const roles = ["owner", "admin", "developer", "support", "viewer"];

export default function PermissionsPage() {
  return (
    <DashboardShell
      title="Permission Matrix"
      description="Review how RBAC permissions map to default and custom roles before assigning production access."
    >
      <Card>
        <CardHeader>
          <CardTitle>RBAC Matrix</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid min-w-[760px] grid-cols-[220px_repeat(5,1fr)] overflow-x-auto text-sm">
            <div className="border-b p-3 text-xs font-medium uppercase text-muted-foreground">Permission</div>
            {roles.map((role) => (
              <div key={role} className="border-b p-3 text-xs font-medium uppercase text-muted-foreground">
                {role}
              </div>
            ))}
            {permissions.map((permission) => (
              <div key={permission} className="contents">
                <div className="border-b p-3 font-mono text-muted-foreground">{permission}</div>
                {roles.map((role, index) => (
                  <div key={`${permission}-${role}`} className="border-b p-3">
                    <Badge tone={index <= 1 || permission.endsWith("read") ? "active" : "inactive"}>
                      {index <= 1 || permission.endsWith("read") ? "granted" : "limited"}
                    </Badge>
                  </div>
                ))}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
