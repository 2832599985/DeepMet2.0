"""
HMDB 异步爬虫服务
"""
import asyncio
import aiohttp
import xml.etree.ElementTree as ET
from typing import Optional, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.metabolite import Metabolite, MetaboliteStatus
from app.services.task_manager import task_manager, TaskStatus


class HMDBScraperService:
    """HMDB 异步爬虫服务"""

    BASE_URL = "https://hmdb.ca/metabolites"

    def __init__(self, db: AsyncSession):
        self.db = db

    async def fetch_metabolite(
        self, session: aiohttp.ClientSession, hmdb_id: str
    ) -> Dict:
        """从HMDB API获取单个代谢物数据，返回包含状态的字典"""
        url = f"{self.BASE_URL}/{hmdb_id}.xml"

        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status == 404:
                    return {"status": "not_found", "hmdb_id": hmdb_id}
                if response.status != 200:
                    return {"status": "http_error", "hmdb_id": hmdb_id, "code": response.status}

                content = await response.text()
                data = self.parse_xml(hmdb_id, content)
                if data:
                    data["status_type"] = "success"
                    return data
                return {"status": "parse_error", "hmdb_id": hmdb_id}

        except asyncio.TimeoutError:
            return {"status": "timeout", "hmdb_id": hmdb_id}
        except aiohttp.ClientError as e:
            return {"status": "network_error", "hmdb_id": hmdb_id, "error": str(e)}
        except Exception as e:
            return {"status": "error", "hmdb_id": hmdb_id, "error": str(e)}

    def parse_xml(self, hmdb_id: str, content: str) -> Optional[Dict]:
        """解析XML内容"""
        try:
            root = ET.fromstring(content)

            def get_text(tag: str) -> Optional[str]:
                for elem in root.iter():
                    if elem.tag.endswith(tag):
                        return elem.text
                return None

            name = get_text('name')
            if not name:
                return None

            # 获取精确质量
            try:
                mass = float(get_text('monisotopic_molecular_weight') or 0)
                if mass == 0:
                    mass = None
            except:
                mass = None

            # 获取状态
            status_text = (get_text('status') or 'detected').lower()
            if status_text not in ['quantified', 'detected', 'expected']:
                status_text = 'detected'

            return {
                'metabolite_id': hmdb_id,
                'hmdb_id': hmdb_id,
                'name': name[:500] if name else None,
                'smiles': get_text('smiles'),
                'formula': get_text('chemical_formula'),
                'exact_mass': mass,
                'frequency': 0,
                'status': status_text,
                'superclass': get_text('super_class'),
                'class_name': get_text('class'),
                'subclass': get_text('sub_class'),
                'description': (get_text('description') or '')[:1000] if get_text('description') else None,
            }
        except ET.ParseError:
            return None

    def generate_hmdb_ids(self, start: int, count: int) -> List[str]:
        """生成HMDB ID列表"""
        return [f"HMDB{i:07d}" for i in range(start, start + count)]

    async def get_max_hmdb_number(self) -> int:
        """获取数据库中最大的HMDB编号"""
        result = await self.db.execute(
            select(func.max(Metabolite.hmdb_id))
        )
        max_id = result.scalar()
        if max_id:
            try:
                return int(max_id.replace("HMDB", ""))
            except:
                pass
        return 0

    async def save_metabolite(self, data: Dict) -> bool:
        """保存代谢物到数据库"""
        try:
            # 检查是否已存在
            result = await self.db.execute(
                select(Metabolite).where(Metabolite.metabolite_id == data['metabolite_id'])
            )
            existing = result.scalar_one_or_none()

            if existing:
                # 更新
                for key, value in data.items():
                    if key != 'metabolite_id' and hasattr(existing, key):
                        if key == 'status':
                            setattr(existing, key, MetaboliteStatus(value))
                        else:
                            setattr(existing, key, value)
            else:
                # 新增
                status = MetaboliteStatus(data.pop('status', 'detected'))
                metabolite = Metabolite(**data, status=status)
                self.db.add(metabolite)

            await self.db.commit()
            return True
        except Exception:
            await self.db.rollback()
            return False

    async def scrape(
        self,
        task_id: str,
        count: int,
        start_from: int = 0,
        concurrency: int = 5,
    ):
        """执行爬取任务"""
        # 更新任务状态为运行中
        await task_manager.update_task(task_id, status=TaskStatus.RUNNING, message="正在初始化...")

        # 如果start_from为0，从数据库最大编号+1开始
        if start_from == 0:
            start_from = await self.get_max_hmdb_number() + 1

        # 生成要爬取的ID列表（生成更多以防有些不存在）
        hmdb_ids = self.generate_hmdb_ids(start_from, count * 3)

        await task_manager.update_task(task_id, message=f"开始爬取，从 HMDB{start_from:07d} 开始...")

        # 错误统计
        error_stats = {
            "timeout": 0,
            "network_error": 0,
            "http_error": 0,
            "not_found": 0,
            "parse_error": 0,
            "save_error": 0,
        }
        consecutive_errors = 0  # 连续错误计数
        max_consecutive_errors = 20  # 最大连续错误数

        connector = aiohttp.TCPConnector(limit=concurrency)
        async with aiohttp.ClientSession(connector=connector) as session:
            completed = 0
            failed = 0
            index = 0

            while completed < count and index < len(hmdb_ids):
                # 检查连续错误
                if consecutive_errors >= max_consecutive_errors:
                    error_msg = f"连续 {consecutive_errors} 次请求失败，可能网络异常。"
                    if error_stats["timeout"] > 0:
                        error_msg += f" 超时: {error_stats['timeout']}次"
                    if error_stats["network_error"] > 0:
                        error_msg += f" 网络错误: {error_stats['network_error']}次"
                    await task_manager.update_task(
                        task_id,
                        status=TaskStatus.FAILED,
                        completed=completed,
                        failed=failed,
                        message=error_msg
                    )
                    await task_manager.clear_current_task()
                    return

                # 批量处理
                batch_size = min(concurrency, count - completed, len(hmdb_ids) - index)
                batch_ids = hmdb_ids[index:index + batch_size]

                tasks = [
                    self.fetch_metabolite(session, hmdb_id)
                    for hmdb_id in batch_ids
                ]

                results = await asyncio.gather(*tasks, return_exceptions=True)

                batch_has_success = False
                for result in results:
                    if isinstance(result, Exception):
                        failed += 1
                        consecutive_errors += 1
                        error_stats["network_error"] += 1
                    elif result.get("status_type") == "success":
                        # 成功获取数据，尝试保存
                        if await self.save_metabolite(result):
                            completed += 1
                            batch_has_success = True
                            consecutive_errors = 0
                        else:
                            failed += 1
                            error_stats["save_error"] += 1
                    elif result.get("status") == "not_found":
                        # ID不存在，不计入失败，重置连续错误
                        error_stats["not_found"] += 1
                        consecutive_errors = 0
                    elif result.get("status") == "timeout":
                        failed += 1
                        consecutive_errors += 1
                        error_stats["timeout"] += 1
                    elif result.get("status") == "network_error":
                        failed += 1
                        consecutive_errors += 1
                        error_stats["network_error"] += 1
                    elif result.get("status") == "http_error":
                        failed += 1
                        consecutive_errors += 1
                        error_stats["http_error"] += 1
                    else:
                        # 解析错误等
                        error_stats["parse_error"] += 1

                # 构建状态消息
                msg = f"已完成: {completed}/{count}"
                if error_stats["not_found"] > 0:
                    msg += f"，跳过: {error_stats['not_found']}"
                if failed > 0:
                    msg += f"，失败: {failed}"
                    if error_stats["timeout"] > 0:
                        msg += f" (超时:{error_stats['timeout']})"

                await task_manager.update_task(
                    task_id,
                    completed=completed,
                    failed=failed,
                    message=msg
                )

                index += batch_size

                # 避免请求过快
                await asyncio.sleep(0.3)

        # 完成
        if completed > 0:
            final_status = TaskStatus.COMPLETED
            final_msg = f"爬取完成！成功导入: {completed} 条"
            if failed > 0:
                final_msg += f"，失败: {failed} 条"
        else:
            final_status = TaskStatus.FAILED
            final_msg = "爬取失败，未能导入任何数据"
            if error_stats["timeout"] > 0:
                final_msg += f"，超时: {error_stats['timeout']}次"
            if error_stats["network_error"] > 0:
                final_msg += f"，网络错误: {error_stats['network_error']}次"

        await task_manager.update_task(
            task_id,
            status=final_status,
            message=final_msg
        )
        await task_manager.clear_current_task()
