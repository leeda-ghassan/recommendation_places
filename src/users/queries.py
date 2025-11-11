from uuid import UUID
from sqlalchemy import select, insert, update, delete, and_
from src.database.execute import DBClient
from src.users.schema import users, favorites, places


def _ensure_uuid(val):
    if val is None:
        return None
    if isinstance(val, UUID):
        return val
    if isinstance(val, str):
        try:
            return UUID(val)
        except Exception:
            return val
    return val


class UsersQueries:
    def __init__(self):
        self.db = DBClient()
        self.users = users
        self.favorites = favorites
        self.places = places

    def login(self, email, password):
        query = select(self.users).where(self.users.c.email == email)
        row = self.db.execute_one(query)
        if not row:
            return None, "no users found"
        return row, None

    def get_user(self, user_id):
        user_id_val = _ensure_uuid(user_id)
        query = select(self.users).where(self.users.c.id == user_id_val)
        return self.db.execute_one(query)

    def get_user_by_email(self, email):
        query = select(self.users).where(self.users.c.email == email)
        return self.db.execute_one(query)

    def get_user_by_name(self, name):
        query = select(self.users).where(self.users.c.name == name)
        return self.db.execute_one(query)

    def create_user(self, values):
        query = insert(self.users).values(
            id=values.get("id"),
            name=values.get("name"),
            email=values.get("email"),
            password_hash=values.get("password_hash"),
            role=values.get("role", "user"),
        ).returning(self.users)
        return self.db.execute_commit(query)

    def create_favorite(self, values):
        query = insert(self.favorites).values(
            id=values.get("id"),
            user_id=values.get("user_id"),
            places_id=values.get("places_id"),
        ).returning(self.favorites)
        return self.db.execute_commit(query)

    def update_user(self, user_id, data):
        user_id_val = _ensure_uuid(user_id)
        values = {}
        for key in ("name", "email", "role", "password_hash"):
            if key in data:
                values[key] = data[key]

        query = update(self.users).where(self.users.c.id == user_id_val).values(**values).returning(self.users)
        return self.db.execute_commit(query)

    def remove_favorite(self, user_id, place_id):
        user_id_val = _ensure_uuid(user_id)
        place_id_val = _ensure_uuid(place_id)
        query = delete(self.favorites).where(
            and_(self.favorites.c.user_id == user_id_val, self.favorites.c.places_id == place_id_val)
        )
        return self.db.execute_all(query)

    def get_favorites_rows_for_user(self, user_id, limit=None, offset=None):
        user_id_val = _ensure_uuid(user_id)
        query = select(self.favorites).where(self.favorites.c.user_id == user_id_val)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db.execute_all(query)

    def get_favorite_places_for_user(self, user_id, limit=None, offset=None):
        user_id_val = _ensure_uuid(user_id)
        query = select(self.places).select_from(
            self.favorites.join(self.places, self.favorites.c.places_id == self.places.c.id)
        ).where(self.favorites.c.user_id == user_id_val)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db.execute_all(query)

    def get_places_owned_by_user(self, user_id, limit=None, offset=None):
        user_id_val = _ensure_uuid(user_id)
        query = select(self.places).where(self.places.c.user_id == user_id_val)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db.execute_all(query)