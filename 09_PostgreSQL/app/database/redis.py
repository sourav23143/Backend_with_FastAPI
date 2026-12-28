# here we will store redis related connection code

from uuid import UUID

from redis.asyncio import Redis
from app.config import db_settings


# Redis(
#     host=db_settings.REDIS_HOST,
#     port= db_settings.REDIS_PORT,
#     db=0,
# )

_token_blacklist = Redis(
    host=db_settings.REDIS_HOST,
    port=db_settings.REDIS_PORT,
    db=0,
)

# new database with new index for saving verification code
_shipment_verification_codes = Redis(
    host=db_settings.REDIS_HOST,
    port=db_settings.REDIS_PORT,
    db=1,
    decode_responses=True # response are decoded by default
)

async def add_jti_to_blacklist(jti: str):
    await _token_blacklist.set(jti, "blacklisted") #key , value    #adding the jti to blacklist  


async def is_jti_blacklisted(jti: str) -> bool:
    return await _token_blacklist.exists(jti) #check if that jti exist in blacklisted 

async def add_shipment_verification_code(id: UUID, code: int):
    await _shipment_verification_codes.set(str(id), code) # setting up new key value pair > i.e shipment id to code value
# whenever we add any data to our database > it will encoded in bytes and stored as that > and when we get back it need to be decoded as well 


async def get_shipment_verification_code(id: UUID) -> str:
    return str(await _shipment_verification_codes.get(str(id))) # by this we sure that we are getting a string datatype from the database