import { useQuery } from "@tanstack/react-query";

export function useDashboardData() {
  return useQuery({
    queryKey: ["identity-dashboard"],
    queryFn: async () => ({
      kpis: [
        { label: "Total users", value: "18.4k", delta: "+8.2%" },
        { label: "Active sessions", value: "6,812", delta: "+14%" },
        { label: "Failed logins", value: "42", delta: "-11%" },
        { label: "API keys", value: "214", delta: "+19" },
      ],
      activity: [
        "production app admin-dashboard rotated OAuth client secret",
        "owner role updated with api_keys:manage permission",
        "suspicious_login_detected warning triggered for 203.0.113.41",
        "viewer session revoked from inactive device",
      ],
    }),
  });
}
