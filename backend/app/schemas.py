from pydantic import BaseModel, Field, model_validator


class DemoLoginRequest(BaseModel):
    profile: str | None = Field(default=None, pattern="^(employee|hr)$")
    user_id: int | None = None

    @model_validator(mode="after")
    def require_profile_or_user_id(self):
        if self.profile is None and self.user_id is None:
            raise ValueError("profile or user_id is required")
        return self


class SurveyRequest(BaseModel):
    user_id: int
    energy: int = Field(ge=1, le=5)
    stress: int = Field(ge=1, le=5)
    mood: int = Field(ge=1, le=5)


class ChatRequest(BaseModel):
    user_id: int
    message: str = Field(min_length=1, max_length=500)


class ReferralRequest(BaseModel):
    user_id: int
    reason: str = Field(min_length=1, max_length=500)
