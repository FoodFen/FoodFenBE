"""Domain error hierarchy. Standard library only."""

from datetime import datetime

from src.domain.enums import AiTrialMethod


class DomainException(Exception):
    """Base class for every domain-level error."""


class EntityNotFoundException(DomainException):
    """A requested entity does not exist."""


class UserNotFoundException(EntityNotFoundException):
    """A requested user does not exist."""


class UserAlreadyExistsException(DomainException):
    """A user with the same unique attribute (email) already exists."""


class InvalidAttributeException(DomainException):
    """An entity attribute violates a domain invariant."""


class InvalidUserAttributeException(InvalidAttributeException):
    """A user attribute violates a domain invariant."""


class UnreadableImageException(InvalidAttributeException):
    """An uploaded image is not a supported/decodable format."""


class WeakPasswordException(InvalidUserAttributeException):
    """A proposed password does not meet the strength policy."""


class AuthenticationException(DomainException):
    """Authentication failed. Maps to HTTP 401."""


class InvalidCredentialsException(AuthenticationException):
    """Email and password did not match an active account."""


class InvalidTokenException(AuthenticationException):
    """A token is missing, malformed, expired, or revoked."""


class PaymentNotFoundException(EntityNotFoundException):
    """A requested payment does not exist."""


class PaymentProviderUnavailableException(DomainException):
    """The requested payment provider isn't configured on this server."""


class InvalidPaymentStateException(InvalidAttributeException):
    """An operation is not valid for a payment's current status."""


class InvalidWebhookSignatureException(AuthenticationException):
    """A webhook payload's signature does not match the expected checksum."""


class PremiumRequiredException(DomainException):
    """The user does not have an active Premium subscription. Maps to HTTP 402."""


class FoodEntryNotFoundException(EntityNotFoundException):
    """A requested food entry does not exist."""


class ActivityLogNotFoundException(EntityNotFoundException):
    """A requested activity log does not exist."""


class WaterLogNotFoundException(EntityNotFoundException):
    """A requested water log does not exist."""


class WeightLogNotFoundException(EntityNotFoundException):
    """A requested weight log does not exist."""


class InsufficientCoinsException(DomainException):
    """The coin balance can't cover the requested spend. Maps to HTTP 409."""


class AiTrialExhaustedException(DomainException):
    """All free AI analyses for an input method are used. Maps to HTTP 403."""

    def __init__(self, input_method: AiTrialMethod, resets_at: datetime) -> None:
        super().__init__("free AI trials used up; Premium is required")
        self.input_method = input_method
        self.resets_at = resets_at


class RateLimitedException(DomainException):
    """Too many requests from one caller. Maps to HTTP 429."""


class QuizNotFoundException(EntityNotFoundException):
    """A requested quiz doesn't exist or belongs to someone else."""


class QuizTopicNotFoundException(EntityNotFoundException):
    """A requested quiz topic doesn't exist or is inactive."""


class QuizTopicSlugTakenException(DomainException):
    """A quiz topic with this slug exists (active or not). Maps to HTTP 409 with error code ``quiz_topic_slug_taken``."""


class QuizQuestionNotFoundException(EntityNotFoundException):
    """No such quiz question."""


class QuizQuestionInUseException(DomainException):
    """The question is in an issued quiz, so its answer is frozen and it can't be deleted. Maps to HTTP 409
    with error code ``quiz_question_in_use``."""


class QuizAlreadySubmittedException(DomainException):
    """The quiz was already graded. Maps to HTTP 409 with error code ``quiz_already_submitted``."""


class InvalidQuizAnswersException(InvalidAttributeException):
    """Submitted answers don't match the quiz: wrong count, unknown question or option."""


class InvalidQuizDateException(InvalidAttributeException):
    """A quiz date is outside the allowed window around the server's day."""


class InvalidRestaurantAttributeException(InvalidAttributeException):
    """A restaurant or dish attribute violates a domain invariant."""


class RestaurantNotFoundException(EntityNotFoundException):
    """No such restaurant, or the caller owns none."""


class DishNotFoundException(EntityNotFoundException):
    """No such dish, or it belongs to another restaurant."""


class RestaurantAlreadyExistsException(DomainException):
    """The user already owns a restaurant (one per user). Maps to HTTP 409."""


class AdminRequiredException(DomainException):
    """The caller is not an admin. Maps to HTTP 403."""


class StaleReviewException(DomainException):
    """The row changed since the reviewer loaded it (its updated_at moved). Maps to HTTP 409."""


class InvalidAdPackageException(InvalidAttributeException):
    """An ad package violates a domain invariant (days and price must be positive). Maps to HTTP 422."""


class AdPackageNotFoundException(EntityNotFoundException):
    """No such ad package, or it is inactive."""


class RestaurantNotApprovedException(DomainException):
    """Only an approved restaurant can buy placement. Maps to HTTP 409 with error code ``restaurant_not_approved``."""


class MascotNotFoundException(EntityNotFoundException):
    """No such mascot, or it is inactive."""


class MascotAlreadyOwnedException(DomainException):
    """The mascot is already the user's (or is free). Maps to HTTP 409 with error code ``mascot_already_owned``."""


class MascotNotOwnedException(DomainException):
    """The user has not bought this mascot. Maps to HTTP 409 with error code ``mascot_not_owned``."""


class InvalidMascotException(InvalidAttributeException):
    """A mascot id, name or price violates a domain invariant. Maps to HTTP 422."""


class MascotIdTakenException(DomainException):
    """A mascot with this id exists. Maps to HTTP 409 with error code ``mascot_id_taken``."""


class MascotDefaultLockedException(DomainException):
    """The free ``default`` mascot can't be hidden, priced or deleted. Maps to HTTP 409 with error code ``mascot_default_locked``."""


class MascotMissingIdleImageException(DomainException):
    """An active mascot needs an ``idle`` image. Maps to HTTP 409 with error code ``mascot_missing_idle_image``."""


class MascotInUseException(DomainException):
    """Someone owns or has equipped the mascot, so it can only be hidden. Maps to HTTP 409 with error code ``mascot_in_use``."""


class InvalidFieldException(InvalidAttributeException):
    """An attribute violates a domain invariant. Maps to HTTP 422 ``{message, code, field?}``.

    ``code`` is the stable snake_case id of the broken rule; ``field`` is the offending field in snake_case
    (``servings.0.grams``), or None when no single field is at fault. The handler puts both on the wire."""

    def __init__(self, message: str, code: str, field: str | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.field = field


class InvalidCatalogFoodException(InvalidFieldException):
    """A catalog food's slug, name, nutrition, source or servings violates a domain invariant."""


class InvalidAiTrialLimitsException(InvalidFieldException):
    """An AI free-trial limit is outside 0..100."""


class InvalidNutritionTipException(InvalidFieldException):
    """A nutrition tip's text is empty (``text_required``) or too long (``text_too_long``)."""


class NutritionTipNotFoundException(EntityNotFoundException):
    """No such nutrition tip."""


class InvalidQuizTopicException(InvalidFieldException):
    """A quiz topic's slug or label violates a domain invariant."""


class InvalidQuizQuestionException(InvalidFieldException):
    """A quiz question's text, options, answer or explanation violates a domain invariant (or its topic is unknown)."""


class FoodNotFoundException(EntityNotFoundException):
    """No catalog food has this slug."""


class FoodMissNotFoundException(EntityNotFoundException):
    """No such unmatched food name."""


class FoodNameTakenException(DomainException):
    """Another catalog food has this (folded) name. Maps to HTTP 409 with error code ``food_name_taken``."""
