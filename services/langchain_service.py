from typing import List, Optional
from models import Ingredient, Recipe, ImageGenerationRequest
import logging
import time

from langchain_openai import AzureChatOpenAI, AzureOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate

logger = logging.getLogger(__name__)


class LangChainOpenAIService:
    """Azure OpenAI service using LangChain"""

    def __init__(self, api_key: str, endpoint: str, api_version: str, deployment_name: str):
        """
        Initialize LangChainOpenAIService

        Args:
            api_key: Azure OpenAI API key
            endpoint: Azure OpenAI endpoint
            api_version: API version
            deployment_name: Deployment name
        """
        self.api_key = api_key
        self.endpoint = endpoint
        self.api_version = api_version
        self.deployment_name = deployment_name

        # Initialize LangChain Azure OpenAI clients
        self.chat_model = AzureChatOpenAI(
            api_key=api_key,
            api_version=api_version,
            azure_endpoint=endpoint,
            azure_deployment=deployment_name,
            temperature=0.7,
            max_tokens=2000
        )

        self.image_model = AzureOpenAI(
            api_key=api_key,
            api_version=api_version,
            azure_endpoint=endpoint,
            azure_deployment="dall-e-3"  # Assuming DALL-E deployment
        )

        logger.info("LangChain Azure OpenAI service initialized successfully")

    def generate_recipe(
        self,
        ingredients: List[Ingredient],
        preferences: Optional[List[str]] = None,
        max_cooking_time: Optional[int] = None,
        serving_size: int = 4
    ) -> Recipe:
        """
        Generate recipe from ingredients using LangChain

        Args:
            ingredients: List of ingredients
            preferences: Preference conditions (optional)
            max_cooking_time: Maximum cooking time (minutes)
            serving_size: Number of servings

        Returns:
            Recipe: Generated recipe
        """
        try:
            start_time = time.time()

            # Create LangChain prompt template
            system_prompt = """You are an experienced chef. Create delicious and practical recipes using the given ingredients.
            Provide the recipe in the following format:

            Recipe Name: [Recipe Name]
            Description: [Brief description]
            Cooking Time: [minutes]
            Difficulty: [easy/medium/hard]
            Ingredients:
            [Ingredient list with quantities]

            Instructions:
            1. [Step 1]
            2. [Step 2]
            ..."""

            human_prompt = """Please create a recipe using these ingredients:

            {ingredients_text}

            Servings: {serving_size}
            {max_time_text}
            {preferences_text}

            Please provide a complete recipe with all the information requested."""

            # Build prompt variables
            ingredients_text = "\n".join([
                f"- {ing.name} ({ing.amount} {ing.unit})" if ing.amount else f"- {ing.name}"
                for ing in ingredients
            ])

            max_time_text = f"Maximum cooking time: {max_cooking_time} minutes" if max_cooking_time else ""
            preferences_text = f"Preferences: {', '.join(preferences)}" if preferences else ""

            # Create prompt template
            prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(system_prompt),
                HumanMessagePromptTemplate.from_template(human_prompt)
            ])

            # Format the prompt
            formatted_prompt = prompt.format_messages(
                ingredients_text=ingredients_text,
                serving_size=serving_size,
                max_time_text=max_time_text,
                preferences_text=preferences_text
            )

            # Generate recipe using LangChain
            response = self.chat_model.invoke(formatted_prompt)
            recipe_content = response.content

            # Parse the response
            recipe = self._parse_recipe_response(
                recipe_content, ingredients, serving_size)

            generation_time = time.time() - start_time
            logger.info(f"Recipe generated in {generation_time:.2f} seconds")

            return recipe

        except Exception as e:
            logger.error(f"Recipe generation failed: {e}")
            # Fallback: Generate simple recipe
            return self._generate_fallback_recipe(ingredients, serving_size)

    def _parse_recipe_response(self, content: str, ingredients: List[Ingredient], serving_size: int) -> Recipe:
        """Parse recipe response from LangChain"""
        lines = content.strip().split('\n')

        # Default values
        name = "Generated Recipe"
        description = ""
        cooking_time = 30
        difficulty = "medium"
        instructions = []
        recipe_ingredients = []

        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith("Recipe Name:"):
                name = line.replace("Recipe Name:", "").strip()
            elif line.startswith("Description:"):
                description = line.replace("Description:", "").strip()
            elif line.startswith("Cooking Time:"):
                time_text = line.replace("Cooking Time:", "").strip()
                try:
                    cooking_time = int(
                        time_text.replace("minutes", "").strip())
                except:
                    cooking_time = 30
            elif line.startswith("Difficulty:"):
                difficulty = line.replace("Difficulty:", "").strip().lower()
            elif line.startswith("Ingredients:"):
                current_section = "ingredients"
            elif line.startswith("Instructions:"):
                current_section = "instructions"
            elif current_section == "ingredients" and line.startswith("-"):
                # Parse ingredients
                ingredient_text = line[1:].strip()
                recipe_ingredients.append(Ingredient(name=ingredient_text))
            elif current_section == "instructions" and (line.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")) or line.startswith("-")):
                # Parse instructions
                instruction = line
                if instruction.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")):
                    instruction = instruction[2:].strip()
                elif instruction.startswith("-"):
                    instruction = instruction[1:].strip()
                instructions.append(instruction)

        # Include original ingredients
        all_ingredients = recipe_ingredients + ingredients

        return Recipe(
            name=name,
            description=description,
            ingredients=all_ingredients,
            instructions=instructions,
            cooking_time=cooking_time,
            difficulty=difficulty,
            serving_size=serving_size
        )

    def generate_recipe_image(self, request: ImageGenerationRequest) -> str:
        """
        Generate cooking image using LangChain

        Args:
            request: Image generation request

        Returns:
            str: Generated image URL
        """
        try:
            # Create prompt for DALL-E
            prompt = f"""
            {request.recipe_name}

            {request.description}

            {request.style} style, high quality, appetizing food photography
            """

            # Generate image using LangChain (if image generation is supported)
            # Note: LangChain's image generation capabilities may vary
            # For now, we'll use a placeholder approach

            logger.info(
                f"Recipe image generation requested for: {request.recipe_name}")

            # This would be replaced with actual LangChain image generation
            # For demonstration, return a placeholder
            return "https://via.placeholder.com/1024x1024/FF6B6B/FFFFFF?text=Generated+Recipe+Image"

        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return ""

    def _generate_fallback_recipe(self, ingredients: List[Ingredient], serving_size: int) -> Recipe:
        """Generate fallback simple recipe"""
        ingredient_names = [ing.name for ing in ingredients]

        return Recipe(
            name=f"Simple {', '.join(ingredient_names[:2])} Recipe",
            description="A simple dish using the available ingredients.",
            ingredients=ingredients,
            instructions=[
                "1. Prepare and cut ingredients to appropriate sizes",
                "2. Season and flavor as desired",
                "3. Cook until done and serve"
            ],
            cooking_time=20,
            difficulty="easy",
            serving_size=serving_size
        )
