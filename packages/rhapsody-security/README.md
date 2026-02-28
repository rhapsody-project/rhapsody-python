Rhapsody Security
=================

Rhapsody Security is a framework-agnostic security core designed for Python web
applications. It provides interfaces and reference implementations for common
security patterns without re-implementing proven libraries.

Design Goals
------------
- Small core with pluggable adapters for frameworks (FastAPI, Flask, etc.).
- Use best-in-class libraries where they already exist.
- Provide interfaces, policies, and helpers you can extend.
- Keep authentication, authorization, and token handling consistent across apps.

Installation
------------
```bash
# Core only
uv add rhapsody-security

# JWT, password hashing, and MFA
uv add "rhapsody-security[jwt,password,mfa]"

# OIDC/SSO or SAML integrations (optional)
uv add "rhapsody-security[oidc,saml]"
```

Core Concepts
-------------
- **Identity**: A normalized user object that can carry roles, permissions, and
  additional attributes.
- **Authenticators**: Pluggable components that authenticate credentials.
- **Token managers**: JWT creation/validation and refresh token handling.
- **RBAC**: Simple role/permission checks.
- **MFA**: Provider interfaces for adding multi-factor requirements.
- **Social/SSO**: Interfaces for OAuth/OIDC/SAML providers.

Password Authentication
-----------------------
Use the `PasswordAuthenticator` with a `UserStore` and a `PasswordHasher`.

```python
from rhapsody_security.auth import AuthenticationManager, PasswordAuthenticator, UserRecord
from rhapsody_security.credentials import UsernamePasswordCredentials
from rhapsody_security.passwords import PasslibPasswordHasher, Pbkdf2PasswordHasher

class UserStore:
    def __init__(self, users):
        self._users = users

    def get_by_username(self, username):
        return self._users.get(username)

hasher = PasslibPasswordHasher()
# or: hasher = Pbkdf2PasswordHasher()

user_store = UserStore({
    "aria": UserRecord(
        id="user-1",
        username="aria",
        password_hash=hasher.hash("secret"),
        roles=("user",),
    )
})

manager = AuthenticationManager([
    PasswordAuthenticator(user_store, hasher),
])

creds = UsernamePasswordCredentials(username="aria", password="secret")
result = manager.authenticate(creds)
```

JWT Tokens
----------
Use `JoseJwtManager` to issue and validate tokens.

```python
from rhapsody_security.jwt import JoseJwtManager, JwtSettings
from rhapsody_security.identity import Identity

settings = JwtSettings(
    secret="super-secret",
    issuer="rhapsody",
    audience="api",
    expires_in=3600,
)
manager = JoseJwtManager(settings)

identity = Identity(id="user-1", username="aria", roles=("user",))
access_token = manager.create_token(identity, extra_claims={"username": "aria"})

payload = manager.decode(access_token)
user = manager.get_identity_from_payload(payload)
```

Refresh Tokens
--------------
Use `RefreshTokenStore` to persist refresh tokens (memory, DB, Redis, etc.).

```python
from rhapsody_security.jwt import JoseJwtManager, JwtSettings
from rhapsody_security.tokens import InMemoryRefreshTokenStore

store = InMemoryRefreshTokenStore()
manager = JoseJwtManager(JwtSettings(secret="secret"), refresh_token_store=store)
refresh = manager.create_refresh_token(identity_id="user-1")
```

MFA (TOTP)
----------
Use the `TotpProvider` to enroll and verify MFA codes.

```python
from rhapsody_security.mfa import TotpProvider

provider = TotpProvider(issuer="Lorecall")

# Enrollment
enrollment = provider.enroll(account_name="aria@example.com")
print(enrollment.provisioning_uri)

# Verification
is_valid = provider.verify(enrollment.secret, code="123456")
```

Login Method Policy
-------------------
Use `LoginMethodPolicy` to enforce MFA before adding new login methods.

```python
from rhapsody_security.login import LoginMethodInfo, LoginMethodPolicy, LoginMethodType

policy = LoginMethodPolicy(require_mfa_for_multiple=True)
existing = [LoginMethodInfo(LoginMethodType.social, provider="google")]

policy.enforce(existing_methods=existing, mfa_enabled=False)
# Raises AuthorizationError until MFA is enabled.
```

Social Logins (OAuth/OIDC)
--------------------------
Rhapsody Security defines the interfaces so you can plug in providers.

```python
from rhapsody_security.social import SocialProvider, SocialProfile, SocialTokens

class GoogleProvider:
    name = "google"

    def exchange_code(self, code: str, redirect_uri: str | None = None) -> SocialTokens:
        # Use Authlib or another OAuth library here.
        return SocialTokens(access_token="...", id_token="...")

    def get_profile(self, tokens: SocialTokens) -> SocialProfile:
        return SocialProfile(
            provider=self.name,
            subject="google-subject",
            email="aria@example.com",
            name="Aria",
        )
```

SSO and SAML
------------
SSO and SAML interfaces are available so you can plug in enterprise providers.

```python
from rhapsody_security.sso import SsoProvider
from rhapsody_security.saml import SamlServiceProvider
```

Middleware Adapters
-------------------
Use the ASGI or WSGI middleware to attach authentication results to requests.

```python
from rhapsody_security.auth import AuthenticationManager
from rhapsody_security.middleware.asgi import AuthenticationMiddleware

app = AuthenticationMiddleware(app, AuthenticationManager([...]))
```

RBAC Helpers
------------
```python
from rhapsody_security.rbac import Permission, Role, RoleRegistry, SimpleRBAC

roles = RoleRegistry([
    Role("admin", permissions=(Permission("users:manage"),)),
])
rbac = SimpleRBAC(roles)

result = rbac.is_allowed(user_identity, Permission("users:manage"))
```

Extending the Core
------------------
- Implement `UserStore` and `RefreshTokenStore` for your database.
- Add OAuth/OIDC providers via `SocialProvider` or `SsoProvider`.
- Add additional MFA methods by implementing `MfaProvider`.
