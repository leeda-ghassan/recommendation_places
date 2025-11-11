from uuid import UUID, uuid4
from typing import Optional, Dict, Any
from sqlalchemy import select, insert, update, delete, and_, or_
from src.database.execute import places as PlacesModel, recommended as RecommendedModel, DBClient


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


class PlacesQueries:
    def __init__(self):
        self.Places = PlacesModel
        self.Recommended = RecommendedModel
        self.db = DBClient()

    def get_place(self, place_id):
        place_id_val = _ensure_uuid(place_id)
        query = select(self.Places).where(self.Places.c.id == place_id_val)
        return self.db.execute_one(query)

    def get_places(self, filters: Optional[Dict[str, Any]] = None, limit: Optional[int] = None,
                   offset: Optional[int] = None, order_by: Optional[str] = None):
        query = select(self.Places)
        where = []

        if filters:
            name = filters.get("name")
            country = filters.get("country")
            place_field = filters.get("place")
            user_id = filters.get("user_id")
            q = filters.get("q")

            if name:
                where.append(self.Places.c.name.ilike(f"%{name}%"))
            if q:
                where.append(or_(
                    self.Places.c.name.ilike(f"%{q}%"),
                    self.Places.c.description.ilike(f"%{q}%")
                ))
            if country:
                where.append(self.Places.c.country == country)
            if place_field:
                where.append(self.Places.c.place.ilike(f"%{place_field}%"))
            if user_id:
                user_id_val = _ensure_uuid(user_id)
                where.append(self.Places.c.user_id == user_id_val)

        if where:
            query = query.where(and_(*where))

        if order_by:
            if isinstance(order_by, str):
                if order_by.startswith("-"):
                    col = getattr(self.Places.c, order_by[1:], None)
                    if col is not None:
                        query = query.order_by(col.desc())
                else:
                    col = getattr(self.Places.c, order_by, None)
                    if col is not None:
                        query = query.order_by(col.asc())

        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)

        return self.db.execute_all(query)

    def create_place(self, values: Dict[str, Any]):
        incoming_id = values.get("id")
        if incoming_id is None:
            generated_id = str(uuid4())
        else:
            incoming_uuid = _ensure_uuid(incoming_id)
            generated_id = str(incoming_uuid) if isinstance(incoming_uuid, UUID) else incoming_id

        query = insert(self.Places).values(
            id=generated_id,
            name=values.get("name"),
            description=values.get("description"),
            user_id=str(_ensure_uuid(values.get("user_id"))) if values.get("user_id") is not None else None,
            country=values.get("country"),
            place=values.get("place"),
        ).returning(self.Places)
        return self.db.execute_commit(query)

    def update_place(self, place_id, data: Dict[str, Any]):
        place_id_val = _ensure_uuid(place_id)
        values = {}
        for key in ("name", "description", "country", "place", "user_id"):
            if key in data:
                if key == "user_id":
                    values[key] = str(_ensure_uuid(data[key])) if data[key] is not None else None
                else:
                    values[key] = data[key]
        query = update(self.Places).where(self.Places.c.id == place_id_val).values(**values).returning(self.Places)
        return self.db.execute_commit(query)

    def delete_place(self, place_id):
        place_id_val = _ensure_uuid(place_id)
        query = delete(self.Places).where(self.Places.c.id == place_id_val)
        return self.db.execute_all(query)

    def get_recommended_for_place(self, place_id, limit: Optional[int] = None):
        place_id_val = _ensure_uuid(place_id)
        query = select(self.Recommended).where(self.Recommended.c.place_id == place_id_val)
        if limit:
            query = query.limit(limit)
        return self.db.execute_all(query)

    def create_recommended(self, values: Dict[str, Any]):
        incoming_id = values.get("id")
        if incoming_id is None:
            generated_id = str(uuid4())
        else:
            incoming_uuid = _ensure_uuid(incoming_id)
            generated_id = str(incoming_uuid) if isinstance(incoming_uuid, UUID) else incoming_id

        query = insert(self.Recommended).values(
            id=generated_id,
            name=values.get("name"),
            description=values.get("description"),
            place_id=str(_ensure_uuid(values.get("place_id"))) if values.get("place_id") is not None else None,
            country=values.get("country"),
            place=values.get("place"),
        ).returning(self.Recommended)
        return self.db.execute_commit(query)

    def remove_recommended(self, rec_id):
        rec_id_val = _ensure_uuid(rec_id)
        query = delete(self.Recommended).where(self.Recommended.c.id == rec_id_val)
        return self.db.execute_all(query)