from pydantic import BaseModel, Field

from app.models.base import ALL_SCENES


class PromptCreate(BaseModel):
    scene: str = Field(description=f"场景: {ALL_SCENES}")
    name: str = Field(min_length=1, max_length=64)
    system_prompt: str = ""
    user_template: str = ""
    params: str | None = None
    is_active: int = 0


class PromptUpdate(BaseModel):
    name: str | None = None
    system_prompt: str | None = None
    user_template: str | None = None
    params: str | None = None
    is_active: int | None = None
