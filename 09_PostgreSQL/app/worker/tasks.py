# to define a tasks > we can give our celery app a name> which we reuse to reference the same later on 

from celery import Celery
from fastapi_mail import FastMail

from app.config import db_settings, notification_settings


fast_mail = FastMail(ConnectionConfig(
            **notification_settings.model_dump(
                exclude=["TWILIO_SID", "TWILIO_AUTH_TOKEN", "TWILIO_NUMBER"]
            ),
            TEMPLATE_FOLDER=TEMPLATES_DIR, # loading template in connection - config
        )
        )

#using the Fast Mail send message function we can send a message that is email (this fn is async fn) > but inside of our celery tasks only synchronus code is allowed > if we use async await keyword inside it will be not supported
# so we will insted use another libaray taht sends email in asynchronus way 

# or we can keep using fast mai package and simply convert this(fast_mail.send_message) to asynchronus version of the same 


app = Celery(
    "api_tasks",
    broker=  db_settings.REDIS_URL(9),   # broker url , i.e our task queue on which we can add a task > celery will  pick that up and assign it to a worker
)



@app.task #to make this function a celery task > all we need to do is decorate it with @app.task decorator > and now we can run the same on the background worker with celery
def send_mail():
    