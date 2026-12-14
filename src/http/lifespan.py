from fastapi import FastAPI
import src.database.module as db
from src.logs.logs import logger
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Started application")

    yield



    instance_db:db.Client = app.state.client
    instance_db.close()

    logger.success("Stoped application!!")

    





