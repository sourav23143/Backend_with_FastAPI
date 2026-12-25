# NOW THAT WE HAVE LEARN HOW TO WORK WITH SQL DATABASES AND OPERATE ON SAME > NOW WE WILL USE THEM FOR OUR API ENDPOINT

# AND TO DO THAT, WE WILL CREATE A CLASS THAT WILL EXPOSE METHODS TO OPERATE WITH OUR DATABASE EASILY.

# I.E CREATE DATA POINTS, READ THEM AND UPDATE THE SAME AS WELL IN THE DATABASE MODULE





from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI
from scalar_fastapi import get_scalar_api_reference

# from .database import Database
from app.api.router import master_router
from app.database.session import create_db_tables
from app.services.notification import NotificationService

# we can use our lifespan handler to create our database table 
# i.e inside of our lifespan handler we will create database table 

@asynccontextmanager
async def lifespan_handler(app: FastAPI):
    await create_db_tables() # calling the function to create database tables when the server is started
    yield
    print("...stopped!")




app = FastAPI(lifespan=lifespan_handler)



app.include_router(master_router)

#db = Database()


# TO LOAD JSON FILE WE WILL USE BUILT IN JSON MODULE TO LOAD AND SAVE THE JSON FILE
# database.py > TO HANDLE OUR JSON DATA

#_________________________________________________________________
# TEST ENDPOINT TO SEND AN EMAIL 

# @app.get("/mail")
# async def send_test_email(tasks: BackgroundTasks):
#     # we don't need to use depends and then provide background tasks, just hint on its type like this and fastapi will provide the same

#     #using which we can create task 
#     tasks.add_task(
#         NotificationService().send_email,
#         recipients= ["souravconnectx@gmail.com"],
#         subject= "Test Mail Comming Through Once",
#         body = "You shouldn't be interested in every body...",
        
#     ) #this take function as first argument a function can be synchronous or asynchronous as well , i.e a plain function or function corroutine and second argument is the arguments to be passed to the function, i.e positional and keyword arguments as well

 

    # return {"detail": "Mail sent successfully!"}


# extra time is added by the send email function, so we can go ahead and run this as background task
# and to so that we can use the background task dependency



@app.get("/scalar", include_in_schema=False)
def get_return_docs():
    # return get_scalar_api_reference( 
    #     openapi_url = app.openapi_url,
    #     title = "Scalar API" 
    # )
    return get_scalar_api_reference(
    openapi_url=app.openapi_url,
    title="Scalar API",
    scalar_js_url="https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.72.0",
)
