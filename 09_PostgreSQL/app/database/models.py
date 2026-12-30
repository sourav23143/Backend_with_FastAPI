from enum import Enum
from datetime import datetime
from uuid import uuid4, UUID
from pydantic import EmailStr
from sqlmodel import Column, Field, SQLModel, Relationship # which we need to inherit to turn a normal Python class into a SQL model compatible with tables inside of our database
from sqlalchemy.dialects import postgresql 
from sqlalchemy import ARRAY, INTEGER, ForeignKey

class ShipmentStatus(str, Enum): #str makes each enum member a string as well as an enum member.
    placed = "placed"
    transit = "in_transit"
    packed = "packed"
    out_for_delivery = "out_for_delivery"
    delivered = "delivered"
    cancelled = "cancelled"



#______________________________________________________________________________________________

# BY THIS MODEL DEFINATION WE CAN GENERATE THE TABLE INSIDE OUR DATABASE 

#______________________________________________________________________________________________



class Shipment(SQLModel, table=True):
# By default sql model will use class name and convert it lowercase and then use it as our table name 

    # But we can go ahead and define custom one as well > 
    __tablename__ = "shipment"

    
    # id: int = Field(default=None, primary_key=True) # now because primary key is set to True and now if we not provide any id, it will automatically generate a unique id which will be like incrementing to new one
    id: UUID = Field(
        sa_column=Column(
            postgresql.UUID,
            default=uuid4, 
            primary_key=True,)
            )
    created_at: datetime = Field(
        sa_column=Column(
            postgresql.TIMESTAMP,
            default=datetime.now
        )
    )

    client_contact_email: EmailStr | None
    client_conatact_phone: str | None
    
    content: str
    weight: float = Field(le=25, )
    destination: int
    estimated_delivery: datetime  #datetime(year, month, day[, hour[, minute[, second[, microsecond[,tzinfo]]]]])


    timeline: list["ShipmentEvent"] = Relationship(
        back_populates="shipment",
        sa_relationship_kwargs={"lazy": "selectin"}
    )

    #seller_id: int = Field(foreign_key="seller.id") #foreign key which is realeated with seller
    seller_id: UUID = Field(foreign_key="seller.id")

    # if we dont have __tablename__, for defined model name, so by default it will be class name in lower case
    seller: "Seller" = Relationship(
        back_populates="shipments", 
        sa_relationship_kwargs={"lazy": "selectin"})

    delivery_partner_id: UUID = Field(
        foreign_key="delivery_partner.id"
    )
    delivery_partner: "DeliveryPartner" = Relationship(
         back_populates="shipments",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    review: "Review" = Relationship( 
        back_populates="shipment", #back populates the shipment filed on the review
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    @property
    def status(self):
        return self.timeline[-1].status if len(self.timeline) > 0 else None

# BENIFIT OF USING A MODEL LIKE THIS IS NOT TO JUST DEFINE THE TABLE, AS WELL AS USE THIS MODEL TO GET DATA OR SEND DATA TO THE DATABASE AS WELL
# I.E IF WE GET DATA BACK FROM OUR DATABASE SESSION, WE WILL GET IT AS AN INSTANCE OF THIS SHIPMENT CLASS


class ShipmentEvent(SQLModel, table=True):
    __tablename__ ="shipment_event"

    id: UUID = Field(
        sa_column=Column(
            postgresql.UUID,
            default=uuid4, 
            primary_key=True,)
            )

    created_at: datetime = Field(
        sa_column=Column(
            postgresql.TIMESTAMP,
            default=datetime.now
        )
    )

    location: int
    status: ShipmentStatus
    description: str | None = Field(default=None)

    shipment_id: UUID = Field(foreign_key="shipment.id")
    shipment: Shipment = Relationship(
        back_populates="timeline",
        sa_relationship_kwargs={"lazy": "selectin"},
    )
    # also define that back in Shipment Model , i.e we have multiple shipment event that we can related to the shipment, so we can store that as a timeline. i.e list of shipment event 







class User(SQLModel):
    name: str

    email: EmailStr = Field(unique=True)
    email_verified: bool = Field(default=False)
    password_hash: str = Field(exclude=True)









class Seller(User, table = True):

    __tablename__="seller"

    # by default table name will be class name only, so we have not added any table name
    # id: int = Field(default=None, primary_key=True)
    id: UUID = Field(
        sa_column=Column(
            postgresql.UUID,
            default=uuid4, 
            primary_key=True,)
            )

    created_at: datetime = Field(
        sa_column=Column(
            postgresql.TIMESTAMP,
            default=datetime.now
        )
    )



    shipments: list[Shipment] = Relationship(
        back_populates="seller",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    address: str | None = Field(default=None)
    zip_code: int | None = Field(default=None)
    # NOW IF WE GO AHEAD AND RUN THE MIGRATIONS WITH THE CHANGES, WE HAVE MADE, ESPECIALLY ON THE SELLER MODEL, WE WILL GET ERROR, I.E 
    # WE ARE ADDING ADDRESS AND ZIP CODE FILEDS ON THE EXISTING DATA, ALEMBIC GOES AEAHD AND BY DEFAULT SETS IT TO NULL ON THE ONES THAT ARE 
    # ALREADY IN THE TABLE, SO IT WILL RAISE AN ERROR. THAT IS, THESE SHOULD NOT BE NULL, BUT THEY ARE SET TO NULL THAT IS, ON THE EXIXTING DATA.



# NOW WE HAVE ADDED THE SELLER TABLE TO OUR DATABASE, NOW WE CAN GO AHEAD AND RECIEVE THE DATA FOR A NEW SELLER IN THE ENDPOINT



class DeliveryPartner(User, table=True):
    __tablename__ = "delivery_partner"

    id: UUID = Field(
        sa_column=Column(
            postgresql.UUID,
            default=uuid4, 
            primary_key=True,)
            )

    created_at: datetime = Field(
        sa_column=Column(
            postgresql.TIMESTAMP,
            default=datetime.now
        )
    )


    serviceable_zip_codes: list[int] = Field(
        sa_column=Column(ARRAY(INTEGER)),
    )

    max_handling_capacity: int

    shipments: list[Shipment] = Relationship(
        back_populates="delivery_partner",
        sa_relationship_kwargs={"lazy": "selectin"},
    )




    # METHOD TO FIND THE SHIPMENT THAT ARE ACTIVELY HANDLED BY THE DELIVERY PARTNER
    @property
    def active_shipments(self):
        return [
            shipment
            for shipment in self.shipments
            if shipment.status != ShipmentStatus.delivered
            or shipment.status != ShipmentStatus.cancelled
        ]

    # AMOUNT OF SHIPMENT DELIVERY PARTNER CAN HANDLE AT THE MOMENT
    @property
    def current_handling_capacity(self):
        return self.max_handling_capacity - len(self.active_shipments)



# A database model defines the structure and constraints of stored data. A
# database session is a temporary workspace used to query and modify that data.
#
# Key differences:
#
#   Aspect       Database Model                  Database Session
#   ------------ ------------------------------  ------------------------------
#   Purpose      Defines data structure.         Executes queries and transactions.
#   Lifetime     Persistent; evolves with       Temporary; lasts for a unit of
#                schema changes.                work or connection.
#   Scope        Describes database entities.   Holds state for one interaction.
#   Example      The Shipment SQLModel below.    A SQLAlchemy Session instance.
#
# In an ORM, model classes map fields to database tables. A session queries
# model instances, stages changes, and commits transactions. Closing a session
# releases its resources; uncommitted changes are generally rolled back.
                       

class Review(SQLModel, table=True):
    __tablename__="reviews"

    id: UUID = Field(
        sa_column=Column(
            postgresql.UUID,
            default=uuid4, 
            primary_key=True,)
            )

    created_at: datetime = Field(
        sa_column=Column(
            postgresql.TIMESTAMP,
            default=datetime.now
        )
    )

    rating: int = Field(ge=1, le=5)
    comment: str| None = Field(default=None)

    shipment_id: UUID = Field(
        foreign_key="shipment.id"
    )
    shipment: Shipment = Relationship(
        back_populates="review",
        sa_relationship_kwargs={"lazy": "selectin"},
    )



# In SQLModel (which combines SQLAlchemy and Pydantic), this code defines how two database models link to each other.
# Here is what each part does:

# 1. back_populates="review"

# This creates a two-way link between your two models (e.g., Review and Shipment) 
# so they stay in sync automatically in Python memory.
# • It tells SQLModel: "On the Shipment model, there is a matching relationship attribute named review."
# • When you attach a Shipment to a Review (my_review.shipment = my_shipment), 
# SQLModel immediately updates my_shipment.review to point back to my_review without needing a separate database query.



# 2. sa_relationship_kwargs={"lazy": "selectin"}

# sa_relationship_kwargs stands for SQLAlchemy Relationship Keyword Arguments. It lets you pass advanced configuration options directly down to SQLAlchemy's underlying relationship() function.
# Setting {"lazy": "selectin"} changes when and how the related Shipment data is fetched from the database:
# • By default ("select"): SQLAlchemy uses lazy loading. It only fetches the Shipment data when you explicitly access my_review.shipment in your code. In async FastAPI/SQLModel apps, lazy loading often crashes with a MissingGreenlet error.
# • With "selectin": SQLAlchemy uses eager loading. As soon as you query for Review records, it automatically runs a second, optimized SELECT ... WHERE id IN (...) query to grab all the matching Shipment records upfront.

# Summary

# • back_populates keeps the Python objects synchronized on both sides of the relationship.
# • sa_relationship_kwargs={"lazy": "selectin"} forces the database to load the related Shipment automatically alongside the Review (which is essential if you are using async database sessions).