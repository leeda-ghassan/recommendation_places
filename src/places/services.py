from uuid import uuid4
from werkzeug.exceptions import (
    BadRequest,
    NotFound,
    Conflict,
    InternalServerError,
    ServiceUnavailable,
)
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
import pycountry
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
        for k in ("created_at", "updated_at"):
            if k in d and getattr(d[k], "isoformat", None):
                try:
                    d[k] = d[k].isoformat()
                except Exception:
                    d[k] = str(d[k])
        return d

    def _validate_country_with_pycountry(self, country_input: str):
        if not country_input:
            return None

        try:
            country = pycountry.countries.lookup(country_input)
        except LookupError:
            raise BadRequest("Invalid country")

        alpha2 = getattr(country, "alpha_2", None) or getattr(country, "alpha2", None)
        name = getattr(country, "name", None) or getattr(country, "common_name", None)

        if not alpha2 and not name:
            raise BadRequest("Invalid country")

        return {"alpha2": alpha2, "name": name or country_input}

    def create_place(self, name, description, user_id, country=None, place_field=None):
        if not name or not user_id:
            raise BadRequest("name and user_id are required")

        country_norm = None
        if country:
            country_data = self._validate_country_with_pycountry(country)
            country_norm = country_data.get("alpha2") if country_data else None

        values = {
            "id": uuid4(),
            "name": name,
            "description": description,
            "user_id": user_id,
            "country": country_norm,
            "place": place_field,
        }

        try:
            created = self.queries.create_place(values)
        except IntegrityError as exc:
            raise Conflict(str(exc))
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))

        return self._sanitize_row(created)

    def get_place_by_id(self, place_id):
        try:
            row = self.queries.get_place(place_id)
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))

        if not row:
            raise NotFound("Place not found")
        return self._sanitize_row(row)

    def list_places(self, filters=None, limit=None, offset=None, order_by=None):
        try:
            rows = self.queries.get_places(filters=filters, limit=limit, offset=offset, order_by=order_by)
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))
        if rows is False:
            return []
        out = []
        for r in rows or []:
            out.append(self._sanitize_row(r))
        return out

    def update_place(self, place_id, data):
        try:
            updated = self.queries.update_place(place_id, data)
        except IntegrityError as exc:
            raise Conflict(str(exc))
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))

        if not updated:
            raise NotFound("Place not found")
        return self._sanitize_row(updated)

    def delete_place(self, place_id):
        try:
            res = self.queries.delete_place(place_id)
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))
        return res

    def list_recommended_for_place(self, place_id, limit=None):
        try:
            rows = self.queries.get_recommended_for_place(place_id, limit=limit)
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))

        if rows is False:
            return []
        return [self._sanitize_row(r) for r in rows]

    def add_recommended(self, name, description, place_id, country=None, place_field=None):
        values = {
            "id": uuid4(),
            "name": name,
            "description": description,
            "place_id": place_id,
            "country": country,
            "place": place_field,
        }
        try:
            created = self.queries.create_recommended(values)
        except IntegrityError as exc:
            raise Conflict(str(exc))
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))
        return self._sanitize_row(created)

    def remove_recommended(self, rec_id):
        try:
            res = self.queries.remove_recommended(rec_id)
        except OperationalError as exc:
            raise ServiceUnavailable(str(exc))
        except SQLAlchemyError as exc:
            raise InternalServerError(str(exc))
        return res