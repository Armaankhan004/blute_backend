import asyncio
import sys
import os
from logging.config import fileConfig

sys.path.append(os.getcwd())

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Import Base and generic config
from app.core.database import Base
from app.core.config import settings

# Import all models so Base.metadata has them
from app.models.user import User
from app.models.profile import UserProfile
from app.models.auth import AuthCredential
from app.models.bank import BankDetails
from app.models.file import FileUpload
from app.models.subscription import Subscription, SubscriptionPlan
from app.models.notification import Notification
from app.models.otp import OtpRecord
from app.models.app_config import AppConfig
from app.models.gig import Gig, GigBooking
from app.models.delivery_submission import DeliverySubmission
from app.models.partner_id import PartnerID

config = context.config

# Overwrite sqlalchemy.url with app settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
