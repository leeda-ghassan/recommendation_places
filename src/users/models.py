from uuid import UUID #for later

class UserRequest:
    name: str
    email: str
    password: str

class User:
    id: UUID
    name: str
    email: str
    created_at: str
    updated_at: str

