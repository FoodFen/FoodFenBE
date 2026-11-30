"""Domain enumerations. Standard library only.

Every field the ERD types as a bare ``string`` but which is really a fixed set
lives here. Persisted as VARCHAR + CHECK (see ``src.infrastructure.db.types``),
so values stay readable in the database and a typo fails at write time.
"""

from __future__ import annotations

from enum import StrEnum


class AuthProvider(StrEnum):
    GOOGLE = "google"
    APPLE = "apple"


class ChatRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"


class Gender(StrEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class UnitSystem(StrEnum):
    METRIC = "metric"
    IMPERIAL = "imperial"


class ActivityLevel(StrEnum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"


class DietType(StrEnum):
    BALANCED = "balanced"
    KETO = "keto"
    LOW_CARB = "low_carb"
    HIGH_PROTEIN = "high_protein"
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"


class CalorieCalcMode(StrEnum):
    AUTO = "auto"  # from the profile, via Mifflin-St Jeor
    MANUAL = "manual"


class CalorieLeftMode(StrEnum):
    SMART = "smart"
    ALL_CALORIES = "all_calories"


class SubscriptionTier(StrEnum):
    """Feature gate. Fiber tracking and custom ingredients are PREMIUM-only."""

    FREE = "free"
    PREMIUM = "premium"


class InputMethod(StrEnum):
    VOICE = "voice"
    IMAGE = "image"
    TYPE = "type"
    MANUAL = "manual"


class AiTrialMethod(StrEnum):
    """Input methods with their own free-trial counter. Voice rides analyze-text."""

    IMAGE = "image"
    TEXT = "text"
    VOICE = "voice"


class AiFeedback(StrEnum):
    UP = "up"
    DOWN = "down"


class ActivitySource(StrEnum):
    MANUAL = "manual"
    APPLE_HEALTH = "apple_health"
    GOOGLE_FIT = "google_fit"


class PlanType(StrEnum):
    MONTHLY = "monthly"
    ANNUAL = "annual"
    COIN_REDEEM = "coin_redeem"  # granted by spending coins, never purchased via PayOS
    AD_PACKAGE = "ad_package"  # a restaurant's paid placement, bought by its owner; not Premium


class SubscriptionStatus(StrEnum):
    ACTIVE = "active"
    CANCELED = "canceled"
    EXPIRED = "expired"
    TRIAL = "trial"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    FAILED = "failed"


class PaymentProvider(StrEnum):
    PAYOS = "payos"
    MOMO = "momo"


class MealType(StrEnum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class QuestType(StrEnum):
    """Matches the quest catalog in FoodFenFE/src/db/schema.ts."""

    LOG_BREAKFAST = "log_breakfast"
    LOG_ALL_MEALS = "log_all_meals"
    HIT_CALORIE_GOAL = "hit_calorie_goal"
    HIT_PROTEIN_GOAL = "hit_protein_goal"
    DRINK_WATER = "drink_water"
    LOG_WEIGHT = "log_weight"
    STAY_ACTIVE_WEEK = "stay_active_week"


class QuestUnit(StrEnum):
    """What a quest's ``progress`` / ``target`` count: things done, or percent of a user goal."""

    COUNT = "count"
    PERCENT = "percent"


class QuestCadence(StrEnum):
    """`daily` quests are issued fresh each day; `weekly` once per calendar week."""

    DAILY = "daily"
    WEEKLY = "weekly"


class QuizKind(StrEnum):
    """`daily`: one per client-local day, answered once. `practice`: replayable, capped payout."""

    DAILY = "daily"
    PRACTICE = "practice"


class CoinReason(StrEnum):
    QUEST_COMPLETED = "quest_completed"
    STREAK_BONUS = "streak_bonus"
    PURCHASE = "purchase"
    SPEND = "spend"
    ADJUSTMENT = "adjustment"
    QUIZ_DAILY = "quiz_daily"
    QUIZ_PRACTICE = "quiz_practice"
    MASCOT_PURCHASE = "mascot_purchase"


class MascotState(StrEnum):
    """What the app's mascot is doing. `idle` is the base image, used for any state without its own."""

    IDLE = "idle"
    HUNGRY = "hungry"
    THIRSTY = "thirsty"
    EATING = "eating"
    DRINKING = "drinking"
    EXERCISING = "exercising"
    THINKING = "thinking"
    HAPPY = "happy"
    CONFUSED = "confused"
    SAD = "sad"


class UserRole(StrEnum):
    """Only `admin` grants anything. Restaurant ownership is data (`restaurants.user_id`), not a role."""

    USER = "user"
    ADMIN = "admin"


class DishDiet(StrEnum):
    NONE = "none"
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"


class ModerationStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ReviewDecision(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"


class FoodSourceKind(StrEnum):
    """Where a catalog food's numbers come from. `legacy` = unverified (no source reference)."""

    NIN = "nin"
    USDA = "usda"
    RECIPE = "recipe"
    LABEL = "label"
    TEAM = "team"
    LEGACY = "legacy"


class FoodCategory(StrEnum):
    AN_VAT = "an-vat"
    BANH_MI = "banh-mi"
    BUN_TRON = "bun-tron"
    CHE_TRANG_MIENG = "che-trang-mieng"
    CHIEN_NUONG = "chien-nuong"
    COM = "com"
    DO_UONG = "do-uong"
    MON_MAN = "mon-man"
    MON_NUOC = "mon-nuoc"
    NGUYEN_LIEU = "nguyen-lieu"
    RAU_CHAY = "rau-chay"
    TRAI_CAY = "trai-cay"


class FoodChangeAction(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    ARCHIVE = "archive"
    UNARCHIVE = "unarchive"


class FoodMissStatus(StrEnum):
    """An AI-unmatched food name: ``open`` until an admin ignores it or adds the food (``resolved``)."""

    OPEN = "open"
    IGNORED = "ignored"
    RESOLVED = "resolved"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


class AdminRestaurantSort(StrEnum):
    UPDATED_AT = "updatedAt"
    NAME = "name"
    PENDING_DISHES = "pendingDishes"


class AdminUserSort(StrEnum):
    CREATED_AT = "createdAt"
    NAME = "name"
    STREAK = "streak"


class AdminPaymentSort(StrEnum):
    CREATED_AT = "createdAt"
    AMOUNT = "amount"
    PAID_AT = "paidAt"


class AdminFoodSort(StrEnum):
    NAME = "name"
    KCAL = "kcal"
    CATEGORY = "category"


class FoodMissSort(StrEnum):
    COUNT = "count"
    LAST_SEEN = "lastSeen"
    NAME = "name"
