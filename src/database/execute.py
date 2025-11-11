from src.database.connection import get_engine
from sqlalchemy.exc import IntegrityError, OperationalError
from flask import abort


class DBClient:
    def __init__(self, engine=None):
        self.engine = engine or get_engine()

    def _prepare(self, query):
        return query

    def execute_all(self, query):
        q = self._prepare(query)
        try:
            with self.engine.begin() as conn:
                result = conn.execute(q)

                if result.returns_rows:
                    rows = result.mappings().all()
                    if not rows:
                        return False
                    return [dict(row) for row in rows]

                return True

        except IntegrityError as e:
            detail = f"Database integrity constraint violated: {str(e)}."
            abort(409, description=detail)
        except OperationalError as e:
            detail = f"Unexpected database error: {str(e)}"
            abort(500, description=detail)
        except Exception as e:
            detail = f"Unexpected error: {str(e)}"
            abort(500, description=detail)

    def execute_one(self, query):
        q = self._prepare(query)
        try:
            with self.engine.begin() as conn:
                result = conn.execute(q)

                if result.returns_rows:
                    row = result.mappings().first()
                    if not row:
                        return None
                    return dict(row)

                return None

        except IntegrityError as e:
            detail = f"Database integrity constraint violated: {str(e)}."
            abort(409, description=detail)
        except OperationalError as e:
            detail = f"Unexpected database error: {str(e)}"
            abort(500, description=detail)
        except Exception as e:
            detail = f"Unexpected error: {str(e)}"
            abort(500, description=detail)