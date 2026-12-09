import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from dotenv import load_dotenv
import uuid
import os
import datetime
from inngest.experimental import ai


load_dotenv()

inngest_client=inngest.Inngest(
    app_id="rag_app",
    logging=logging.getLogger("uvicorn"),
    is_production=False,
    serializer=inngest.PydanticSerializer()
)

app=FastAPI(title="Production-Grade RAG App", version="1.0.0")


inngest.fast_api.serve(app, inngest_client,[])
