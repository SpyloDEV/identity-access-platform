from pydantic import BaseModel, Field


class OAuthAuthorizeResponse(BaseModel):
    code: str
    redirect_uri: str
    state: str | None = None


class OAuthTokenRequest(BaseModel):
    grant_type: str = "authorization_code"
    code: str
    client_id: str
    client_secret: str
    redirect_uri: str


class OAuthTokenResponse(BaseModel):
    access_token: str
    id_token: str
    token_type: str = "bearer"
    expires_in: int = 1800
    scope: str = Field(default="openid profile email")


class OAuthUserInfo(BaseModel):
    sub: str
    email: str
    name: str | None
    email_verified: bool
