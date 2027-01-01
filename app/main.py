
from fastapi import FastAPI
from app.database import client, db
from app.routes.listings import router as listings_router
from app.routes.listing_details import router as details_router
from app.routes.bookings import router as bookings_router
from app.routes.gestion_logements import router as gestion_router
from app.routes.reviews import router as reviews_router
from app.routes.stats import router as stats_router

app = FastAPI(
    title="Location de logements",
    description="API de gestion des locations de logements",
    version="1.0.0"
)

app.include_router(listings_router) 
app.include_router(details_router)
app.include_router(bookings_router)
app.include_router(gestion_router)
app.include_router(reviews_router)
app.include_router(stats_router)


@app.get("/")
def accueil():
    return {"message": "Bienvenue sur l'API Location de logements !"}

@app.get("/health/database")
def verifier_database():
    try:
        client.admin.command("ping")
        return {
            "status": "connected",
            "database": db.name
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
