import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const logs = [
  "[10:42:01] event=login_success app=admin-dashboard user=owner@identity.local",
  "[10:42:07] policy=production_app_changes_require_admin result=allowed actor=owner",
  "[10:42:11] session_revoked device=Chrome-on-Windows scope=other_sessions",
  "[10:42:18] api_key_rotated app=customer-api prefix=iap_prod_84",
];

export function LiveLogViewer() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Security Event Stream</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border bg-slate-950 p-4 font-mono text-xs text-cyan-100">
          {logs.map((line) => (
            <p key={line} className="py-1">
              {line}
            </p>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
