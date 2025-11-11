from uuid import uuid4
import bcrypt
from sqlalchemy.exc import IntegrityError, OperationalError
from flask import abort
from src.users.queries import UsersQueries
from src.users.models import UserRequest

def hash_password(password: str, rounds: int = 12) -> str:
    if isinstance(password, str):
        password = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=rounds)
    hashed = bcrypt.hashpw(password, salt)
    return hashed.decode("utf-8") if isinstance(hashed, bytes) else str(hashed)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if isinstance(plain_password, str):
        plain_password = plain_password.encode("utf-8")
    if isinstance(hashed_password, str):
        hashed_password = hashed_password.encode("utf-8")
    try:
        return bcrypt.checkpw(plain_password, hashed_password)
    except ValueError:
        return False

class UsersService:
    def __init__(self):
        self.queries = UsersQueries()

    def _sanitize_row(self, row):
        if not row:
            return None
        try:
            data = dict(row)
        except Exception:
            data = {k: row[k] for k in row.keys()}
        data.pop("password_hash", None)
        if "id" in data and data["id"] is not None:
            data["id"] = str(data["id"])
        for k in ("created_at", "updated_at"):
            if k in data and getattr(data[k], "isoformat", None):
                try:
                    data[k] = data[k].isoformat()
                except Exception:
                    data[k] = str(data[k])
        return data

    def register_user(self, user_req):
        if hasattr(user_req, "dict"):
            data = user_req.dict(exclude_unset=True)
        elif isinstance(user_req, dict):
            data = user_req.copy()
        else:
            data = dict(getattr(user_req, "__dict__", {}))

        password = data.pop("password", None)
        if not password:
            abort(400, description="password required")

        hashed = hash_password(password)

        values = {
            "id": str(uuid4()),
            "name": data.get("name"),
            "email": data.get("email"),
            "password_hash": hashed,
            "role": data.get("role", "user"),
        }

        try:
            row = self.queries.create_user(values)
        except IntegrityError as exc:
            abort(409, description=f"Integrity error: {str(exc)}")
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")
        except Exception as exc:
            abort(500, description=f"Unexpected error: {str(exc)}")

        return self._sanitize_row(row)

    def authenticate_user(self, identifier, password):
        if not identifier or not password:
            abort(400, description="identifier and password are required")

        try:
            row = self.queries.get_user_by_email(identifier)
        except OperationalError:
            abort(500, description="Database error")

        if not row:
            try:
                row = self.queries.get_user_by_name(identifier)
            except OperationalError:
                abort(500, description="Database error")

        if not row:
            abort(401, description="Invalid credentials")

        try:
            stored_hash = row.get("password_hash") if hasattr(row, "get") else row["password_hash"]
        except Exception:
            abort(500, description="Malformed user record")

        if not stored_hash or not verify_password(password, stored_hash):
            abort(401, description="Invalid credentials")

        return self._sanitize_row(row)

    def get_user_by_id(self, user_id):
        try:
            row = self.queries.get_user(user_id)
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")

        if not row:
            abort(404, description="User not found")
        return self._sanitize_row(row)

    def add_favorite(self, user_id, place_id):
        values = {"id": str(uuid4()), "user_id": str(user_id), "places_id": str(place_id)}
        try:
            fav_row = self.queries.create_favorite(values)
        except IntegrityError as exc:
            abort(409, description=f"Integrity error: {str(exc)}")
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")
        except Exception as exc:
            abort(500, description=f"Unexpected error: {str(exc)}")

        return self._sanitize_row(fav_row)

    def remove_favorite(self, user_id, place_id):
        try:
            result = self.queries.remove_favorite(user_id, place_id)
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")
        except Exception as exc:
            abort(500, description=f"Unexpected error: {str(exc)}")
        return result

    def list_favorite_places(self, user_id, limit=None, offset=None):
        try:
            rows = self.queries.get_favorite_places_for_user(user_id, limit=limit, offset=offset)
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")
        out = []
        for r in rows or []:
            try:
                d = dict(r)
            except Exception:
                d = {k: r[k] for k in r.keys()}
            if "id" in d and d["id"] is not None:
                d["id"] = str(d["id"])
            for k in ("created_at", "updated_at"):
                if k in d and getattr(d[k], "isoformat", None):
                    try:
                        d[k] = d[k].isoformat()
                    except Exception:
                        d[k] = str(d[k])
            out.append(d)
        return out

    def list_places_owned(self, user_id, limit=None, offset=None):
        try:
            rows = self.queries.get_places_owned_by_user(user_id, limit=limit, offset=offset)
        except OperationalError as exc:
            abort(500, description=f"Database error: {str(exc)}")
        out = []
        for r in rows or []:
            try:
                d = dict(r)
            except Exception:
                d = {k: r[k] for k in r.keys()}
            if "id" in d and d["id"] is not None:
                d["id"] = str(d["id"])
            for k in ("created_at", "updated_at"):
                if k in d and getattr(d[k], "isoformat", None):
                    try:
                        d[k] = d[k].isoformat()
                    except Exception:
                        d[k] = str(d[k])
            out.append(d)
        return out