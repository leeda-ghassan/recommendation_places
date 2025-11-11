from uuid import uuid4
from src.places.queries import PlacesQueries

class PlacesService:
    def __init__(self):
        self.queries = PlacesQueries()

    def _sanitize_row(self, row):
        if not row:
            return None
        try:
            d = dict(row)
        except Exception:
            d = {k: row[k] for k in row.keys()}
        if "id" in d and d["id"] is not None:
            d["id"] = str(d["id"])
        if "user_id" in d and d["user_id"] is not None:
            d["user_id"] = str(d["user_id"])
        for k in ("created_at", "updated_at"):
            if k in d and getattr(d[k], "isoformat", None):
                try:
                    d[k] = d[k].isoformat()
                except Exception:
                    d[k] = str(d[k])
        return d

    def get_place(self, place_id):
        row = self.queries.get_place(place_id)
        return self._sanitize_row(row)

    def list_places_owned(self, user_id, limit=None, offset=None):
        rows = self.queries.get_places(filters={"user_id": user_id}, limit=limit, offset=offset)
        out = []
        for r in rows or []:
            out.append(self._sanitize_row(r))
        return out

    def create_place(self, values):
        if "id" not in values or not values.get("id"):
            values["id"] = str(uuid4())
        if values.get("user_id") is not None:
            values["user_id"] = str(values["user_id"])
        row = self.queries.create_place(values)
        return self._sanitize_row(row)

    def update_place(self, place_id, data):
        if "user_id" in data and data["user_id"] is not None:
            data["user_id"] = str(data["user_id"])
        row = self.queries.update_place(place_id, data)
        return self._sanitize_row(row)

    def delete_place(self, place_id):
        return self.queries.delete_place(place_id)