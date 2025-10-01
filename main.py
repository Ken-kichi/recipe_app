from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import logging
import time
from typing import Optional

from config import settings
from models import (
    RecipeRequest, RecipeResponse, ImageGenerationRequest,
    OptimizedIngredientSet
)
from services.quantum_optimizer import QuantumOptimizer
from services.langchain_service import LangChainOpenAIService

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="AI Recipe Generator",
    description="Recipe generation system using Azure Quantum and Azure OpenAI",
    version="1.0.0"
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Set appropriate origins for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service instances (for dependency injection)
quantum_optimizer = None
langchain_service = None


def get_quantum_optimizer() -> QuantumOptimizer:
    """Quantum Optimizer dependency injection"""
    global quantum_optimizer
    if quantum_optimizer is None:
        if not settings.AZURE_QUANTUM_WORKSPACE:
            raise HTTPException(
                status_code=500,
                detail="Azure Quantum configuration is incomplete"
            )
        quantum_optimizer = QuantumOptimizer(
            workspace_name=settings.AZURE_QUANTUM_WORKSPACE,
            resource_id=settings.AZURE_QUANTUM_RESOURCE_ID,
            location=settings.AZURE_QUANTUM_LOCATION
        )
    return quantum_optimizer


def get_langchain_service() -> LangChainOpenAIService:
    """LangChain Service dependency injection"""
    global langchain_service
    if langchain_service is None:
        if not settings.AZURE_OPENAI_API_KEY:
            raise HTTPException(
                status_code=500,
                detail="Azure OpenAI configuration is incomplete"
            )
        langchain_service = LangChainOpenAIService(
            api_key=settings.AZURE_OPENAI_API_KEY,
            endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME
        )
    return langchain_service


@app.get("/", response_class=HTMLResponse)
def read_root():
    """ルートエンドポイント - システム情報を表示"""
    return """
    <html>
        <head>
            <title>AI Recipe Generator</title>
            <meta charset="utf-8">
        </head>
        <body>
            <h1>🍳 AI Recipe Generator</h1>
            <p>Azure QuantumとAzure OpenAIを使用したレシピ生成システム</p>
            <h2>API エンドポイント:</h2>
            <ul>
                <li><strong>POST /api/recipes/generate</strong> - レシピ生成</li>
                <li><strong>POST /api/recipes/optimize</strong> - 材料最適化</li>
                <li><strong>POST /api/recipes/image</strong> - 料理画像生成</li>
                <li><strong>GET /docs</strong> - API ドキュメント</li>
            </ul>
            <h2>システム情報:</h2>
            <p>バージョン: 1.0.0</p>
            <p>ステータス: 稼働中 ✅</p>
        </body>
    </html>
    """


@app.post("/api/recipes/optimize", response_model=OptimizedIngredientSet)
async def optimize_ingredients(
    request: RecipeRequest,
    optimizer: QuantumOptimizer = Depends(get_quantum_optimizer)
):
    """
    Optimize ingredient combinations

    Explore optimal ingredient combinations using Azure Quantum QIO
    based on ingredient list and preference conditions provided by the user.
    """
    try:
        logger.info(
            f"Ingredient optimization request received: {len(request.ingredients)} ingredients")

        # Optimize ingredient combinations using Azure Quantum
        optimized_set = optimizer.optimize_ingredients(
            ingredients=request.ingredients,
            preferences=request.preferences
        )

        logger.info(
            f"Optimization completed: {len(optimized_set.selected_ingredients)} ingredients selected")

        return optimized_set

    except Exception as e:
        logger.error(f"Ingredient optimization error: {e}")
        raise HTTPException(
            status_code=500, detail=f"Ingredient optimization failed: {str(e)}")


@app.post("/api/recipes/generate", response_model=RecipeResponse)
async def generate_recipe(
    request: RecipeRequest,
    optimizer: QuantumOptimizer = Depends(get_quantum_optimizer),
    langchain: LangChainOpenAIService = Depends(get_langchain_service)
):
    """
    Generate recipe

    Execute the following steps according to the sequence diagram:
    1. Optimize ingredient combinations using Azure Quantum
    2. Generate recipe using Azure OpenAI via LangChain
    3. Return results
    """
    try:
        start_time = time.time()
        logger.info(
            f"Recipe generation request received: {len(request.ingredients)} ingredients")

        # Step 1: Optimize ingredient combinations using Azure Quantum
        logger.info("Step 1: Optimizing ingredient combinations...")
        optimized_set = optimizer.optimize_ingredients(
            ingredients=request.ingredients,
            preferences=request.preferences
        )

        # Step 2: Generate recipe using Azure OpenAI via LangChain
        logger.info("Step 2: Generating recipe...")
        preferences_text = [
            f"{p.type}: {p.value}" for p in request.preferences]
        recipe = langchain.generate_recipe(
            ingredients=optimized_set.selected_ingredients,
            preferences=preferences_text,
            max_cooking_time=request.max_cooking_time,
            serving_size=request.serving_size
        )

        generation_time = time.time() - start_time
        logger.info(
            f"Recipe generation completed: {generation_time:.2f} seconds")

        # Step 3: Build response
        response = RecipeResponse(
            recipe=recipe,
            generation_time=generation_time
        )

        return response

    except Exception as e:
        logger.error(f"Recipe generation error: {e}")
        raise HTTPException(
            status_code=500, detail=f"Recipe generation failed: {str(e)}")


@app.post("/api/recipes/image")
async def generate_recipe_image(
    request: ImageGenerationRequest,
    langchain: LangChainOpenAIService = Depends(get_langchain_service)
):
    """
    Generate cooking image

    Generate cooking images using Azure OpenAI DALL-E via LangChain.
    """
    try:
        logger.info(
            f"Image generation request received: {request.recipe_name}")

        # Generate image using Azure OpenAI DALL-E via LangChain
        image_url = langchain.generate_recipe_image(request)

        if not image_url:
            raise HTTPException(
                status_code=500, detail="Image generation failed")

        logger.info(f"Image generation completed: {image_url}")

        return {
            "image_url": image_url,
            "recipe_name": request.recipe_name,
            "style": request.style
        }

    except Exception as e:
        logger.error(f"Image generation error: {e}")
        raise HTTPException(
            status_code=500, detail=f"Image generation failed: {str(e)}")


@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "services": {
            "azure_quantum": bool(settings.AZURE_QUANTUM_WORKSPACE),
            "azure_openai": bool(settings.AZURE_OPENAI_API_KEY)
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
