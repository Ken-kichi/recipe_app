import numpy as np
from typing import List, Dict, Any
import logging

try:
    from azure.quantum import Workspace
    from azure.quantum.optimization import Problem, ProblemType
    from azure.identity import DefaultAzureCredential
    AZURE_QUANTUM_AVAILABLE = True
except ImportError:
    AZURE_QUANTUM_AVAILABLE = False
    logging.warning(
        "Azure Quantum SDK not available. Using fallback optimization only.")

from models import Ingredient, Preference, OptimizedIngredientSet

logger = logging.getLogger(__name__)


class QuantumOptimizer:
    """Ingredient combination optimization service using Azure Quantum QIO"""

    def __init__(self, workspace_name: str, resource_id: str, location: str):
        """
        Initialize QuantumOptimizer

        Args:
            workspace_name: Azure Quantum workspace name
            resource_id: Azure Quantum resource ID
            location: Azure Quantum location
        """
        self.workspace_name = workspace_name
        self.resource_id = resource_id
        self.location = location
        self.workspace = None
        self._initialize_workspace()

    def _initialize_workspace(self):
        """Initialize Azure Quantum workspace"""
        if not AZURE_QUANTUM_AVAILABLE:
            logger.warning(
                "Azure Quantum SDK not available. Using fallback optimization only.")
            return

        try:
            credential = DefaultAzureCredential()
            self.workspace = Workspace(
                subscription_id=self.resource_id.split('/')[2],
                resource_group=self.resource_id.split('/')[4],
                name=self.workspace_name,
                location=self.location,
                credential=credential
            )
            logger.info("Azure Quantum workspace initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Azure Quantum workspace: {e}")
            raise

    def optimize_ingredients(
        self,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ) -> OptimizedIngredientSet:
        """
        材料の組み合わせを最適化

        Args:
            ingredients: 利用可能な材料リスト
            preferences: ユーザーの好み条件

        Returns:
            OptimizedIngredientSet: 最適化された材料セット
        """
        # Azure Quantumが利用できない場合はフォールバック最適化を使用
        if not AZURE_QUANTUM_AVAILABLE or not self.workspace:
            logger.info(
                "Using fallback optimization (Azure Quantum not available)")
            return self._fallback_optimization(ingredients, preferences)

        try:
            # 組み合わせ最適化問題を定義
            problem = self._create_optimization_problem(
                ingredients, preferences)

            # Azure Quantumで最適化を実行
            solver = self.workspace.get_solver(
                "Microsoft.Optimization.SimulatedAnnealing")
            job = solver.submit(problem)
            result = job.get_results()

            # 結果を解析
            optimized_set = self._parse_optimization_result(
                result, ingredients, preferences)

            return optimized_set

        except Exception as e:
            logger.error(f"Quantum optimization failed: {e}")
            # フォールバック: 簡単なルールベース最適化
            return self._fallback_optimization(ingredients, preferences)

    def _create_optimization_problem(
        self,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ):
        """
        組み合わせ最適化問題を作成

        Azure Quantum QIOはバイナリ変数の最適化に特化しているため、
        材料の選択をバイナリ変数としてモデル化します。
        """
        if not AZURE_QUANTUM_AVAILABLE:
            return None

        problem = Problem(
            ProblemType.pubo)  # Polynomial Unconstrained Binary Optimization

        # 材料の重みを計算
        ingredient_weights = self._calculate_ingredient_weights(
            ingredients, preferences)

        # 目的関数: 材料の組み合わせの価値を最大化
        for i, ingredient in enumerate(ingredients):
            weight = ingredient_weights[i]
            problem.add_term(c=i, indices=[i], weight=weight)

        # 制約条件: 材料の相性やバランス
        self._add_constraints(problem, ingredients, preferences)

        return problem

    def _calculate_ingredient_weights(
        self,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ) -> List[float]:
        """
        材料の重みを計算

        ユーザーの好み条件に基づいて各材料の重要度を計算します。
        """
        weights = []

        for ingredient in ingredients:
            weight = 1.0  # ベース重み

            # 好み条件に基づく重み調整
            for preference in preferences:
                if preference.type == "dietary":
                    # 食事制限に基づく調整
                    if self._matches_dietary_restriction(ingredient, preference.value):
                        weight *= (1.0 + preference.weight)

                elif preference.type == "allergy":
                    # アレルギーに基づく調整
                    if self._has_allergy_risk(ingredient, preference.value):
                        weight *= 0.1  # アレルギーリスクがある材料は重みを下げる

                elif preference.type == "cuisine":
                    # 料理ジャンルに基づく調整
                    if self._matches_cuisine(ingredient, preference.value):
                        weight *= (1.0 + preference.weight * 0.5)

            weights.append(weight)

        return weights

    def _matches_dietary_restriction(self, ingredient: Ingredient, restriction: str) -> bool:
        """食事制限との適合性をチェック"""
        # 簡単な実装例
        dietary_map = {
            "vegetarian": ["野菜", "豆類", "穀物", "乳製品", "卵"],
            "vegan": ["野菜", "豆類", "穀物"],
            "gluten_free": ["米", "野菜", "肉類", "魚類"],
            "low_carb": ["肉類", "魚類", "野菜", "乳製品"]
        }

        if restriction.lower() in dietary_map:
            return any(category in ingredient.category for category in dietary_map[restriction.lower()])

        return True

    def _has_allergy_risk(self, ingredient: Ingredient, allergen: str) -> bool:
        """アレルギーリスクをチェック"""
        allergen_map = {
            "nuts": ["ナッツ", "アーモンド", "ピーナッツ"],
            "dairy": ["乳製品", "牛乳", "チーズ", "バター"],
            "shellfish": ["エビ", "カニ", "貝類"],
            "soy": ["大豆", "醤油", "味噌"]
        }

        if allergen.lower() in allergen_map:
            return any(allergen_item in ingredient.name for allergen_item in allergen_map[allergen.lower()])

        return False

    def _matches_cuisine(self, ingredient: Ingredient, cuisine: str) -> bool:
        """料理ジャンルとの適合性をチェック"""
        cuisine_map = {
            "japanese": ["醤油", "味噌", "わかめ", "海苔", "生姜"],
            "italian": ["オリーブオイル", "トマト", "バジル", "パルメザン"],
            "chinese": ["醤油", "ニンニク", "生姜", "ゴマ油"],
            "indian": ["カレー粉", "ターメリック", "クミン", "コリアンダー"]
        }

        if cuisine.lower() in cuisine_map:
            return any(cuisine_item in ingredient.name for cuisine_item in cuisine_map[cuisine.lower()])

        return True

    def _add_constraints(self, problem, ingredients: List[Ingredient], preferences: List[Preference]):
        """制約条件を追加"""
        # 例: 調味料のバランス制約
        seasoning_indices = [i for i, ing in enumerate(
            ingredients) if ing.category == "調味料"]
        if len(seasoning_indices) > 0:
            # 調味料は適度な数に制限
            problem.add_term(c=-10, indices=seasoning_indices, weight=-1.0)

    def _parse_optimization_result(
        self,
        result,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ) -> OptimizedIngredientSet:
        """最適化結果を解析"""
        # 結果から選択された材料を抽出
        selected_ingredients = []
        score = 0.0

        if hasattr(result, 'configuration'):
            for i, (ingredient, selected) in enumerate(zip(ingredients, result.configuration.values())):
                if selected == 1:  # 選択された材料
                    selected_ingredients.append(ingredient)
                    score += 1.0

        reasoning = f"最適化により{len(selected_ingredients)}個の材料が選択されました。"

        return OptimizedIngredientSet(
            selected_ingredients=selected_ingredients,
            optimization_score=score,
            reasoning=reasoning
        )

    def _fallback_optimization(
        self,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ) -> OptimizedIngredientSet:
        """
        フォールバック最適化（Quantumサービスが利用できない場合）

        シンプルなルールベース最適化を実行します。
        """
        logger.info("Using fallback optimization")

        # カテゴリ別に材料を分類
        categories = {}
        for ingredient in ingredients:
            category = ingredient.category or "その他"
            if category not in categories:
                categories[category] = []
            categories[category].append(ingredient)

        # 各カテゴリから代表的な材料を選択
        selected_ingredients = []
        for category, items in categories.items():
            # 好み条件に基づいて材料を選択
            best_ingredient = self._select_best_ingredient_from_category(
                items, preferences)
            if best_ingredient:
                selected_ingredients.append(best_ingredient)

        reasoning = f"フォールバック最適化により{len(selected_ingredients)}個の材料が選択されました。"

        return OptimizedIngredientSet(
            selected_ingredients=selected_ingredients,
            optimization_score=len(selected_ingredients) * 0.8,
            reasoning=reasoning
        )

    def _select_best_ingredient_from_category(
        self,
        ingredients: List[Ingredient],
        preferences: List[Preference]
    ) -> Ingredient:
        """カテゴリから最適な材料を選択"""
        if not ingredients:
            return None

        # 好み条件に最も適合する材料を選択
        best_ingredient = ingredients[0]
        best_score = 0.0

        for ingredient in ingredients:
            score = 0.0
            for preference in preferences:
                if preference.type == "dietary" and self._matches_dietary_restriction(ingredient, preference.value):
                    score += preference.weight
                elif preference.type == "cuisine" and self._matches_cuisine(ingredient, preference.value):
                    score += preference.weight * 0.5

            if score > best_score:
                best_score = score
                best_ingredient = ingredient

        return best_ingredient
