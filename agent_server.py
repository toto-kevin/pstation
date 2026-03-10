# agent_server.py
import asyncio
import json
import websockets
import pyautogui
import os
import subprocess
import hashlib
from pathlib import Path
from fastapi import FastAPI, WebSocket, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# ==================== 配置区域 ====================
# 本地测试令牌 - 建议修改为您生成的令牌
VALID_TOKEN = "yrtr-znj0-4es8"  # ← 修改这里！

# 是否允许空令牌（仅本地调试，生产环境请设为False）
ALLOW_EMPTY_TOKEN = False

# 服务器配置
HOST = "0.0.0.0"  # 允许所有IP访问，方便手机连接
PORT = 8765
# =================================================

print(f"🔐 当前安全令牌: {VALID_TOKEN}")
print(f"📱 手机端连接时请使用此令牌")

app = FastAPI(title="AI Agent 远程控制")

# 允许跨域（PWA需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WorkstationAgent:
    def __init__(self):
        self.screenshot_dir = "./screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
    async def execute_command(self, command_type: str, params: dict):
        """执行各类系统命令"""
        try:
            if command_type == "mouse_click":
                x, y = params.get("x"), params.get("y")
                pyautogui.click(x, y)
                return {"status": "success", "action": f"点击坐标 ({x}, {y})"}
                
            elif command_type == "type_text":
                text = params.get("text", "")
                pyautogui.typewrite(text, interval=0.01)
                return {"status": "success", "action": f"输入: {text[:20]}..."}
                
            elif command_type == "key_press":
                key = params.get("key")
                pyautogui.press(key)
                return {"status": "success", "action": f"按键: {key}"}
                
            elif command_type == "screenshot":
                timestamp = asyncio.get_event_loop().time()
                filename = f"screen_{int(timestamp)}.png"
                filepath = os.path.join(self.screenshot_dir, filename)
                
                screenshot = pyautogui.screenshot()
                screenshot.save(filepath)
                
                # 返回base64编码的图片（小图预览）
                import base64
                from io import BytesIO
                buffered = BytesIO()
                screenshot.save(buffered, format="PNG")
                img_str = base64.b64encode(buffered.getvalue()).decode()
                
                return {
                    "status": "success", 
                    "action": "屏幕截图",
                    "screenshot_data": f"data:image/png;base64,{img_str}",
                    "filename": filename
                }
                
            elif command_type == "open_app":
                app_name = params.get("app")
                system = os.name
                
                if system == 'nt':  # Windows
                    if app_name.lower() in ['chrome', 'browser']:
                        subprocess.Popen("start chrome", shell=True)
                    elif app_name.lower() in ['vscode', 'code']:
                        subprocess.Popen("code", shell=True)
                    elif app_name.lower() in ['notepad', '记事本']:
                        subprocess.Popen("notepad", shell=True)
                    else:
                        subprocess.Popen(f"start {app_name}", shell=True)
                else:  # Mac/Linux
                    subprocess.Popen(["open", "-a", app_name])
                    
                return {"status": "success", "action": f"打开应用: {app_name}"}
                
            elif command_type == "list_files":
                path = params.get("path", ".")
                if not os.path.exists(path):
                    return {"status": "error", "message": f"路径不存在: {path}"}
                    
                files = []
                for item in os.listdir(path):
                    full_path = os.path.join(path, item)
                    files.append({
                        "name": item,
                        "type": "folder" if os.path.isdir(full_path) else "file",
                        "size": os.path.getsize(full_path) if os.path.isfile(full_path) else None
                    })
                return {"status": "success", "files": files, "path": path}
                
            elif command_type == "read_file":
                file_path = params.get("path")
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    return {"status": "success", "content": content[:10000]}  # 限制10KB
                except Exception as e:
                    return {"status": "error", "message": str(e)}
                
            elif command_type == "run_script":
                script = params.get("script")
                result = subprocess.run(
                    script, 
                    shell=True, 
                    capture_output=True, 
                    text=True, 
                    timeout=30,
                    encoding='utf-8',
                    errors='ignore'
                )
                return {
                    "status": "success",
                    "action": f"执行: {script[:30]}...",
                    "stdout": result.stdout[:2000],  # 限制输出长度
                    "stderr": result.stderr[:1000],
                    "returncode": result.returncode
                }
                
            elif command_type == "get_system_info":
                import platform
                return {
                    "status": "success",
                    "platform": platform.system(),
                    "machine": platform.machine(),
                    "hostname": platform.node()
                }
                
            else:
                return {"status": "error", "message": "未知命令"}
                
        except Exception as e:
            return {"status": "error", "message": str(e)}

agent = WorkstationAgent()

# 简化的令牌验证（支持通过URL参数传递）
async def verify_token(token: str = Query(None)):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少访问令牌"
        )
    if token != VALID_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无效的访问令牌"
        )
    return token

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(None)):
    # 验证令牌
    if not token or token != VALID_TOKEN:
        await websocket.close(code=4001, reason="Invalid token")
        return
        
    await websocket.accept()
    client_ip = websocket.client.host
    print(f"📱 新连接来自: {client_ip}")
    
    try:
        while True:
            # 接收手机端指令
            data = await websocket.receive_json()
            command = data.get("command")
            params = data.get("params", {})
            
            print(f"📥 收到命令: {command} from {client_ip}")
            
            # 执行命令
            result = await agent.execute_command(command, params)
            
            # 发送结果回手机
            await websocket.send_json(result)
            print(f"📤 发送结果: {result['status']}")
            
    except websockets.exceptions.ConnectionClosed:
        print(f"🔌 连接关闭: {client_ip}")
    except Exception as e:
        print(f"❌ 错误: {e}")
        await websocket.close()

# HTTP API备用（用于简单请求）
@app.get("/api/status")
async def status():
    return {"status": "running", "token_required": True}

@app.post("/api/execute")
async def execute_http(command: dict, token: str = Depends(verify_token)):
    return await agent.execute_command(command["type"], command.get("params", {}))

if __name__ == "__main__":
    import uvicorn
    
    print(f"🚀 启动 AI Agent 服务器...")
    print(f"📡 监听地址: http://{HOST}:{PORT}")
    print(f"🔗 WebSocket: ws://{HOST}:{PORT}/ws?token=您的令牌")
    print(f"🛑 按 Ctrl+C 停止")
    
    uvicorn.run(app, host=HOST, port=PORT)
