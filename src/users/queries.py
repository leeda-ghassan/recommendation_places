from sqlalchemy import select, insert, update, delete, and_
from src.users.models import UsersModel, PlacesModel, FavoritesModel
from src.database.execute import DBClient
from src.users.schema import users


class UsersQueries:
    def __init__(self):
        self.db_client = DBClient()

    def login(self, email, password):
        query = users.select().where(users.c.email == email)
        row = self.db_client.execute_one(query)
        if not row:
            return None, "no users found"
        return row, None

    def get_user(self, user_id):
        query = users.select().where(users.c.id == user_id)
        return self.db_client.execute_one(query)

    def get_user_by_email(self, email):
        query = select(users).where(users.c.email == email)
        return self.db_client.execute_one(query)


    def create_user(self, values):
        query = insert(users).values(
            id=values.get("id"),
            name=values.get("name"),
            email=values.get("email"),
            password_hash=values.get("password_hash"),
            role=values.get("role", "user"),
        ).returning(users)
        return self.db_client.execute_commit(query)

    def create_favorite(self, values):
        query = insert(self.Favorites).values(
            id=values.get("id"),
            user_id=values.get("user_id"),
            places_id=values.get("places_id"),
        ).returning(self.Favorites)
        return self.db_client.execute_commit(query)


    def update_user(self, user_id, data):
        values = {}
        for key in ("name", "email", "role", "password_hash"):
            if key in data:
                values[key] = data[key]

        query = update(users).where(users.c.id == user_id).values(**values).returning(users)
        return self.db_client.execute_commit(query)

    def remove_favorite(self, user_id, place_id):
        query = delete(self.Favorites).where(
            and_(self.Favorites.c.user_id == user_id, self.Favorites.c.places_id == place_id)
        )
        return self.db_client.execute_all(query)

    def get_favorites_rows_for_user(self, user_id, limit=None, offset=None):
        query = select(self.Favorites).where(self.Favorites.c.user_id == user_id)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db_client.execute_all(query)

    def get_favorite_places_for_user(self, user_id, limit=None, offset=None):
        query = select(self.Places).select_from(
            self.Favorites.join(self.Places, self.Favorites.c.places_id == self.Places.c.id)
        ).where(self.Favorites.c.user_id == user_id)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db_client.execute_all(query)

    def get_places_owned_by_user(self, user_id, limit=None, offset=None):
        query = select(self.Places).where(self.Places.c.user_id == user_id)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return self.db_client.execute_all(query)