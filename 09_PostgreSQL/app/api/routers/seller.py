from httpx import request
from pydantic import EmailStr
from regex import TEMPLATE
from typing_extensions import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates


from app.database.redis import add_jti_to_blacklist
from app.core.security import oauth2_scheme_seller
from app.utils import decode_access_token
from app.database.models import Seller
from app.utils import TEMPLATES_DIR
from app.config import app_settings

from ..schemas.seller import SellerCreate, SellerRead

from ..dependencies import  SellerServiceDep, SessionDep, get_seller_access_token


router = APIRouter(prefix="/seller", tags=["Seller"])
templates = Jinja2Templates(TEMPLATES_DIR)

### Register a seller
@router.post("/signup", response_model=SellerRead)
async def register_seller(
    seller: SellerCreate,
    service: SellerServiceDep
    ):

    return await service.add(seller)


### Login the seller
@router.post("/token")
async def login_seller(
    request_form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: SellerServiceDep,
    ): # insted of receiving email and password as query or path parameters, or creating a schema, we can use Oauth2 password request form to create a truly OAuth@ password flow

    #using this request_form we can access username and password provided by user(our API Client to perfom a login)
    # this request form is just like our request body, which our JSON object, but a request form is strictly, key-value pair, so we cant have nested value inside it 
    
    # AFTER GETTING THE REQUEST FORM, THAT IS THE LOGIN CREDENTIALS, WE CAN VALIDATE THEM AS WELL AGAINST THE DATA IN OUR DATABASE

    token = await service.token(request_form.username, request_form.password)

    return {
        "access_token": token,
        "type": "jwt",
    }


### Verify Seller Email
@router.get("/verify")
async def verify_seller_email(token: str, service: SellerServiceDep):
    await service.verify_email(token)
    return {"detail": "Account verified"}


### Email Password Reset Link
@router.get("/forget_password")
async def forgot_password(email: EmailStr, service: SellerServiceDep):
    await service.send_password_reset_link(email, router.prefix)
    
    return {"detail": "Check email for password reset link"}


### Password Reset Form
@router.get("/reset_password_form")
async def get_reset_password_form(request: Request, token: str):

    templates = Jinja2Templates(TEMPLATES_DIR)
    return templates.TemplateResponse(
        request=request,
        name="reset_password.html",
        context={
            "reset_url": f"http://{app_settings.APP_DOMAIN}{router.prefix}/reset_password?token={token}",
        },
    )


### Reset Seller Password
@router.post("/reset_password")
async def reset_password(
    request: Request,
    token: str,
    password: Annotated[str, Form()], # it will be used by fastapi to access the password form data
    service: SellerServiceDep,
):
    # we can recieve new password as well that user will set (we can recieve it either as a request body data or as query parameter(we will recive it as a query parameter > but it will be more secure if we will recive it inside the request body data ))
    is_success = await service.reset_password(token, password)

    # Insted of JSON response we can also respond as HTML pages
    # return {"detail": "Password reset successful"}

    templates = Jinja2Templates(TEMPLATES_DIR)

    return templates.TemplateResponse(
        request=request,
        name="password/reset_password_success.html" if is_success else "password/reset_password_failed.html"
    )




### logout the seller
@router.get("/logout")
async def logout_seller(
    token_data: Annotated[dict, Depends(get_seller_access_token)],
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