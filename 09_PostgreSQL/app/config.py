# For reading the env variable from .env file 

# so for it insted of  just loading the file and parsing the env. variable > we can use utility function from pydantic

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

_base_config = SettingsConfigDict(
        env_file="./.env",
        env_ignore_empty=True,
        extra="ignore", #if we have some extra in .env file ignore that (like some custom settings)
    
)



#APP RELATED SETTINGS
class AppSettings(BaseSettings):
    APP_NAME: str = "FastShip"
    APP_DOMAIN: str = "localhost:8000"

class DatabaseSettings(BaseSettings):
    POSTGRES_SERVER: str
    POSTGRES_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str


    REDIS_HOST: str
    REDIS_PORT: str



    
    # by this we have defined our fields, that is the environment variables which we wish to read, 
    # we have to point it to environment file as well , and for it we will use config 

    model_config = _base_config


    # for database connection url, we can add utility method to database setting class
    # @property #if we want to use this postgres_url as an attribute
    # def POSTGRES_URL(self):
    #     return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}" # "postgresql+asyncpg://user:password@host:port/db" > since we want to do asynchronous operation on our database so we have added "asyncpg" driver

    @property
    def POSTGRES_URL(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )

settings = DatabaseSettings() #now we can use it to read our enviromnet variables
# settings.POSTGRES_URL #We can use it as attribute



class SecuritySettings(BaseSettings):

    JWT_SECRET: str
    JWT_ALGORITHM: str

    model_config = _base_config



class NotificationSettings(BaseSettings):

    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_FROM_NAME: str
    MAIL_SERVER: str
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_FROM_NAME: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False  
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    TWILIO_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_NUMBER: str

    model_config = _base_config

app_settings = AppSettings()
db_settings = DatabaseSettings()
security_settings = SecuritySettings()
notification_settings = NotificationSettings()