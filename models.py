from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum


class PreferenceType(str, Enum):
    """Preference type"""
    DIETARY = "dietary"  # Dietary restrictions
    ALLERGY = "allergy"  # Allergies
    CUISINE = "cuisine"  # Cuisine type
    COOKING_TIME = "cooking_time"  # Cooking time
    DIFFICULTY = "difficulty"  # Difficulty level


class Ingredient(BaseModel):
    """Ingredient model"""
    name: str
    amount: Optional[str] = None
    unit: Optional[str] = None
    category: Optional[str] = None  # vegetables, meat, seasonings, etc.


class Preference(BaseModel):
    """Preference condition model"""
    type: PreferenceType
    value: str
    weight: Optional[float] = 1.0  # Importance (0.0-1.0)


class RecipeRequest(BaseModel):
    """Recipe generation request model"""
    ingredients: List[Ingredient]
    preferences: List[Preference]
    max_cooking_time: Optional[int] = None  # Maximum cooking time (minutes)
    serving_size: Optional[int] = 4  # Number of servings


class OptimizedIngredientSet(BaseModel):
    """Optimized ingredient set"""
    selected_ingredients: List[Ingredient]
    optimization_score: float
    reasoning: str


class Recipe(BaseModel):
    """Recipe model"""
    name: str
    description: str
    ingredients: List[Ingredient]
    instructions: List[str]
    cooking_time: int  # minutes
    difficulty: str  # easy, medium, hard
    serving_size: int
    nutritional_info: Optional[Dict[str, Any]] = None


class RecipeResponse(BaseModel):
    """Recipe response model"""
    recipe: Recipe
    image_url: Optional[str] = None
    generation_time: float  # seconds


class ImageGenerationRequest(BaseModel):
    """Image generation request model"""
    recipe_name: str
    description: str
    style: Optional[str] = "realistic"  # realistic, artistic, cartoon
