"""
API Usage Examples

This file demonstrates how to use the AI Recipe Generator API with sample code.
"""

import requests
import json
from typing import List

# API Base URL
BASE_URL = "http://localhost:8000"


def example_recipe_generation():
    """Recipe generation example"""

    # Request data
    request_data = {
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
            },
            {
                "name": "人参",
                "amount": "1",
                "unit": "本",
                "category": "野菜"
            },
            {
                "name": "じゃがいも",
                "amount": "2",
                "unit": "個",
                "category": "野菜"
            },
            {
                "name": "醤油",
                "amount": "3",
                "unit": "大さじ",
                "category": "調味料"
            },
            {
                "name": "みりん",
                "amount": "2",
                "unit": "大さじ",
                "category": "調味料"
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
            },
            {
                "type": "cooking_time",
                "value": "30分以内",
                "weight": 0.9
            }
        ],
        "max_cooking_time": 30,
        "serving_size": 4
    }

    try:
        # レシピ生成APIを呼び出し
        response = requests.post(
            f"{BASE_URL}/api/recipes/generate",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            recipe_data = response.json()
            print("=== 生成されたレシピ ===")
            print(f"料理名: {recipe_data['recipe']['name']}")
            print(f"説明: {recipe_data['recipe']['description']}")
            print(f"調理時間: {recipe_data['recipe']['cooking_time']}分")
            print(f"難易度: {recipe_data['recipe']['difficulty']}")
            print(f"人数: {recipe_data['recipe']['serving_size']}人")
            print(f"生成時間: {recipe_data['generation_time']:.2f}秒")

            print("\n=== 材料 ===")
            for ingredient in recipe_data['recipe']['ingredients']:
                print(f"- {ingredient['name']}")

            print("\n=== 手順 ===")
            for i, instruction in enumerate(recipe_data['recipe']['instructions'], 1):
                print(f"{i}. {instruction}")

        else:
            print(f"エラー: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"リクエストエラー: {e}")


def example_ingredient_optimization():
    """材料最適化の例"""

    request_data = {
        "ingredients": [
            {"name": "鶏もも肉", "category": "肉類"},
            {"name": "玉ねぎ", "category": "野菜"},
            {"name": "人参", "category": "野菜"},
            {"name": "じゃがいも", "category": "野菜"},
            {"name": "ピーマン", "category": "野菜"},
            {"name": "醤油", "category": "調味料"},
            {"name": "みりん", "category": "調味料"},
            {"name": "酒", "category": "調味料"},
            {"name": "砂糖", "category": "調味料"},
            {"name": "ごま油", "category": "調味料"}
        ],
        "preferences": [
            {
                "type": "dietary",
                "value": "low_carb",
                "weight": 0.8
            },
            {
                "type": "cuisine",
                "value": "japanese",
                "weight": 1.0
            }
        ]
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/recipes/optimize",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            optimized_data = response.json()
            print("=== 最適化された材料セット ===")
            print(f"最適化スコア: {optimized_data['optimization_score']}")
            print(f"選択された材料数: {len(optimized_data['selected_ingredients'])}")
            print(f"理由: {optimized_data['reasoning']}")

            print("\n=== 選択された材料 ===")
            for ingredient in optimized_data['selected_ingredients']:
                print(f"- {ingredient['name']} ({ingredient['category']})")

        else:
            print(f"エラー: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"リクエストエラー: {e}")


def example_image_generation():
    """画像生成の例"""

    request_data = {
        "recipe_name": "親子丼",
        "description": "鶏肉と卵を使った日本の伝統的な丼物",
        "style": "realistic"
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/recipes/image",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            image_data = response.json()
            print("=== 生成された画像情報 ===")
            print(f"料理名: {image_data['recipe_name']}")
            print(f"スタイル: {image_data['style']}")
            print(f"画像URL: {image_data['image_url']}")

        else:
            print(f"エラー: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"リクエストエラー: {e}")


def check_health():
    """ヘルスチェックの例"""

    try:
        response = requests.get(f"{BASE_URL}/api/health")

        if response.status_code == 200:
            health_data = response.json()
            print("=== システムヘルスチェック ===")
            print(f"ステータス: {health_data['status']}")
            print(f"バージョン: {health_data['version']}")
            print("サービス状況:")
            for service, status in health_data['services'].items():
                status_icon = "✅" if status else "❌"
                print(f"  {service}: {status_icon}")

        else:
            print(f"ヘルスチェックエラー: {response.status_code}")

    except Exception as e:
        print(f"ヘルスチェックエラー: {e}")


if __name__ == "__main__":
    print("🍳 AI Recipe Generator API 使用例")
    print("=" * 50)

    # ヘルスチェック
    check_health()
    print("\n" + "=" * 50)

    # 材料最適化の例
    print("\n1. 材料最適化の例:")
    example_ingredient_optimization()
    print("\n" + "=" * 50)

    # レシピ生成の例
    print("\n2. レシピ生成の例:")
    example_recipe_generation()
    print("\n" + "=" * 50)

    # 画像生成の例
    print("\n3. 画像生成の例:")
    example_image_generation()
    print("\n" + "=" * 50)
