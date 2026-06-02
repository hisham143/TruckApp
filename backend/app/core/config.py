from pydantic import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Grub Reward Hub"
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/grub"
    SECRET_KEY: str = "CHANGE_ME"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""
    FIREBASE_CREDENTIALS_PATH: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_SMS: str = ""
    TWILIO_FROM_WHATSAPP: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
