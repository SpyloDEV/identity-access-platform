export type OrganizationRole = "owner" | "admin" | "developer" | "support" | "viewer";
export type ApplicationEnvironment = "development" | "staging" | "production";
export type ApplicationStatus = "active" | "inactive";

export type IdentityUser = {
  id: string;
  email: string;
  fullName?: string;
  role: OrganizationRole;
  emailVerified: boolean;
  isActive: boolean;
};

export type Application = {
  id: string;
  name: string;
  clientId: string;
  environment: ApplicationEnvironment;
  status: ApplicationStatus;
};

export type SecurityEvent = {
  id: string;
  eventType: string;
  severity: "info" | "warning" | "critical";
  createdAt: string;
};
