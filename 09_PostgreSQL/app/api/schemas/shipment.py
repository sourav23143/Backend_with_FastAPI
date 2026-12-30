# CONTAINS ALL THE SCHEMAS RELATED TO SHIPMENT



from datetime import datetime

from pydantic import BaseModel, EmailStr
from sqlmodel import SQLModel, Field
from app.database.models import ShipmentEvent, ShipmentStatus, Seller
from uuid import UUID




#we are repeating the fields, quite lot > so we can use Python inhertance of simple class 

# class BaseShipment(BaseModel):
#     content: str
#     weight: float = Field(le=25)
#     destination: int

class BaseShipment(SQLModel):
    content: str
    weight: float = Field(le=25)
    destination: int




class ShipmentRead(BaseShipment):
    id: UUID
    timeline: list[ShipmentEvent]
    estimated_delivery: datetime

# NOW WE CAN USE THIS IN EVERY OTHER PLACES AS WELL 

class ShipmentCreate(BaseShipment):
    client_contact_email: EmailStr
    client_contact_phone: int | None = Field(default=None)


#we are repeating the fields, quite lot > so we can use Python inhertance of simple class 

class ShipmentUpdate(BaseModel):
    location: int | None = Field(default = None)
    status: ShipmentStatus | None = Field(default=None)
    verification_code: str | None = Field(default=None)
    description: str | None = Field(default=None)
    estimated_delivery: datetime | None = Field(default=None)


class ShipmentReview(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None)