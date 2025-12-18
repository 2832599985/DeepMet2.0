"""
爬虫API接口
"""
import uuid
import asyncio
import aiohttp
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.metabolite import Metabolite, MetaboliteStatus
from app.services.task_manager import task_manager, TaskStatus
from app.services.allccs_scraper import AllCCSScraperService, check_allccs_health

router = APIRouter(prefix="/scraper", tags=["scraper"])


class StartScraperRequest(BaseModel):
    count: int = Field(default=100, ge=1, le=10000, description="爬取数量")
    start_from: int = Field(default=0, ge=0, description="起始偏移，0表示自动从已有数据之后继续")


class ScraperStatusResponse(BaseModel):
    task_id: str | None
    status: str
    total: int
    completed: int
    failed: int
    progress: float
    message: str
    is_running: bool


class DatabaseStatsResponse(BaseModel):
    total_count: int
    quantified_count: int
    detected_count: int
    expected_count: int


async def run_scraper_task(task_id: str, count: int, start_from: int, db: AsyncSession):
    """后台运行爬虫任务"""
    scraper = AllCCSScraperService(db)
    try:
        await scraper.scrape(task_id, count, start_from)
    except Exception as e:
        await task_manager.update_task(
            task_id,
            status=TaskStatus.FAILED,
            message=f"爬取失败: {str(e)}"
        )
        await task_manager.clear_current_task()


@router.post("/start", response_model=dict)
async def start_scraper(
    request: StartScraperRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """启动爬取任务"""
    # 检查是否有正在运行的任务
    if await task_manager.is_running():
        current = await task_manager.get_current_task()
        raise HTTPException(
            status_code=400,
            detail=f"已有任务正在运行: {current.task_id if current else 'unknown'}"
        )

    # 创建新任务
    task_id = str(uuid.uuid4())[:8]
    await task_manager.create_task(task_id, request.count)
    await task_manager.set_current_task(task_id)

    # 启动后台任务
    background_tasks.add_task(
        run_scraper_task,
        task_id,
        request.count,
        request.start_from,
        db
    )

    return {
        "task_id": task_id,
        "message": f"爬取任务已启动，目标数量: {request.count}"
    }


@router.get("/status", response_model=ScraperStatusResponse)
async def get_scraper_status():
    """获取当前爬取任务状态"""
    task = await task_manager.get_current_task()

    if not task:
        return ScraperStatusResponse(
            task_id=None,
            status="idle",
            total=0,
            completed=0,
            failed=0,
            progress=0,
            message="无运行中的任务",
            is_running=False,
        )

    return ScraperStatusResponse(
        task_id=task.task_id,
        status=task.status.value,
        total=task.total,
        completed=task.completed,
        failed=task.failed,
        progress=task.progress,
        message=task.message,
        is_running=task.status == TaskStatus.RUNNING,
    )


@router.get("/status/{task_id}", response_model=dict)
async def get_task_status(task_id: str):
    """获取指定任务状态"""
    task = await task_manager.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    return task.to_dict()


@router.get("/stats", response_model=DatabaseStatsResponse)
async def get_database_stats(db: AsyncSession = Depends(get_db)):
    """获取数据库统计信息"""
    # 总数
    total_result = await db.execute(select(func.count(Metabolite.id)))
    total_count = total_result.scalar() or 0

    # 各状态数量
    quantified_result = await db.execute(
        select(func.count(Metabolite.id)).where(Metabolite.status == MetaboliteStatus.QUANTIFIED)
    )
    quantified_count = quantified_result.scalar() or 0

    detected_result = await db.execute(
        select(func.count(Metabolite.id)).where(Metabolite.status == MetaboliteStatus.DETECTED)
    )
    detected_count = detected_result.scalar() or 0

    expected_result = await db.execute(
        select(func.count(Metabolite.id)).where(Metabolite.status == MetaboliteStatus.EXPECTED)
    )
    expected_count = expected_result.scalar() or 0

    return DatabaseStatsResponse(
        total_count=total_count,
        quantified_count=quantified_count,
        detected_count=detected_count,
        expected_count=expected_count,
    )


@router.delete("/data", response_model=dict)
async def clear_data(db: AsyncSession = Depends(get_db)):
    """清空所有数据"""
    if await task_manager.is_running():
        raise HTTPException(status_code=400, detail="有任务正在运行，无法清空数据")

    await db.execute(Metabolite.__table__.delete())
    await db.commit()

    return {"message": "数据已清空"}


@router.get("/health", response_model=dict)
async def check_scraper_health():
    """检查 AllCCS 网站是否可访问"""
    return await check_allccs_health()
