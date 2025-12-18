@echo off
chcp 65001 >nul
echo ==========================================
echo   DeepMet2.0 - 一键启动
echo ==========================================
echo.

echo [1/3] 停止旧容器...
docker-compose down 2>nul

echo.
echo [2/3] 构建并启动服务...
echo       (首次启动需要几分钟下载镜像)
docker-compose up -d --build

echo.
echo [3/3] 等待服务启动...
echo       正在初始化数据库和导入数据...
timeout /t 20 /nobreak >nul

echo.
echo ==========================================
echo   启动完成!
echo ==========================================
echo.
echo   前端界面: http://localhost:5173
echo   后端API:  http://localhost:8000
echo   API文档:  http://localhost:8000/docs
echo.
echo   提示:
echo   - 查看日志: docker-compose logs -f
echo   - 停止服务: 双击 stop.bat
echo   - 首次访问可能需要等待前端编译完成
echo ==========================================
echo.

echo 按任意键打开浏览器访问前端...
pause >nul
start http://localhost:5173
