"""
AllCCS 高速爬虫 (稳定版)
使用并发获取 + 分批保存 + 实时进度
"""
import asyncio
import aiohttp
import json
from typing import Optional, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.models.metabolite import Metabolite, MetaboliteStatus
from app.services.task_manager import task_manager, TaskStatus


class AllCCSScraperService:
    """AllCCS 高速爬虫"""

    BASE_URL = "http://allccs.zhulab.cn"
    LOGIN_URL = f"{BASE_URL}/login"
    DATA_URL = f"{BASE_URL}/database/browser"

    def __init__(self, db: AsyncSession, username: str = "123", password: str = "123456"):
        self.db = db
        self.username = username
        self.password = password

    async def login(self, session: aiohttp.ClientSession) -> bool:
        """登录 AllCCS"""
        try:
            async with session.post(
                self.LOGIN_URL,
                data={"User": self.username, "Pass": self.password, "Remember": "false"},
                headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"}
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("no") == 0
                return False
        except Exception:
            return False

    async def fetch_batch(
        self, session: aiohttp.ClientSession, start: int, length: int
    ) -> Dict:
        """获取一批数据"""
        filter_data = json.dumps({"type": [], "database": [], "level": []})
        params = {
            "filter": filter_data,
            "draw": 1,
            "start": start,
            "length": length,
        }

        try:
            async with session.get(
                self.DATA_URL,
                params=params,
                headers={"Accept": "application/json"},
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    data["_start"] = start
                    return data
                return {"status": "http_error", "code": response.status, "_start": start}
        except asyncio.TimeoutError:
            return {"status": "timeout", "_start": start}
        except aiohttp.ClientError as e:
            return {"status": "network_error", "error": str(e), "_start": start}
        except Exception as e:
            return {"status": "error", "error": str(e), "_start": start}

    def parse_record(self, record: Dict) -> Optional[Dict]:
        """解析单条记录"""
        try:
            met_info = record.get("Met_info", {})
            if not met_info.get("Name"):
                return None

            hmdb_id = None
            for link in record.get("Database_link", []):
                if link.get("Database") == "HMDB" and link.get("Identifier"):
                    hmdb_id = link.get("Identifier")
                    break

            return {
                "metabolite_id": met_info.get("Allccs_id"),
                "hmdb_id": hmdb_id,
                "name": (met_info.get("Name", "") or "")[:500],
                "smiles": met_info.get("SMILES"),
                "formula": met_info.get("Formula"),
                "exact_mass": met_info.get("Exact_mass"),
                "frequency": 0,
                "status": MetaboliteStatus.QUANTIFIED,
                "superclass": met_info.get("SuperClass"),
                "class_name": met_info.get("Class"),
                "subclass": met_info.get("SubClass"),
                "description": None,
            }
        except Exception:
            return None

    async def save_batch(self, records: List[Dict], task_id: str, current: int, total: int) -> int:
        """分批保存并更新进度"""
        if not records:
            return 0

        saved = 0
        chunk_size = 100  # 更小的块，更频繁更新

        for i in range(0, len(records), chunk_size):
            chunk = records[i:i + chunk_size]
            try:
                stmt = insert(Metabolite).values(chunk)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['metabolite_id'],
                    set_={
                        'hmdb_id': stmt.excluded.hmdb_id,
                        'name': stmt.excluded.name,
                        'smiles': stmt.excluded.smiles,
                        'formula': stmt.excluded.formula,
                        'exact_mass': stmt.excluded.exact_mass,
                        'superclass': stmt.excluded.superclass,
                        'class_name': stmt.excluded.class_name,
                        'subclass': stmt.excluded.subclass,
                    }
                )
                await self.db.execute(stmt)
                await self.db.commit()
                saved += len(chunk)

                # 实时更新进度
                await task_manager.update_task(
                    task_id,
                    completed=current + saved,
                    message=f"正在保存: {current + saved}/{total}"
                )

                # 短暂延迟让前端能看到进度更新
                await asyncio.sleep(0.05)

            except Exception:
                await self.db.rollback()

        return saved

    async def get_max_offset(self) -> int:
        """获取已有记录数"""
        result = await self.db.execute(select(func.count(Metabolite.id)))
        return result.scalar() or 0

    async def scrape(
        self,
        task_id: str,
        count: int,
        start_from: int = 0,
        batch_size: int = 1000,
        concurrent: int = 5,
    ):
        """高速爬取"""
        await task_manager.update_task(task_id, status=TaskStatus.RUNNING, message="正在登录 AllCCS...")

        connector = aiohttp.TCPConnector(limit=30, limit_per_host=10)
        async with aiohttp.ClientSession(connector=connector) as session:
            if not await self.login(session):
                await task_manager.update_task(
                    task_id, status=TaskStatus.FAILED,
                    message="AllCCS 登录失败"
                )
                await task_manager.clear_current_task()
                return

            await task_manager.update_task(task_id, message="登录成功，开始爬取...")

            if start_from == 0:
                start_from = await self.get_max_offset()

            completed = 0
            failed = 0
            offset = start_from
            consecutive_errors = 0

            while completed < count:
                if consecutive_errors >= 3:
                    await task_manager.update_task(
                        task_id, status=TaskStatus.FAILED,
                        completed=completed, failed=failed,
                        message=f"连续失败，已停止。成功: {completed}"
                    )
                    await task_manager.clear_current_task()
                    return

                # 更新状态
                await task_manager.update_task(
                    task_id,
                    completed=completed,
                    message=f"正在获取数据... ({completed}/{count})"
                )

                # 并发获取
                remaining = count - completed
                num_requests = min(concurrent, (remaining + batch_size - 1) // batch_size)
                offsets = [offset + i * batch_size for i in range(num_requests)]

                tasks = [self.fetch_batch(session, o, batch_size) for o in offsets]
                results = await asyncio.gather(*tasks, return_exceptions=True)

                all_records = []
                max_offset = offset
                has_data = False

                for result in results:
                    if isinstance(result, Exception):
                        continue
                    if result.get("status") in ["timeout", "network_error", "http_error", "error"]:
                        continue

                    records = result.get("data", [])
                    if records:
                        has_data = True
                        result_start = result.get("_start", offset)
                        max_offset = max(max_offset, result_start + len(records))

                        for record in records:
                            if completed + len(all_records) >= count:
                                break
                            parsed = self.parse_record(record)
                            if parsed:
                                all_records.append(parsed)

                if not has_data:
                    if not all_records:
                        # 没有更多数据
                        break
                    consecutive_errors += 1
                    await asyncio.sleep(1)
                    continue

                # 保存数据
                if all_records:
                    saved = await self.save_batch(all_records, task_id, completed, count)
                    if saved > 0:
                        completed += saved
                        consecutive_errors = 0
                    else:
                        failed += len(all_records)
                        consecutive_errors += 1

                offset = max_offset

        # 完成
        final_status = TaskStatus.COMPLETED if completed > 0 else TaskStatus.FAILED
        final_msg = f"爬取完成！成功: {completed} 条" if completed > 0 else "爬取失败"
        if failed > 0:
            final_msg += f"，失败: {failed} 条"

        await task_manager.update_task(task_id, status=final_status, message=final_msg)
        await task_manager.clear_current_task()


async def check_allccs_health(username: str = "123", password: str = "123456") -> Dict:
    """检查 AllCCS 连接"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "http://allccs.zhulab.cn/login",
                data={"User": username, "Pass": password, "Remember": "false"},
                headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
                timeout=aiohttp.ClientTimeout(total=15)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get("no") == 0:
                        return {"status": "ok", "message": "AllCCS 连接正常"}
                    return {"status": "error", "message": f"登录失败: {result.get('data')}"}
                return {"status": "error", "message": f"HTTP {response.status}"}
    except asyncio.TimeoutError:
        return {"status": "error", "message": "连接超时"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
