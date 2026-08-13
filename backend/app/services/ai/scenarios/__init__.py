"""AI 场景服务：出题 / 追问 / 评分 / 报告 / 学习建议。"""

from app.services.ai.scenarios import follow_up, question_gen, report, score, study

__all__ = ["follow_up", "question_gen", "report", "score", "study"]
