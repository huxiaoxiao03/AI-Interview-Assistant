"""初始化种子数据：管理员、演示岗位/方向/题目、默认模型配置、默认 Prompt 模板。

用法：python scripts/seed.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402

from app.database import async_session_factory  # noqa: E402
from app.models.job import Job, TechDirection  # noqa: E402
from app.models.model_config import AiModelConfig  # noqa: E402
from app.models.prompt_template import PromptTemplate  # noqa: E402
from app.models.question import Question  # noqa: E402
from app.models.user import User, ROLE_ADMIN  # noqa: E402
from app.utils.security import hash_password  # noqa: E402

DEFAULT_SCRIPTS = {
    "FOLLOW_UP": (
        "你是一名资深技术面试官。你的职责是像真人面试官一样动态追问："
        "针对候选人回答中暴露的薄弱点、含糊之处或深挖空间，提出一条聚焦的追问，"
        "并同时给出这条追问的参考答案。绝不直接评判答案好坏，始终只追问。必须输出 json。",
        "原题：{question}\n候选人回答：{answer}\n难度：{difficulty}\n"
        "请输出一个 JSON 对象，字段必须为：follow_up（字符串，追问内容）、"
        "reference_answer（字符串，该追问的参考答案）、intent（字符串，追问意图）。",
    ),
    "SCORE": (
        "你是一名严格而公正的技术面试官，负责对候选人针对一道面试题（含追问）的表现进行结构化评分。"
        "评分要专业、具体、有依据。必须输出 json。",
        "原题：{question}\n候选人首答：{answer}\n面试官追问：{follow_up}\n追问回答：{follow_up_response}\n难度：{difficulty}\n"
        "请输出一个 JSON 对象，字段必须为：score（0-100 整数）、grade（优/良/中/差）、"
        "strengths（数组，回答优点）、problems（数组，存在的缺漏）、suggestions（数组，改进建议）、"
        "ability（对象，包含 knowledge、depth、expression、logic、expansion 五个 0-100 的能力子维度分数）。",
    ),
    "REPORT": (
        "你是一名资深面试官，现在要基于候选人整场面试的回答与单题得分，输出一份综合评估报告。"
        "如果候选人存在明显薄弱项，应调用 save_learning_plan 工具把一份可执行的学习计划保存到系统中。必须输出 json。",
        "岗位：{job}\n方向：{direction}\n难度：{difficulty}\n"
        "各题表现：{questions}\n能力雷达：{radar}\n"
        "请输出一个 JSON 对象，字段必须为：overall_score（0-100 整数）、grade（优/良/中/差）、"
        "summary（综合评述字符串）、dimensions（数组，每项含 name 与 score）、"
        "weaknesses（数组，薄弱项）、next_steps（数组，下一步建议）。",
    ),
    "QUESTION_GEN": (
        "你是一名资深技术面试官，负责根据岗位与方向出高质量的面试题。"
        "出题前可调用 query_question_bank 工具检索题库以查重或参考。必须输出 json。",
        "岗位：{job}\n方向：{direction}\n难度：{difficulty}\n数量：{count}\n主题：{topics}\n"
        "请输出一个 JSON 对象，字段必须为：questions（数组，每项含 type（THEORY/SCENE/CODE/QUIZ）、"
        "difficulty（1-3 整数）、title（题干）、answer（参考答案）、analysis（考点解析）、keywords（关键词字符串））。",
    ),
    "STUDY_ADVICE": (
        "你是一名学习规划导师，根据候选人的能力雷达与错题情况，输出一份可执行的学习建议。"
        "请调用 save_learning_plan 工具把学习计划保存到系统中。必须输出 json。",
        "能力雷达：{radar}\n薄弱环节：{weaknesses}\n"
        "请输出一个 JSON 对象，字段必须为：summary（总体建议字符串）、"
        "plan（数组，每项含 week（第几周整数）、topic（主题）、actions（数组，具体行动））、"
        "resources（数组，推荐资源或资料）。",
    ),
    "MODEL_TEST": (
        "你是连通性测试助手。只需输出一行简短确认。",
        "请输出一个 JSON 对象，字段必须为：message（字符串，内容为“连接成功，模型可用”）。",
    ),
}


async def seed() -> None:
    async with async_session_factory() as db:
        # 1. 管理员
        admin = await db.scalar(select(User).where(User.username == "admin"))
        if not admin:
            db.add(
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    nickname="系统管理员",
                    role=ROLE_ADMIN,
                    status=1,
                )
            )
            await db.flush()
            print("[ok] 管理员 admin / admin123")
        else:
            print("[skip] 管理员已存在")

        # 2. 演示岗位与方向
        demo_jobs = {
            "Java 开发": ["Java 基础", "Spring 框架", "并发与多线程", "数据库与缓存"],
            "前端开发": ["JavaScript/TypeScript", "Vue/React", "浏览器与网络", "工程化与构建"],
            "Python 开发": ["Python 语言", "Web 框架", "数据结构与算法", "分布式与微服务"],
        }
        for jname, dirs in demo_jobs.items():
            job = await db.scalar(select(Job).where(Job.name == jname))
            if not job:
                job = Job(name=jname, description=f"{jname}岗位面试训练", sort_order=0)
                db.add(job)
                await db.flush()
                for i, d in enumerate(dirs):
                    db.add(TechDirection(job_id=job.id, name=d, sort_order=i))
                print(f"[ok] 岗位 {jname} + 方向")
            else:
                print(f"[skip] 岗位 {jname} 已存在")

        # 3. 默认 AI 模型配置（DeepSeek，key 需在管理端补充）
        model = await db.scalar(select(AiModelConfig).where(AiModelConfig.is_default == 1))
        if not model:
            db.add(
                AiModelConfig(
                    name="DeepSeek 默认",
                    provider="deepseek",
                    base_url="https://api.deepseek.com",
                    api_key="sk-YOUR_DEEPSEEK_KEY",
                    model_name="deepseek-chat",
                    max_tokens=2048,
                    temperature=0.7,
                    timeout_sec=60,
                    is_default=1,
                    status=1,
                    remark="默认模型，请到管理端补充 API Key",
                )
            )
            print("[ok] 默认模型配置（DeepSeek）")
        else:
            print("[skip] 默认模型已存在")

        # 4. 默认 Prompt 模板
        for scene, (sysp, usert) in DEFAULT_SCRIPTS.items():
            tpl = await db.scalar(
                select(PromptTemplate).where(PromptTemplate.scene == scene, PromptTemplate.is_active == 1)
            )
            if not tpl:
                db.add(
                    PromptTemplate(
                        scene=scene,
                        name=scene,
                        system_prompt=sysp,
                        user_template=usert,
                        is_active=1,
                        version=1,
                    )
                )
                print(f"[ok] Prompt 模板 {scene}")
            else:
                print(f"[skip] Prompt 模板 {scene} 已存在")

        # 5. 少量演示题目
        qcount = await db.scalar(select(Question.id).limit(1))
        if not qcount:
            job = await db.scalar(select(Job).where(Job.name == "Java 开发"))
            if job:
                db.add(
                    Question(
                        job_id=job.id,
                        difficulty=2,
                        type="THEORY",
                        title="谈谈你对 Spring IoC 容器的理解，以及它与依赖注入的关系。",
                        answer=(
                            "IoC（控制反转）是把对象创建与依赖关系的管理从程序员手中反转给容器。"
                            "依赖注入（DI）是 IoC 的一种实现方式，通过构造器、Setter 或字段注入将依赖传入。"
                            "Spring 通过 BeanFactory/ApplicationContext 管理 Bean 生命周期与依赖装配，降低耦合、便于测试与替换。"
                        ),
                        analysis="考察对 Spring 核心概念的理解深度与表达能力。",
                        keywords="Spring,IoC,DI",
                        source=0,
                        status=1,
                    )
                )
                print("[ok] 演示题目")
        else:
            print("[skip] 题库非空")

        await db.commit()
    print("[完成] 种子数据初始化完成")


if __name__ == "__main__":
    asyncio.run(seed())
