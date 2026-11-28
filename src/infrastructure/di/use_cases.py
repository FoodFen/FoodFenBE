"""Use-case providers for every slice, in one place.

One file to open when wiring or reviewing a use case, at the cost of it
growing with the app. Split it again (e.g. by slice) if it gets unwieldy.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from src.application.food_catalog_cache import FoodCatalogCache
from src.application.use_cases.admin_ad_packages import (
    CreateAdPackageUseCase,
    ListAdPackagesUseCase,
    UpdateAdPackageUseCase,
)
from src.application.use_cases.ai_trial import AiTrialUseCase
from src.application.use_cases.analyze_food_image import AnalyzeFoodImageUseCase
from src.application.use_cases.analyze_food_text import AnalyzeFoodTextUseCase
from src.application.use_cases.cancel_payment import CancelPaymentUseCase
from src.application.use_cases.create_activity_log import CreateActivityLogUseCase
from src.application.use_cases.create_ad_checkout import CreateAdCheckoutUseCase
from src.application.use_cases.create_checkout import CreateCheckoutUseCase
from src.application.use_cases.get_my_ads import GetMyAdsUseCase
from src.application.use_cases.create_daily_goal import CreateDailyGoalUseCase
from src.application.use_cases.create_food_entry import CreateFoodEntryUseCase
from src.application.use_cases.create_water_log import CreateWaterLogUseCase
from src.application.use_cases.create_weight_log import CreateWeightLogUseCase
from src.application.use_cases.delete_food_entry import DeleteFoodEntryUseCase
from src.application.use_cases.delete_water_log import DeleteWaterLogUseCase
from src.application.use_cases.get_daily_quiz import GetDailyQuizUseCase
from src.application.use_cases.get_quests import GetQuestsUseCase
from src.application.use_cases.get_quiz import GetQuizUseCase
from src.application.use_cases.list_quiz_topics import ListQuizTopicsUseCase
from src.application.use_cases.quiz_support import QuizRewards
from src.application.use_cases.start_practice_quiz import StartPracticeQuizUseCase
from src.application.use_cases.submit_quiz import SubmitQuizUseCase
from src.application.use_cases.get_food_entry import GetFoodEntryUseCase
from src.application.use_cases.get_me import GetMeUseCase
from src.application.use_cases.get_my_subscription import GetMySubscriptionUseCase
from src.application.use_cases.get_payment_status import GetPaymentStatusUseCase
from src.application.use_cases.handle_payment_webhook import HandlePaymentWebhookUseCase
from src.application.use_cases.list_activity_logs import ListActivityLogsUseCase
from src.application.use_cases.list_catalog_foods import ListCatalogFoodsUseCase
from src.application.use_cases.list_chat_messages import ListChatMessagesUseCase
from src.application.use_cases.admin_foods import (
    CreateFoodUseCase,
    GetAdminFoodUseCase,
    ListAdminFoodsUseCase,
    ListFoodChangesUseCase,
    ListFoodMissesUseCase,
    SetFoodArchivedUseCase,
    SetFoodMissStatusUseCase,
    UpdateFoodUseCase,
)
from src.application.use_cases.admin_ai_trial_limits import (
    GetAiTrialLimitsUseCase,
    UpdateAiTrialLimitsUseCase,
)
from src.application.use_cases.admin_mascots import (
    CreateMascotUseCase,
    DeleteMascotUseCase,
    ListAdminMascotsUseCase,
    UpdateMascotUseCase,
)
from src.application.use_cases.equip_mascot import EquipMascotUseCase
from src.application.use_cases.nutrition_tips import (
    CreateNutritionTipUseCase,
    DeleteNutritionTipUseCase,
    ListNutritionTipsUseCase,
    UpdateNutritionTipUseCase,
)
from src.application.use_cases.get_mascots import GetMascotsUseCase
from src.application.use_cases.list_coin_transactions import ListCoinTransactionsUseCase
from src.application.use_cases.list_coin_bundles import ListCoinBundlesUseCase
from src.application.use_cases.purchase_mascot import PurchaseMascotUseCase
from src.application.use_cases.list_plans import ListPlansUseCase
from src.application.use_cases.list_daily_goals import ListDailyGoalsUseCase
from src.application.use_cases.list_food_entries import ListFoodEntriesUseCase
from src.application.use_cases.list_water_logs import ListWaterLogsUseCase
from src.application.use_cases.list_weight_logs import ListWeightLogsUseCase
from src.application.use_cases.login import LoginUseCase
from src.application.use_cases.logout import LogoutUseCase
from src.application.use_cases.redeem_coins import RedeemCoinsUseCase
from src.application.use_cases.refresh_token import RefreshTokenUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.application.use_cases.request_password_reset import RequestPasswordResetUseCase
from src.application.use_cases.resend_verification import ResendVerificationUseCase
from src.application.use_cases.reset_password import ResetPasswordUseCase
from src.application.use_cases.send_chat_message import SendChatMessageUseCase
from src.application.use_cases.social_sign_in import SocialSignInUseCase
from src.application.use_cases.update_activity_log import UpdateActivityLogUseCase
from src.application.use_cases.update_food_entry import UpdateFoodEntryUseCase
from src.application.use_cases.update_user_profile import UpdateUserProfileUseCase
from src.application.use_cases.update_water_log import UpdateWaterLogUseCase
from src.application.use_cases.update_weight_log import UpdateWeightLogUseCase
from src.application.use_cases.get_streak import GetStreakUseCase
from src.application.use_cases.upsert_streak import UpsertStreakUseCase
from src.application.use_cases.verify_email import VerifyEmailUseCase
from src.application.use_cases.create_dish import CreateDishUseCase
from src.application.use_cases.create_restaurant import CreateRestaurantUseCase
from src.application.use_cases.delete_dish import DeleteDishUseCase
from src.application.use_cases.get_my_restaurant import GetMyRestaurantUseCase
from src.application.use_cases.get_public_restaurant import GetPublicRestaurantUseCase
from src.application.use_cases.list_my_dishes import ListMyDishesUseCase
from src.application.use_cases.list_public_dishes import ListPublicDishesUseCase
from src.application.use_cases.update_dish import UpdateDishUseCase
from src.application.use_cases.update_my_restaurant import UpdateMyRestaurantUseCase
from src.application.use_cases.upload_restaurant_image import UploadRestaurantImageUseCase
from src.application.use_cases.get_admin_dashboard import GetAdminDashboardUseCase
from src.application.use_cases.get_admin_restaurant import GetAdminRestaurantUseCase
from src.application.use_cases.list_admin_quest_definitions import ListAdminQuestDefinitionsUseCase
from src.application.use_cases.admin_quiz_content import (
    CreateQuizQuestionUseCase,
    CreateQuizTopicUseCase,
    DeleteQuizQuestionUseCase,
    ListAdminQuizTopicsUseCase,
    UpdateQuizQuestionUseCase,
    UpdateQuizTopicUseCase,
)
from src.application.use_cases.list_admin_quiz_questions import ListAdminQuizQuestionsUseCase
from src.application.use_cases.list_admin_restaurants import ListAdminRestaurantsUseCase
from src.application.use_cases.list_admin_payments import ListAdminPaymentsUseCase
from src.application.use_cases.list_admin_users import ListAdminUsersUseCase
from src.application.use_cases.list_my_payments import ListMyPaymentsUseCase
from src.application.use_cases.review_dish import ReviewDishUseCase
from src.application.use_cases.review_restaurant import ReviewRestaurantUseCase
from src.infrastructure.config import settings
from src.infrastructure.db.repositories.activity_log_repository import SQLAlchemyActivityLogRepository
from src.infrastructure.db.repositories.chat_message_repository import (
    SQLAlchemyChatMessageRepository,
)
from src.infrastructure.db.repositories.daily_goal_repository import SQLAlchemyDailyGoalRepository
from src.infrastructure.db.repositories.food_entry_repository import SQLAlchemyFoodEntryRepository
from src.infrastructure.db.repositories.restaurant_repository import SQLAlchemyRestaurantRepository
from src.infrastructure.db.repositories.user_repository import SQLAlchemyUserRepository
from src.infrastructure.db.repositories.streak_repository import SQLAlchemyStreakRepository
from src.infrastructure.db.repositories.water_log_repository import SQLAlchemyWaterLogRepository
from src.infrastructure.db.repositories.weight_log_repository import SQLAlchemyWeightLogRepository
from src.infrastructure.di.database import StreamSessionDep
from src.infrastructure.di.repositories import (
    AdImpressionRepositoryDep,
    AdPackageRepositoryDep,
    AdminStatsRepositoryDep,
    AiTrialRepositoryDep,
    ActivityLogRepositoryDep,
    CoinBundleRepositoryDep,
    MascotRepositoryDep,
    NutritionTipRepositoryDep,
    CoinRepositoryDep,
    QuestRepositoryDep,
    QuizRepositoryDep,
    RestaurantRepositoryDep,
    ChatMessageRepositoryDep,
    DailyGoalRepositoryDep,
    FoodCatalogRepositoryDep,
    FoodChangeRepositoryDep,
    FoodEntryRepositoryDep,
    FoodMissRepositoryDep,
    PaymentRepositoryDep,
    RefreshTokenRepositoryDep,
    SocialIdentityRepositoryDep,
    StreakRepositoryDep,
    SubscriptionRepositoryDep,
    UserRepositoryDep,
    WaterLogRepositoryDep,
    WeightLogRepositoryDep,
)
from src.infrastructure.di.security import (
    AiChatProviderDep,
    FoodVisionProviderDep,
    ImageStorageDep,
    PasswordHasherDep,
    PaymentProvidersDep,
    SocialIdentityVerifierDep,
    TokenServiceDep,
)


def get_update_user_profile_use_case(
    users: UserRepositoryDep,
) -> UpdateUserProfileUseCase:
    return UpdateUserProfileUseCase(users=users)


UpdateUserProfileUseCaseDep = Annotated[
    UpdateUserProfileUseCase, Depends(get_update_user_profile_use_case)
]


def get_register_use_case(
    users: UserRepositoryDep,
    refresh_tokens: RefreshTokenRepositoryDep,
    hasher: PasswordHasherDep,
    tokens: TokenServiceDep,
) -> RegisterUserUseCase:
    return RegisterUserUseCase(
        users=users, refresh_tokens=refresh_tokens, hasher=hasher, tokens=tokens
    )


def get_login_use_case(
    users: UserRepositoryDep,
    refresh_tokens: RefreshTokenRepositoryDep,
    hasher: PasswordHasherDep,
    tokens: TokenServiceDep,
) -> LoginUseCase:
    return LoginUseCase(
        users=users, refresh_tokens=refresh_tokens, hasher=hasher, tokens=tokens
    )


def get_refresh_use_case(
    users: UserRepositoryDep,
    refresh_tokens: RefreshTokenRepositoryDep,
    tokens: TokenServiceDep,
) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(users=users, refresh_tokens=refresh_tokens, tokens=tokens)


def get_logout_use_case(
    refresh_tokens: RefreshTokenRepositoryDep, tokens: TokenServiceDep
) -> LogoutUseCase:
    return LogoutUseCase(refresh_tokens=refresh_tokens, tokens=tokens)


def get_verify_email_use_case(
    users: UserRepositoryDep, tokens: TokenServiceDep
) -> VerifyEmailUseCase:
    return VerifyEmailUseCase(users=users, tokens=tokens)


def get_resend_verification_use_case(
    users: UserRepositoryDep, tokens: TokenServiceDep
) -> ResendVerificationUseCase:
    return ResendVerificationUseCase(users=users, tokens=tokens)


def get_request_password_reset_use_case(
    users: UserRepositoryDep, tokens: TokenServiceDep
) -> RequestPasswordResetUseCase:
    return RequestPasswordResetUseCase(users=users, tokens=tokens)


def get_reset_password_use_case(
    users: UserRepositoryDep,
    hasher: PasswordHasherDep,
    tokens: TokenServiceDep,
    refresh_tokens: RefreshTokenRepositoryDep,
) -> ResetPasswordUseCase:
    return ResetPasswordUseCase(
        users=users, hasher=hasher, tokens=tokens, refresh_tokens=refresh_tokens
    )


def get_social_sign_in_use_case(
    users: UserRepositoryDep,
    social_identities: SocialIdentityRepositoryDep,
    refresh_tokens: RefreshTokenRepositoryDep,
    verifier: SocialIdentityVerifierDep,
    tokens: TokenServiceDep,
) -> SocialSignInUseCase:
    return SocialSignInUseCase(
        users=users,
        social_identities=social_identities,
        refresh_tokens=refresh_tokens,
        verifier=verifier,
        tokens=tokens,
    )


def get_list_chat_messages_use_case(
    chat_messages: ChatMessageRepositoryDep,
    restaurants: RestaurantRepositoryDep,
) -> ListChatMessagesUseCase:
    return ListChatMessagesUseCase(chat_messages=chat_messages, restaurants=restaurants)


def get_send_chat_message_use_case(
    session: StreamSessionDep,  # the SSE generator writes after the endpoint returns
    provider: AiChatProviderDep,
) -> SendChatMessageUseCase:
    return SendChatMessageUseCase(
        chat_messages=SQLAlchemyChatMessageRepository(session),
        provider=provider,
        users=SQLAlchemyUserRepository(session),
        daily_goals=SQLAlchemyDailyGoalRepository(session),
        food_entries=SQLAlchemyFoodEntryRepository(session),
        restaurants=SQLAlchemyRestaurantRepository(session),
        water_logs=SQLAlchemyWaterLogRepository(session),
        activity_logs=SQLAlchemyActivityLogRepository(session),
        weight_logs=SQLAlchemyWeightLogRepository(session),
        streaks=SQLAlchemyStreakRepository(session),
        history_limit=settings.chat_history_limit,
    )


def get_ai_trial_use_case(usage: AiTrialRepositoryDep) -> AiTrialUseCase:
    return AiTrialUseCase(usage=usage)


AiTrialUseCaseDep = Annotated[AiTrialUseCase, Depends(get_ai_trial_use_case)]


def get_get_ai_trial_limits_use_case(usage: AiTrialRepositoryDep) -> GetAiTrialLimitsUseCase:
    return GetAiTrialLimitsUseCase(usage=usage)


GetAiTrialLimitsUseCaseDep = Annotated[GetAiTrialLimitsUseCase, Depends(get_get_ai_trial_limits_use_case)]


def get_update_ai_trial_limits_use_case(usage: AiTrialRepositoryDep) -> UpdateAiTrialLimitsUseCase:
    return UpdateAiTrialLimitsUseCase(usage=usage)


UpdateAiTrialLimitsUseCaseDep = Annotated[
    UpdateAiTrialLimitsUseCase, Depends(get_update_ai_trial_limits_use_case)
]


def get_list_nutrition_tips_use_case(tips: NutritionTipRepositoryDep) -> ListNutritionTipsUseCase:
    return ListNutritionTipsUseCase(tips=tips)


ListNutritionTipsUseCaseDep = Annotated[ListNutritionTipsUseCase, Depends(get_list_nutrition_tips_use_case)]


def get_create_nutrition_tip_use_case(tips: NutritionTipRepositoryDep) -> CreateNutritionTipUseCase:
    return CreateNutritionTipUseCase(tips=tips)


CreateNutritionTipUseCaseDep = Annotated[CreateNutritionTipUseCase, Depends(get_create_nutrition_tip_use_case)]


def get_update_nutrition_tip_use_case(tips: NutritionTipRepositoryDep) -> UpdateNutritionTipUseCase:
    return UpdateNutritionTipUseCase(tips=tips)


UpdateNutritionTipUseCaseDep = Annotated[UpdateNutritionTipUseCase, Depends(get_update_nutrition_tip_use_case)]


def get_delete_nutrition_tip_use_case(tips: NutritionTipRepositoryDep) -> DeleteNutritionTipUseCase:
    return DeleteNutritionTipUseCase(tips=tips)


DeleteNutritionTipUseCaseDep = Annotated[DeleteNutritionTipUseCase, Depends(get_delete_nutrition_tip_use_case)]


@lru_cache
def get_food_catalog_cache() -> FoodCatalogCache:
    """Process-wide; catalog edits call ``.invalidate()`` on it."""
    return FoodCatalogCache()


async def invalidate_food_catalog_after_write() -> AsyncIterator[None]:
    """Request scope (the default), so the teardown runs after the response, i.e. after ``SessionDep``'s
    function-scope commit. Skipped when the endpoint raised: nothing was written."""
    yield
    get_food_catalog_cache().invalidate()


def get_analyze_food_image_use_case(
    vision: FoodVisionProviderDep,
    images: ImageStorageDep,
    trial: AiTrialUseCaseDep,
    catalog: FoodCatalogRepositoryDep,
    misses: FoodMissRepositoryDep,
) -> AnalyzeFoodImageUseCase:
    return AnalyzeFoodImageUseCase(
        vision=vision,
        images=images,
        trial=trial,
        catalog=catalog,
        catalog_cache=get_food_catalog_cache(),
        misses=misses,
        grounding=settings.food_analysis_grounding,
    )


def get_analyze_food_text_use_case(
    vision: FoodVisionProviderDep,
    trial: AiTrialUseCaseDep,
    catalog: FoodCatalogRepositoryDep,
    misses: FoodMissRepositoryDep,
) -> AnalyzeFoodTextUseCase:
    return AnalyzeFoodTextUseCase(
        vision=vision,
        trial=trial,
        catalog=catalog,
        catalog_cache=get_food_catalog_cache(),
        misses=misses,
        grounding=settings.food_analysis_grounding,
    )


RegisterUseCaseDep = Annotated[RegisterUserUseCase, Depends(get_register_use_case)]
LoginUseCaseDep = Annotated[LoginUseCase, Depends(get_login_use_case)]
RefreshUseCaseDep = Annotated[RefreshTokenUseCase, Depends(get_refresh_use_case)]
LogoutUseCaseDep = Annotated[LogoutUseCase, Depends(get_logout_use_case)]
VerifyEmailUseCaseDep = Annotated[VerifyEmailUseCase, Depends(get_verify_email_use_case)]
ResendVerificationUseCaseDep = Annotated[
    ResendVerificationUseCase, Depends(get_resend_verification_use_case)
]
RequestPasswordResetUseCaseDep = Annotated[
    RequestPasswordResetUseCase, Depends(get_request_password_reset_use_case)
]
ResetPasswordUseCaseDep = Annotated[ResetPasswordUseCase, Depends(get_reset_password_use_case)]
SocialSignInUseCaseDep = Annotated[SocialSignInUseCase, Depends(get_social_sign_in_use_case)]
ListChatMessagesUseCaseDep = Annotated[
    ListChatMessagesUseCase, Depends(get_list_chat_messages_use_case)
]
SendChatMessageUseCaseDep = Annotated[
    SendChatMessageUseCase, Depends(get_send_chat_message_use_case)
]
AnalyzeFoodImageUseCaseDep = Annotated[
    AnalyzeFoodImageUseCase, Depends(get_analyze_food_image_use_case)
]
AnalyzeFoodTextUseCaseDep = Annotated[
    AnalyzeFoodTextUseCase, Depends(get_analyze_food_text_use_case)
]


def get_create_checkout_use_case(
    payments: PaymentRepositoryDep, providers: PaymentProvidersDep
) -> CreateCheckoutUseCase:
    return CreateCheckoutUseCase(
        payments=payments,
        providers=providers,
        monthly_price_vnd=settings.payos_monthly_price_vnd,
        annual_price_vnd=settings.payos_annual_price_vnd,
        return_url=settings.payos_return_url,
        cancel_url=settings.payos_cancel_url,
    )


def get_handle_payment_webhook_use_case(
    payments: PaymentRepositoryDep,
    providers: PaymentProvidersDep,
    subscriptions: SubscriptionRepositoryDep,
    users: UserRepositoryDep,
    restaurants: RestaurantRepositoryDep,
) -> HandlePaymentWebhookUseCase:
    return HandlePaymentWebhookUseCase(
        payments=payments, providers=providers, subscriptions=subscriptions, users=users,
        restaurants=restaurants,
    )


def get_get_payment_status_use_case(
    payments: PaymentRepositoryDep,
    providers: PaymentProvidersDep,
    subscriptions: SubscriptionRepositoryDep,
    users: UserRepositoryDep,
    restaurants: RestaurantRepositoryDep,
) -> GetPaymentStatusUseCase:
    return GetPaymentStatusUseCase(
        payments=payments, providers=providers, subscriptions=subscriptions, users=users,
        restaurants=restaurants,
    )


def get_cancel_payment_use_case(
    payments: PaymentRepositoryDep, providers: PaymentProvidersDep
) -> CancelPaymentUseCase:
    return CancelPaymentUseCase(payments=payments, providers=providers)


def get_get_my_subscription_use_case(
    subscriptions: SubscriptionRepositoryDep,
) -> GetMySubscriptionUseCase:
    return GetMySubscriptionUseCase(subscriptions=subscriptions)


def get_get_me_use_case(restaurants: RestaurantRepositoryDep) -> GetMeUseCase:
    return GetMeUseCase(restaurants=restaurants)


GetMeUseCaseDep = Annotated[GetMeUseCase, Depends(get_get_me_use_case)]


CreateCheckoutUseCaseDep = Annotated[CreateCheckoutUseCase, Depends(get_create_checkout_use_case)]
HandlePaymentWebhookUseCaseDep = Annotated[
    HandlePaymentWebhookUseCase, Depends(get_handle_payment_webhook_use_case)
]
GetPaymentStatusUseCaseDep = Annotated[
    GetPaymentStatusUseCase, Depends(get_get_payment_status_use_case)
]
CancelPaymentUseCaseDep = Annotated[CancelPaymentUseCase, Depends(get_cancel_payment_use_case)]
GetMySubscriptionUseCaseDep = Annotated[
    GetMySubscriptionUseCase, Depends(get_get_my_subscription_use_case)
]


def get_create_food_entry_use_case(
    food_entries: FoodEntryRepositoryDep,
) -> CreateFoodEntryUseCase:
    return CreateFoodEntryUseCase(food_entries=food_entries)


def get_get_food_entry_use_case(food_entries: FoodEntryRepositoryDep) -> GetFoodEntryUseCase:
    return GetFoodEntryUseCase(food_entries=food_entries)


CreateFoodEntryUseCaseDep = Annotated[
    CreateFoodEntryUseCase, Depends(get_create_food_entry_use_case)
]
GetFoodEntryUseCaseDep = Annotated[GetFoodEntryUseCase, Depends(get_get_food_entry_use_case)]


def get_update_food_entry_use_case(
    food_entries: FoodEntryRepositoryDep,
) -> UpdateFoodEntryUseCase:
    return UpdateFoodEntryUseCase(food_entries=food_entries)


def get_delete_food_entry_use_case(
    food_entries: FoodEntryRepositoryDep,
) -> DeleteFoodEntryUseCase:
    return DeleteFoodEntryUseCase(food_entries=food_entries)


UpdateFoodEntryUseCaseDep = Annotated[
    UpdateFoodEntryUseCase, Depends(get_update_food_entry_use_case)
]
DeleteFoodEntryUseCaseDep = Annotated[
    DeleteFoodEntryUseCase, Depends(get_delete_food_entry_use_case)
]


def get_create_daily_goal_use_case(
    daily_goals: DailyGoalRepositoryDep,
) -> CreateDailyGoalUseCase:
    return CreateDailyGoalUseCase(daily_goals=daily_goals)


CreateDailyGoalUseCaseDep = Annotated[
    CreateDailyGoalUseCase, Depends(get_create_daily_goal_use_case)
]


def get_list_daily_goals_use_case(daily_goals: DailyGoalRepositoryDep) -> ListDailyGoalsUseCase:
    return ListDailyGoalsUseCase(daily_goals=daily_goals)


def get_list_food_entries_use_case(food_entries: FoodEntryRepositoryDep) -> ListFoodEntriesUseCase:
    return ListFoodEntriesUseCase(food_entries=food_entries)


def get_list_activity_logs_use_case(
    activity_logs: ActivityLogRepositoryDep,
) -> ListActivityLogsUseCase:
    return ListActivityLogsUseCase(activity_logs=activity_logs)


def get_list_water_logs_use_case(water_logs: WaterLogRepositoryDep) -> ListWaterLogsUseCase:
    return ListWaterLogsUseCase(water_logs=water_logs)


def get_create_water_log_use_case(water_logs: WaterLogRepositoryDep) -> CreateWaterLogUseCase:
    return CreateWaterLogUseCase(water_logs=water_logs)


def get_delete_water_log_use_case(water_logs: WaterLogRepositoryDep) -> DeleteWaterLogUseCase:
    return DeleteWaterLogUseCase(water_logs=water_logs)


def get_update_water_log_use_case(water_logs: WaterLogRepositoryDep) -> UpdateWaterLogUseCase:
    return UpdateWaterLogUseCase(water_logs=water_logs)


CreateWaterLogUseCaseDep = Annotated[
    CreateWaterLogUseCase, Depends(get_create_water_log_use_case)
]
DeleteWaterLogUseCaseDep = Annotated[
    DeleteWaterLogUseCase, Depends(get_delete_water_log_use_case)
]
UpdateWaterLogUseCaseDep = Annotated[
    UpdateWaterLogUseCase, Depends(get_update_water_log_use_case)
]


def get_list_weight_logs_use_case(weight_logs: WeightLogRepositoryDep) -> ListWeightLogsUseCase:
    return ListWeightLogsUseCase(weight_logs=weight_logs)


def get_create_weight_log_use_case(
    weight_logs: WeightLogRepositoryDep,
) -> CreateWeightLogUseCase:
    return CreateWeightLogUseCase(weight_logs=weight_logs)


def get_update_weight_log_use_case(
    weight_logs: WeightLogRepositoryDep,
) -> UpdateWeightLogUseCase:
    return UpdateWeightLogUseCase(weight_logs=weight_logs)


CreateWeightLogUseCaseDep = Annotated[
    CreateWeightLogUseCase, Depends(get_create_weight_log_use_case)
]
UpdateWeightLogUseCaseDep = Annotated[
    UpdateWeightLogUseCase, Depends(get_update_weight_log_use_case)
]


def get_create_activity_log_use_case(
    activity_logs: ActivityLogRepositoryDep,
) -> CreateActivityLogUseCase:
    return CreateActivityLogUseCase(activity_logs=activity_logs)


def get_update_activity_log_use_case(
    activity_logs: ActivityLogRepositoryDep,
) -> UpdateActivityLogUseCase:
    return UpdateActivityLogUseCase(activity_logs=activity_logs)


CreateActivityLogUseCaseDep = Annotated[
    CreateActivityLogUseCase, Depends(get_create_activity_log_use_case)
]
UpdateActivityLogUseCaseDep = Annotated[
    UpdateActivityLogUseCase, Depends(get_update_activity_log_use_case)
]


ListDailyGoalsUseCaseDep = Annotated[ListDailyGoalsUseCase, Depends(get_list_daily_goals_use_case)]
ListFoodEntriesUseCaseDep = Annotated[
    ListFoodEntriesUseCase, Depends(get_list_food_entries_use_case)
]
ListActivityLogsUseCaseDep = Annotated[
    ListActivityLogsUseCase, Depends(get_list_activity_logs_use_case)
]
ListWaterLogsUseCaseDep = Annotated[ListWaterLogsUseCase, Depends(get_list_water_logs_use_case)]
ListWeightLogsUseCaseDep = Annotated[
    ListWeightLogsUseCase, Depends(get_list_weight_logs_use_case)
]


def get_upsert_streak_use_case(streaks: StreakRepositoryDep) -> UpsertStreakUseCase:
    return UpsertStreakUseCase(streaks=streaks)


UpsertStreakUseCaseDep = Annotated[UpsertStreakUseCase, Depends(get_upsert_streak_use_case)]


def get_get_streak_use_case(streaks: StreakRepositoryDep) -> GetStreakUseCase:
    return GetStreakUseCase(streaks=streaks)


GetStreakUseCaseDep = Annotated[GetStreakUseCase, Depends(get_get_streak_use_case)]


def get_get_quests_use_case(
    quests: QuestRepositoryDep, coins: CoinRepositoryDep
) -> GetQuestsUseCase:
    return GetQuestsUseCase(quests=quests, coins=coins)


def get_redeem_coins_use_case(
    coins: CoinRepositoryDep,
    bundles: CoinBundleRepositoryDep,
    subscriptions: SubscriptionRepositoryDep,
    users: UserRepositoryDep,
) -> RedeemCoinsUseCase:
    return RedeemCoinsUseCase(
        coins=coins, bundles=bundles, subscriptions=subscriptions, users=users
    )


def get_list_coin_transactions_use_case(coins: CoinRepositoryDep) -> ListCoinTransactionsUseCase:
    return ListCoinTransactionsUseCase(coins=coins)


def get_list_coin_bundles_use_case(bundles: CoinBundleRepositoryDep) -> ListCoinBundlesUseCase:
    return ListCoinBundlesUseCase(bundles=bundles)


def get_get_mascots_use_case(
    coins: CoinRepositoryDep, mascots: MascotRepositoryDep
) -> GetMascotsUseCase:
    return GetMascotsUseCase(coins=coins, mascots=mascots)


def get_purchase_mascot_use_case(
    coins: CoinRepositoryDep, mascots: MascotRepositoryDep
) -> PurchaseMascotUseCase:
    return PurchaseMascotUseCase(coins=coins, mascots=mascots)


def get_equip_mascot_use_case(mascots: MascotRepositoryDep) -> EquipMascotUseCase:
    return EquipMascotUseCase(mascots=mascots)


def get_list_admin_mascots_use_case(mascots: MascotRepositoryDep) -> ListAdminMascotsUseCase:
    return ListAdminMascotsUseCase(mascots=mascots)


def get_create_mascot_use_case(mascots: MascotRepositoryDep) -> CreateMascotUseCase:
    return CreateMascotUseCase(mascots=mascots)


def get_update_mascot_use_case(mascots: MascotRepositoryDep) -> UpdateMascotUseCase:
    return UpdateMascotUseCase(mascots=mascots)


def get_delete_mascot_use_case(mascots: MascotRepositoryDep) -> DeleteMascotUseCase:
    return DeleteMascotUseCase(mascots=mascots)


def get_list_admin_foods_use_case(foods: FoodCatalogRepositoryDep) -> ListAdminFoodsUseCase:
    return ListAdminFoodsUseCase(foods=foods)


def get_list_catalog_foods_use_case(foods: FoodCatalogRepositoryDep) -> ListCatalogFoodsUseCase:
    return ListCatalogFoodsUseCase(foods=foods)


def get_get_admin_food_use_case(foods: FoodCatalogRepositoryDep, users: UserRepositoryDep) -> GetAdminFoodUseCase:
    return GetAdminFoodUseCase(foods=foods, users=users)


def get_create_food_use_case(
    foods: FoodCatalogRepositoryDep,
    changes: FoodChangeRepositoryDep,
    misses: FoodMissRepositoryDep,
    users: UserRepositoryDep,
) -> CreateFoodUseCase:
    return CreateFoodUseCase(foods=foods, changes=changes, misses=misses, users=users)


def get_update_food_use_case(
    foods: FoodCatalogRepositoryDep,
    changes: FoodChangeRepositoryDep,
    misses: FoodMissRepositoryDep,
    users: UserRepositoryDep,
) -> UpdateFoodUseCase:
    return UpdateFoodUseCase(foods=foods, changes=changes, misses=misses, users=users)


def get_set_food_archived_use_case(
    foods: FoodCatalogRepositoryDep, changes: FoodChangeRepositoryDep, users: UserRepositoryDep
) -> SetFoodArchivedUseCase:
    return SetFoodArchivedUseCase(foods=foods, changes=changes, users=users)


def get_list_food_changes_use_case(
    foods: FoodCatalogRepositoryDep, changes: FoodChangeRepositoryDep
) -> ListFoodChangesUseCase:
    return ListFoodChangesUseCase(foods=foods, changes=changes)


def get_list_food_misses_use_case(
    foods: FoodCatalogRepositoryDep, misses: FoodMissRepositoryDep
) -> ListFoodMissesUseCase:
    return ListFoodMissesUseCase(foods=foods, misses=misses)


def get_set_food_miss_status_use_case(
    foods: FoodCatalogRepositoryDep, misses: FoodMissRepositoryDep
) -> SetFoodMissStatusUseCase:
    return SetFoodMissStatusUseCase(foods=foods, misses=misses)


def get_list_plans_use_case(providers: PaymentProvidersDep) -> ListPlansUseCase:
    return ListPlansUseCase(
        monthly_price_vnd=settings.payos_monthly_price_vnd,
        annual_price_vnd=settings.payos_annual_price_vnd,
        providers=list(providers),
    )


GetQuestsUseCaseDep = Annotated[GetQuestsUseCase, Depends(get_get_quests_use_case)]
RedeemCoinsUseCaseDep = Annotated[RedeemCoinsUseCase, Depends(get_redeem_coins_use_case)]
ListCoinTransactionsUseCaseDep = Annotated[
    ListCoinTransactionsUseCase, Depends(get_list_coin_transactions_use_case)
]
ListCoinBundlesUseCaseDep = Annotated[
    ListCoinBundlesUseCase, Depends(get_list_coin_bundles_use_case)
]
GetMascotsUseCaseDep = Annotated[GetMascotsUseCase, Depends(get_get_mascots_use_case)]
PurchaseMascotUseCaseDep = Annotated[PurchaseMascotUseCase, Depends(get_purchase_mascot_use_case)]
EquipMascotUseCaseDep = Annotated[EquipMascotUseCase, Depends(get_equip_mascot_use_case)]
ListAdminMascotsUseCaseDep = Annotated[ListAdminMascotsUseCase, Depends(get_list_admin_mascots_use_case)]
CreateMascotUseCaseDep = Annotated[CreateMascotUseCase, Depends(get_create_mascot_use_case)]
UpdateMascotUseCaseDep = Annotated[UpdateMascotUseCase, Depends(get_update_mascot_use_case)]
DeleteMascotUseCaseDep = Annotated[DeleteMascotUseCase, Depends(get_delete_mascot_use_case)]
ListAdminFoodsUseCaseDep = Annotated[ListAdminFoodsUseCase, Depends(get_list_admin_foods_use_case)]
ListCatalogFoodsUseCaseDep = Annotated[ListCatalogFoodsUseCase, Depends(get_list_catalog_foods_use_case)]
GetAdminFoodUseCaseDep = Annotated[GetAdminFoodUseCase, Depends(get_get_admin_food_use_case)]
CreateFoodUseCaseDep = Annotated[CreateFoodUseCase, Depends(get_create_food_use_case)]
UpdateFoodUseCaseDep = Annotated[UpdateFoodUseCase, Depends(get_update_food_use_case)]
SetFoodArchivedUseCaseDep = Annotated[SetFoodArchivedUseCase, Depends(get_set_food_archived_use_case)]
ListFoodChangesUseCaseDep = Annotated[ListFoodChangesUseCase, Depends(get_list_food_changes_use_case)]
ListFoodMissesUseCaseDep = Annotated[ListFoodMissesUseCase, Depends(get_list_food_misses_use_case)]
SetFoodMissStatusUseCaseDep = Annotated[SetFoodMissStatusUseCase, Depends(get_set_food_miss_status_use_case)]
ListPlansUseCaseDep = Annotated[ListPlansUseCase, Depends(get_list_plans_use_case)]


def _quiz_rewards() -> QuizRewards:
    return QuizRewards(
        daily_per_correct=settings.quiz_daily_coins_per_correct,
        practice_per_correct=settings.quiz_practice_coins_per_correct,
        practice_daily_cap=settings.quiz_practice_daily_cap,
    )


def get_list_quiz_topics_use_case(quizzes: QuizRepositoryDep) -> ListQuizTopicsUseCase:
    return ListQuizTopicsUseCase(quizzes=quizzes)


def get_get_daily_quiz_use_case(
    quizzes: QuizRepositoryDep, coins: CoinRepositoryDep
) -> GetDailyQuizUseCase:
    return GetDailyQuizUseCase(quizzes=quizzes, coins=coins, rewards=_quiz_rewards())


def get_start_practice_quiz_use_case(
    quizzes: QuizRepositoryDep, coins: CoinRepositoryDep
) -> StartPracticeQuizUseCase:
    return StartPracticeQuizUseCase(quizzes=quizzes, coins=coins, rewards=_quiz_rewards())


def get_get_quiz_use_case(quizzes: QuizRepositoryDep, coins: CoinRepositoryDep) -> GetQuizUseCase:
    return GetQuizUseCase(quizzes=quizzes, coins=coins, rewards=_quiz_rewards())


ListQuizTopicsUseCaseDep = Annotated[ListQuizTopicsUseCase, Depends(get_list_quiz_topics_use_case)]
GetDailyQuizUseCaseDep = Annotated[GetDailyQuizUseCase, Depends(get_get_daily_quiz_use_case)]
StartPracticeQuizUseCaseDep = Annotated[
    StartPracticeQuizUseCase, Depends(get_start_practice_quiz_use_case)
]
GetQuizUseCaseDep = Annotated[GetQuizUseCase, Depends(get_get_quiz_use_case)]


def get_submit_quiz_use_case(
    quizzes: QuizRepositoryDep, coins: CoinRepositoryDep
) -> SubmitQuizUseCase:
    return SubmitQuizUseCase(quizzes=quizzes, coins=coins, rewards=_quiz_rewards())


SubmitQuizUseCaseDep = Annotated[SubmitQuizUseCase, Depends(get_submit_quiz_use_case)]


def get_create_restaurant_use_case(restaurants: RestaurantRepositoryDep) -> CreateRestaurantUseCase:
    return CreateRestaurantUseCase(restaurants=restaurants)


CreateRestaurantUseCaseDep = Annotated[CreateRestaurantUseCase, Depends(get_create_restaurant_use_case)]


def get_get_my_restaurant_use_case(restaurants: RestaurantRepositoryDep) -> GetMyRestaurantUseCase:
    return GetMyRestaurantUseCase(restaurants=restaurants)


GetMyRestaurantUseCaseDep = Annotated[GetMyRestaurantUseCase, Depends(get_get_my_restaurant_use_case)]


def get_update_my_restaurant_use_case(
    restaurants: RestaurantRepositoryDep,
) -> UpdateMyRestaurantUseCase:
    return UpdateMyRestaurantUseCase(restaurants=restaurants)


UpdateMyRestaurantUseCaseDep = Annotated[
    UpdateMyRestaurantUseCase, Depends(get_update_my_restaurant_use_case)
]


def get_upload_restaurant_image_use_case(images: ImageStorageDep) -> UploadRestaurantImageUseCase:
    return UploadRestaurantImageUseCase(images=images)


UploadRestaurantImageUseCaseDep = Annotated[
    UploadRestaurantImageUseCase, Depends(get_upload_restaurant_image_use_case)
]


def get_list_my_dishes_use_case(restaurants: RestaurantRepositoryDep) -> ListMyDishesUseCase:
    return ListMyDishesUseCase(restaurants=restaurants)


ListMyDishesUseCaseDep = Annotated[ListMyDishesUseCase, Depends(get_list_my_dishes_use_case)]


def get_create_dish_use_case(restaurants: RestaurantRepositoryDep) -> CreateDishUseCase:
    return CreateDishUseCase(restaurants=restaurants)


CreateDishUseCaseDep = Annotated[CreateDishUseCase, Depends(get_create_dish_use_case)]


def get_update_dish_use_case(restaurants: RestaurantRepositoryDep) -> UpdateDishUseCase:
    return UpdateDishUseCase(restaurants=restaurants)


UpdateDishUseCaseDep = Annotated[UpdateDishUseCase, Depends(get_update_dish_use_case)]


def get_delete_dish_use_case(restaurants: RestaurantRepositoryDep) -> DeleteDishUseCase:
    return DeleteDishUseCase(restaurants=restaurants)


DeleteDishUseCaseDep = Annotated[DeleteDishUseCase, Depends(get_delete_dish_use_case)]


def get_list_admin_restaurants_use_case(restaurants: RestaurantRepositoryDep) -> ListAdminRestaurantsUseCase:
    return ListAdminRestaurantsUseCase(restaurants=restaurants)


ListAdminRestaurantsUseCaseDep = Annotated[ListAdminRestaurantsUseCase, Depends(get_list_admin_restaurants_use_case)]


def get_get_admin_restaurant_use_case(
    restaurants: RestaurantRepositoryDep, users: UserRepositoryDep
) -> GetAdminRestaurantUseCase:
    return GetAdminRestaurantUseCase(restaurants=restaurants, users=users)


GetAdminRestaurantUseCaseDep = Annotated[GetAdminRestaurantUseCase, Depends(get_get_admin_restaurant_use_case)]


def get_review_restaurant_use_case(
    restaurants: RestaurantRepositoryDep, users: UserRepositoryDep
) -> ReviewRestaurantUseCase:
    return ReviewRestaurantUseCase(restaurants=restaurants, users=users)


ReviewRestaurantUseCaseDep = Annotated[ReviewRestaurantUseCase, Depends(get_review_restaurant_use_case)]


def get_review_dish_use_case(
    restaurants: RestaurantRepositoryDep, users: UserRepositoryDep
) -> ReviewDishUseCase:
    return ReviewDishUseCase(restaurants=restaurants, users=users)


ReviewDishUseCaseDep = Annotated[ReviewDishUseCase, Depends(get_review_dish_use_case)]


def get_get_admin_dashboard_use_case(stats: AdminStatsRepositoryDep) -> GetAdminDashboardUseCase:
    return GetAdminDashboardUseCase(stats=stats)


GetAdminDashboardUseCaseDep = Annotated[GetAdminDashboardUseCase, Depends(get_get_admin_dashboard_use_case)]


def get_list_admin_users_use_case(stats: AdminStatsRepositoryDep) -> ListAdminUsersUseCase:
    return ListAdminUsersUseCase(stats=stats)


ListAdminUsersUseCaseDep = Annotated[ListAdminUsersUseCase, Depends(get_list_admin_users_use_case)]


def get_list_admin_quiz_questions_use_case(quizzes: QuizRepositoryDep) -> ListAdminQuizQuestionsUseCase:
    return ListAdminQuizQuestionsUseCase(quizzes=quizzes)


ListAdminQuizQuestionsUseCaseDep = Annotated[
    ListAdminQuizQuestionsUseCase, Depends(get_list_admin_quiz_questions_use_case)
]


def get_list_admin_quiz_topics_use_case(quizzes: QuizRepositoryDep) -> ListAdminQuizTopicsUseCase:
    return ListAdminQuizTopicsUseCase(quizzes=quizzes)


ListAdminQuizTopicsUseCaseDep = Annotated[ListAdminQuizTopicsUseCase, Depends(get_list_admin_quiz_topics_use_case)]

def get_create_quiz_topic_use_case(quizzes: QuizRepositoryDep) -> CreateQuizTopicUseCase:
    return CreateQuizTopicUseCase(quizzes=quizzes)


CreateQuizTopicUseCaseDep = Annotated[CreateQuizTopicUseCase, Depends(get_create_quiz_topic_use_case)]

def get_update_quiz_topic_use_case(quizzes: QuizRepositoryDep) -> UpdateQuizTopicUseCase:
    return UpdateQuizTopicUseCase(quizzes=quizzes)


UpdateQuizTopicUseCaseDep = Annotated[UpdateQuizTopicUseCase, Depends(get_update_quiz_topic_use_case)]

def get_create_quiz_question_use_case(quizzes: QuizRepositoryDep) -> CreateQuizQuestionUseCase:
    return CreateQuizQuestionUseCase(quizzes=quizzes)


CreateQuizQuestionUseCaseDep = Annotated[CreateQuizQuestionUseCase, Depends(get_create_quiz_question_use_case)]

def get_update_quiz_question_use_case(quizzes: QuizRepositoryDep) -> UpdateQuizQuestionUseCase:
    return UpdateQuizQuestionUseCase(quizzes=quizzes)


UpdateQuizQuestionUseCaseDep = Annotated[UpdateQuizQuestionUseCase, Depends(get_update_quiz_question_use_case)]

def get_delete_quiz_question_use_case(quizzes: QuizRepositoryDep) -> DeleteQuizQuestionUseCase:
    return DeleteQuizQuestionUseCase(quizzes=quizzes)


DeleteQuizQuestionUseCaseDep = Annotated[DeleteQuizQuestionUseCase, Depends(get_delete_quiz_question_use_case)]


def get_list_admin_quest_definitions_use_case(quests: QuestRepositoryDep) -> ListAdminQuestDefinitionsUseCase:
    return ListAdminQuestDefinitionsUseCase(quests=quests)


ListAdminQuestDefinitionsUseCaseDep = Annotated[
    ListAdminQuestDefinitionsUseCase, Depends(get_list_admin_quest_definitions_use_case)
]


def get_list_public_dishes_use_case(
    restaurants: RestaurantRepositoryDep,
    daily_goals: DailyGoalRepositoryDep,
    food_entries: FoodEntryRepositoryDep,
    users: UserRepositoryDep,
    ad_impressions: AdImpressionRepositoryDep,
) -> ListPublicDishesUseCase:
    return ListPublicDishesUseCase(
        restaurants=restaurants, daily_goals=daily_goals, food_entries=food_entries, users=users,
        ad_impressions=ad_impressions,
    )


ListPublicDishesUseCaseDep = Annotated[ListPublicDishesUseCase, Depends(get_list_public_dishes_use_case)]


def get_get_public_restaurant_use_case(restaurants: RestaurantRepositoryDep) -> GetPublicRestaurantUseCase:
    return GetPublicRestaurantUseCase(restaurants=restaurants)


GetPublicRestaurantUseCaseDep = Annotated[
    GetPublicRestaurantUseCase, Depends(get_get_public_restaurant_use_case)
]


def get_get_my_ads_use_case(
    restaurants: RestaurantRepositoryDep,
    packages: AdPackageRepositoryDep,
    impressions: AdImpressionRepositoryDep,
) -> GetMyAdsUseCase:
    return GetMyAdsUseCase(restaurants=restaurants, packages=packages, impressions=impressions)


GetMyAdsUseCaseDep = Annotated[GetMyAdsUseCase, Depends(get_get_my_ads_use_case)]


def get_create_ad_checkout_use_case(
    restaurants: RestaurantRepositoryDep,
    packages: AdPackageRepositoryDep,
    payments: PaymentRepositoryDep,
    providers: PaymentProvidersDep,
) -> CreateAdCheckoutUseCase:
    return CreateAdCheckoutUseCase(
        restaurants=restaurants,
        packages=packages,
        payments=payments,
        providers=providers,
        return_url=f"{settings.app_base_url}/restaurant/ads",  # FoodFenWeb's ads page
    )


CreateAdCheckoutUseCaseDep = Annotated[CreateAdCheckoutUseCase, Depends(get_create_ad_checkout_use_case)]


def get_list_ad_packages_use_case(packages: AdPackageRepositoryDep) -> ListAdPackagesUseCase:
    return ListAdPackagesUseCase(packages=packages)


ListAdPackagesUseCaseDep = Annotated[ListAdPackagesUseCase, Depends(get_list_ad_packages_use_case)]


def get_create_ad_package_use_case(packages: AdPackageRepositoryDep) -> CreateAdPackageUseCase:
    return CreateAdPackageUseCase(packages=packages)


CreateAdPackageUseCaseDep = Annotated[CreateAdPackageUseCase, Depends(get_create_ad_package_use_case)]


def get_update_ad_package_use_case(packages: AdPackageRepositoryDep) -> UpdateAdPackageUseCase:
    return UpdateAdPackageUseCase(packages=packages)


UpdateAdPackageUseCaseDep = Annotated[UpdateAdPackageUseCase, Depends(get_update_ad_package_use_case)]


def get_list_admin_payments_use_case(payments: PaymentRepositoryDep) -> ListAdminPaymentsUseCase:
    return ListAdminPaymentsUseCase(payments=payments)


ListAdminPaymentsUseCaseDep = Annotated[ListAdminPaymentsUseCase, Depends(get_list_admin_payments_use_case)]


def get_list_my_payments_use_case(
    restaurants: RestaurantRepositoryDep, payments: PaymentRepositoryDep
) -> ListMyPaymentsUseCase:
    return ListMyPaymentsUseCase(restaurants=restaurants, payments=payments)


ListMyPaymentsUseCaseDep = Annotated[ListMyPaymentsUseCase, Depends(get_list_my_payments_use_case)]
