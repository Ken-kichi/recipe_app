import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Azure Quantum設定
    AZURE_QUANTUM_WORKSPACE = os.getenv("AZURE_QUANTUM_WORKSPACE", "")
    AZURE_QUANTUM_RESOURCE_ID = os.getenv("AZURE_QUANTUM_RESOURCE_ID", "")
    AZURE_QUANTUM_LOCATION = os.getenv("AZURE_QUANTUM_LOCATION", "eastus")

    # Azure OpenAI設定
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_API_VERSION = os.getenv(
        "AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    AZURE_OPENAI_DEPLOYMENT_NAME = os.getenv(
        "AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4")

    # Azure Identity設定
    AZURE_CLIENT_ID = os.getenv("AZURE_CLIENT_ID", "")
    AZURE_CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET", "")
    AZURE_TENANT_ID = os.getenv("AZURE_TENANT_ID", "")


settings = Settings()
