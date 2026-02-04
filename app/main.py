from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.driver import auth as driver_auth, users as driver_users, onboarding as driver_onboarding, files as driver_files, subscriptions as driver_subscriptions, partner_ids as driver_partner_ids
from app.api.v1.partner import auth as partner_auth, users as partner_users, onboarding as partner_onboarding, files as partner_files
from app.api.v1 import gigs, app_config

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
# Driver Routes
app.include_router(driver_auth.router, prefix=f"{settings.API_V1_STR}/driver/auth", tags=["Driver Auth"])
app.include_router(driver_users.router, prefix=f"{settings.API_V1_STR}/driver/users", tags=["Driver Users"])
app.include_router(driver_onboarding.router, prefix=f"{settings.API_V1_STR}/driver/onboarding", tags=["Driver Onboarding"])
app.include_router(driver_files.router, prefix=f"{settings.API_V1_STR}/driver/files", tags=["Driver Files"])
app.include_router(driver_subscriptions.router, prefix=f"{settings.API_V1_STR}/driver/subscriptions", tags=["Driver Subscriptions"])
app.include_router(driver_partner_ids.router, prefix=f"{settings.API_V1_STR}/driver/partner-ids", tags=["Driver Partner IDs"])

# Partner Routes
app.include_router(partner_auth.router, prefix=f"{settings.API_V1_STR}/partner/auth", tags=["Partner Auth"])
app.include_router(partner_users.router, prefix=f"{settings.API_V1_STR}/partner/users", tags=["Partner Users"])
app.include_router(partner_onboarding.router, prefix=f"{settings.API_V1_STR}/partner/onboarding", tags=["Partner Onboarding"])
app.include_router(partner_files.router, prefix=f"{settings.API_V1_STR}/partner/files", tags=["Partner Files"])

# Global Routes
app.include_router(gigs.router, prefix=f"{settings.API_V1_STR}/gigs", tags=["Gigs"])
app.include_router(app_config.router, prefix=f"{settings.API_V1_STR}/config", tags=["Config"])

@app.get("/")
def root():
    return {"message": "Welcome to Blute Backend"}
