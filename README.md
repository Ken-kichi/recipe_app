# 🍳 AI Recipe Generator

An AI-driven recipe generation system using Azure Quantum QIO and Azure OpenAI with LangChain.

## 🌟 Features

This system operates according to the following sequence diagram:

```mermaid
sequenceDiagram
    participant User as User
    participant FastAPI as FastAPI Server
    participant Quantum as Azure Quantum (QIO)
    participant LLM as Azure OpenAI (LLM)
    participant UI as Web/Mobile UI

    User->>FastAPI: Send ingredient list + preferences
    FastAPI->>Quantum: Request optimal ingredient combination search
    Quantum-->>FastAPI: Return optimized ingredient set
    FastAPI->>LLM: Pass ingredient set<br/>Request "recipe name and steps generation"
    LLM-->>FastAPI: Return recipe (name, ingredients, steps)
    FastAPI-->>User: Return recipe in JSON/HTML format
    User->>UI: View recipe
    UI->>LLM: (Optional) Request cooking image generation
    LLM-->>UI: Display generated cooking image
```

### Main Features

1. **Ingredient Optimization**: Explore optimal ingredient combinations using Azure Quantum QIO
2. **Recipe Generation**: Automatically generate recipes based on ingredients using Azure OpenAI GPT via LangChain
3. **Image Generation**: Generate cooking images using Azure OpenAI DALL-E via LangChain
4. **Preference Support**: Support for dietary restrictions, allergies, cuisine types, and other conditions
5. **RESTful API**: High-performance API endpoints using FastAPI

## 🚀 Setup

### Prerequisites

- Python 3.10 or higher
- Azure Quantum Workspace
- Azure OpenAI Resource
- Azure CLI (optional)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd recipe_app/backend
```

2. Install dependencies:
```bash
uv sync
```

3. Configure environment variables:
```bash
cp env_example.txt .env
# Edit .env file to add Azure configuration
```

### 環境変数設定

`.env`ファイルに以下の設定を追加してください：

```bash
# Azure Quantum設定
AZURE_QUANTUM_WORKSPACE="your-quantum-workspace-name"
AZURE_QUANTUM_RESOURCE_ID="/subscriptions/your-subscription-id/resourceGroups/your-rg/providers/Microsoft.Quantum/Workspaces/your-workspace"
AZURE_QUANTUM_LOCATION="eastus"

# Azure OpenAI設定
AZURE_OPENAI_API_KEY="your-openai-api-key"
AZURE_OPENAI_ENDPOINT="https://your-openai-resource.openai.azure.com/"
AZURE_OPENAI_API_VERSION="2024-02-15-preview"
AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4"

# Azure Identity設定（オプション）
AZURE_CLIENT_ID="your-client-id"
AZURE_CLIENT_SECRET="your-client-secret"
AZURE_TENANT_ID="your-tenant-id"
```

## 🏃‍♂️ 実行方法

### 開発サーバーの起動

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 本番環境での起動

```bash
python main.py
```

## 📚 API ドキュメント

サーバー起動後、以下のURLでAPIドキュメントを確認できます：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔗 API エンドポイント

### 1. レシピ生成
```http
POST /api/recipes/generate
```

材料リストと好み条件を受け取り、最適化されたレシピを生成します。

**リクエスト例**:
```json
{
  "ingredients": [
    {
      "name": "鶏もも肉",
      "amount": "300",
      "unit": "g",
      "category": "肉類"
    },
    {
      "name": "玉ねぎ",
      "amount": "1",
      "unit": "個",
      "category": "野菜"
    }
  ],
  "preferences": [
    {
      "type": "dietary",
      "value": "gluten_free",
      "weight": 0.8
    },
    {
      "type": "cuisine",
      "value": "japanese",
      "weight": 1.0
    }
  ],
  "max_cooking_time": 30,
  "serving_size": 4
}
```

### 2. 材料最適化
```http
POST /api/recipes/optimize
```

Azure Quantum QIOを使用して材料の組み合わせを最適化します。

### 3. 料理画像生成
```http
POST /api/recipes/image
```

Azure OpenAI DALL-Eを使用して料理画像を生成します。

**リクエスト例**:
```json
{
  "recipe_name": "親子丼",
  "description": "鶏肉と卵を使った日本の伝統的な丼物",
  "style": "realistic"
}
```

### 4. ヘルスチェック
```http
GET /api/health
```

システムの稼働状況を確認します。

## 📖 使用例

`examples/api_usage.py`ファイルにAPIの使用例が含まれています：

```bash
python examples/api_usage.py
```

## 🏗️ アーキテクチャ

```
backend/
├── main.py                 # FastAPIアプリケーション
├── config.py              # 設定管理
├── models.py              # Pydanticモデル
├── services/
│   ├── quantum_optimizer.py  # Azure Quantum QIOサービス
│   └── openai_service.py     # Azure OpenAIサービス
├── examples/
│   └── api_usage.py       # API使用例
└── requirements.txt       # 依存関係
```

## 🔧 技術スタック

- **FastAPI**: 高性能なPython Webフレームワーク
- **Azure Quantum QIO**: 組み合わせ最適化
- **Azure OpenAI**: GPT-4によるレシピ生成、DALL-Eによる画像生成
- **Pydantic**: データ検証とシリアライゼーション
- **Uvicorn**: ASGIサーバー

## 🚨 トラブルシューティング

### よくある問題

1. **Azure Quantum接続エラー**
   - ワークスペース名とリソースIDが正しいか確認
   - Azure認証情報が設定されているか確認

2. **Azure OpenAI接続エラー**
   - APIキーとエンドポイントが正しいか確認
   - デプロイメント名が存在するか確認

3. **依存関係エラー**
   ```bash
   uv sync --force
   ```

### ログ確認

```bash
# 詳細ログを有効にする
export LOG_LEVEL=DEBUG
uvicorn main:app --reload
```

## 🤝 コントリビューション

1. このリポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 🙏 謝辞

- Azure Quantum チーム
- Azure OpenAI チーム
- FastAPI コミュニティ
