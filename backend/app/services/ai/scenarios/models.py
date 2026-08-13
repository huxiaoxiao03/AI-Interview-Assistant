"""AI 场景结构化输出结果模型（容错：允许缺失字段、忽略多余字段）。"""

from pydantic import BaseModel, ConfigDict, Field


class ScoreResult(BaseModel):
    """单题结构化评分。"""

    model_config = ConfigDict(extra="ignore")

    score: int = Field(default=0, ge=0, le=100, description="分数 0-100")
    grade: str = "中"
    strengths: list[str] = Field(default_factory=list, description="回答优点")
    problems: list[str] = Field(default_factory=list, description="存在的缺漏")
    suggestions: list[str] = Field(default_factory=list, description="改进建议")
    ability: dict[str, int] = Field(
        default_factory=lambda: {
            "knowledge": 60,
            "depth": 60,
            "expression": 60,
            "logic": 60,
            "expansion": 60,
        },
        description="能力子维度(0-100)",
    )


class FollowUpResult(BaseModel):
    """AI 动态追问。"""

    model_config = ConfigDict(extra="ignore")

    follow_up: str = ""
    reference_answer: str = ""
    intent: str = ""


class ReportResult(BaseModel):
    """整场训练总结报告。"""

    model_config = ConfigDict(extra="ignore")

    overall_score: int = Field(default=0, ge=0, le=100)
    grade: str = "中"
    summary: str = ""
    dimensions: list[dict] = Field(default_factory=list, description="[{\"name\":..., \"score\":...}]")
    weaknesses: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)


class QuestionGenItem(BaseModel):
    """AI 生成的单题草稿。"""

    model_config = ConfigDict(extra="ignore")

    type: str = "THEORY"
    difficulty: int = 2
    title: str
    answer: str = ""
    analysis: str = ""
    keywords: str = ""


class QuestionGenResult(BaseModel):
    model_config = ConfigDict(extra="ignore")

    questions: list[QuestionGenItem] = Field(default_factory=list)


class StudyAdviceResult(BaseModel):
    """学习建议。"""

    model_config = ConfigDict(extra="ignore")

    summary: str = ""
    plan: list[dict] = Field(default_factory=list, description="[{\"week\":1,\"topic\":..,\"actions\":[..]}]")
    resources: list[str] = Field(default_factory=list)


class ModelTestResult(BaseModel):
    """连通性测试结果。"""

    model_config = ConfigDict(extra="ignore")

    message: str = "连接成功"
