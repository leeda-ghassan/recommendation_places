from uuid import UUID
class PlaceRequest:
    name: str
    description: str
    country: str
    place: str
    user_id: UUID
class Place:
    id: UUID
    name: str
    description: str
    country: str
    place: str
    user_id: UUID