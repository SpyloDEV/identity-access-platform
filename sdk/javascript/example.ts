type PolicyContext = Record<string, unknown>;

class IdentityClient {
  constructor(
    private readonly apiUrl: string,
    private readonly apiKey: string,
  ) {}

  async getCurrentUser(accessToken: string) {
    return this.get("/auth/me", accessToken);
  }

  async evaluatePolicy(
    accessToken: string,
    organizationId: string,
    action: string,
    context: PolicyContext = {},
  ) {
    return this.post(
      "/security/policies/evaluate",
      { organization_id: organizationId, action, context },
      accessToken,
    );
  }

  async checkPermission(accessToken: string, organizationId: string, permission: string) {
    const result = await this.evaluatePolicy(accessToken, organizationId, "permission:check", {
      permission,
    });
    return Boolean(result.allowed);
  }

  private async get(path: string, accessToken?: string) {
    return this.request("GET", path, undefined, accessToken);
  }

  private async post(path: string, payload: unknown, accessToken?: string) {
    return this.request("POST", path, payload, accessToken);
  }

  private async request(method: string, path: string, payload?: unknown, accessToken?: string) {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      "X-API-Key": this.apiKey,
    };
    if (accessToken) {
      headers.Authorization = `Bearer ${accessToken}`;
    }
    try {
      const response = await fetch(`${this.apiUrl.replace(/\/$/, "")}${path}`, {
        method,
        headers,
        body: payload ? JSON.stringify(payload) : undefined,
      });
      if (!response.ok) {
        return { available: false, status: response.status };
      }
      return response.json();
    } catch (error) {
      return { available: false, error: error instanceof Error ? error.message : "offline" };
    }
  }
}

const client = new IdentityClient("http://localhost:8000/api/v1", "iap_demo_secret_key");

void client.checkPermission("jwt_access_token", "org_123", "users:read");
