from typing_extensions import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm


from app.database.redis import add_jti_to_blacklist
from app.utils import decode_access_token
from app.database.models import Seller


from ..schemas.delivery_partner import DeliveryPartnerCreate, DeliveryPartnerRead, DeliveryPartnerUpdate

from ..dependencies import  DeliveryPartnerServiceDep, SellerServiceDep, DeliveryPartnerDep, SessionDep, get_partner_access_token


router = APIRouter(prefix="/partner", tags=["Delivery Partner"])

### Register a delivery partner
@router.post("/signup", response_model=DeliveryPartnerRead)
async def register_delivery_partner(
    partner: DeliveryPartnerCreate,
    service: DeliveryPartnerServiceDep
    ):

    return await service.add(partner)


### Login the delivery partner
@router.post("/token")
async def login_delivery_partner(
    request_form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: DeliveryPartnerServiceDep,
    ): # insted of receiving email and password as query or path parameters, or creating a schema, we can use Oauth2 password request form to create a truly OAuth@ password flow

    #using this request_form we can access username and password provided by user(our API Client to perfom a login)
    # this request form is just like our request body, which our JSON object, but a request form is strictly, key-value pair, so we cant have nested value inside it 
    
    # AFTER GETTING THE REQUEST FORM, THAT IS THE LOGIN CREDENTIALS, WE CAN VALIDATE THEM AS WELL AGAINST THE DATA IN OUR DATABASE

    


    token = await service.token(request_form.username, request_form.password)

    return {
        "access_token": token,
        "type": "jwt",
    }


### Verify Delivery Partner Email
@router.get("/verify")
async def verify_delivery_partner_email(token: str, service: DeliveryPartnerServiceDep):
    await service.verify_email(token)
    return {"detail": "Account verified"}



### Update the delivery partner
@router.post("/", response_model=DeliveryPartnerRead)
async def update_delivery_partner(
    partner_update: DeliveryPartnerUpdate, # update data
    partner: DeliveryPartnerDep, #logged in partner
    service: DeliveryPartnerServiceDep,
):  
    # Update data with given fields
    update = partner_update.model_dump(exclude_none=True)

    if not update:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            details = "No data provided to update"
        )

    
    return await service.update(
        partner.sqlmodel_update(update)
    )
    


### logout the delivery partner
@router.get("/logout")
async def logout_delivery_partner(
    token_data: Annotated[dict, Depends(get_partner_access_token)],
):  


    await add_jti_to_blacklist(token_data["jti"])

    return {
        "detail": "successfully logged out "
    }
  









# we want to protect the dashboard access to authenticated or only loged in user and for that we need to recieve access token in routehandler, And to do that, we simply need the Oauth2 password bearer and use it as a dependency in our endpoint
# @router.get("/dashboad")
# async def get_dashboard(
#     token: Annotated[str, Depends(oauth2_scheme)],
#     session: SessionDep,
#     ) -> Seller:



#     #valid authenticated user
#     seller = await session.get(Seller, data["user"]["id"])


#     return seller
    # by this we have authenticated user from provided access token, now we can identify them as well from decode data









    # OAuth2PasswordRequestForm is a built-in dependency class in FastAPI that automatically extracts and validates OAuth2 password flow login credentials sent as form data (not JSON)


    # Key Features

    # • Standard Fields: Automatically collects standard OAuth2 fields such as:
	# • username
	# • password
	# • scope / scopes
	# • grant_type
	# • client_id
	# • client_secret


    # • No Manual Parsing: Using form_data: OAuth2PasswordRequestForm = Depends() in a route saves you from declaring individual Form() parameters for username and password.
    # • Swagger UI Compatible: It matches the form-encoded schema required by the OAuth2 specification, making your /token endpoint work out-of-the-box with the "Authorize" button in FastAPI's built-in Swagger UI