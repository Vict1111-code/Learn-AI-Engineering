"""Who is calling, and may they use the platform?

Authentication: a Supabase access token, verified locally against the project's public signing keys.
Authorization: the token's email must be an owner (OWNER_EMAILS) or in the members table. It is looked up on every
request, so removing someone takes effect at once instead of when their token expires.

The email claim is safe to rely on only while the Supabase project requires email confirmation.
user_metadata is never used: users can edit it themselves.
"""
from __future__ import annotations

from dataclasses import dataclass

import jwt
from sqlalchemy.orm import Session

from ..models import Member


class AuthError(Exception):
    def __init__(self, message: str, status: int = 401):
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class User:
    id: str
    email: str | None
    role: str  # "owner" or "member"

    @property
    def is_owner(self) -> bool:
        return self.role == "owner"


LOCAL_USER = User(id="local", email=None, role="owner")


class SupabaseVerifier:
    def __init__(self, supabase_url: str, jwks_client=None):
        self.issuer = f"{supabase_url}/auth/v1"
        self.jwks = jwks_client or jwt.PyJWKClient(f"{self.issuer}/.well-known/jwks.json", lifespan=600, timeout=10)

    def claims(self, token: str) -> dict:
        try:
            key = self.jwks.get_signing_key_from_jwt(token)
            # Asymmetric algorithms only: accepting HS256 here would let a public key be used as a shared secret.
            return jwt.decode(token, key.key, algorithms=["ES256", "RS256"], audience="authenticated",
                              issuer=self.issuer, leeway=10, options={"require": ["exp", "sub", "aud", "iss"]})
        except jwt.PyJWKClientConnectionError as e:
            raise AuthError("Sign-in service is unreachable. Try again in a moment.", 503) from e
        except jwt.PyJWTError as e:
            raise AuthError("Your session is invalid or has expired. Sign in again.") from e


def authorize(claims: dict, db: Session, owner_emails: frozenset[str]) -> User:
    email = (claims.get("email") or "").strip().lower()
    if not email or claims.get("is_anonymous"):
        raise AuthError("This account has no verified email address.", 403)
    if email in owner_emails:
        return User(claims["sub"], email, "owner")
    if db.get(Member, email):
        return User(claims["sub"], email, "member")
    raise AuthError(f"{email} has not been invited to this platform. Ask the owner to add you.", 403)
