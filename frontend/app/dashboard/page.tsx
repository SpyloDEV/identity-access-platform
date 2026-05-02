import { DashboardOverview } from "@/components/dashboard/dashboard-overview";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Button } from "@/components/ui/button";

export default function DashboardPage() {
  return (
    <DashboardShell
      title="Identity Control Center"
      description="Monitor authentication, tenant access, OAuth clients, API keys, sessions, security events, and policy health from one platform console."
      action={<Button>Review policies</Button>}
    >
      <DashboardOverview />
    </DashboardShell>
  );
}
