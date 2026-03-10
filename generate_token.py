# generate_token.py
import secrets
import hashlib
import base64

def generate_token():
    """生成安全的随机令牌"""
    # 生成32字节随机数
    random_bytes = secrets.token_bytes(32)
    # 转为base64便于使用
    token = base64.urlsafe_b64encode(random_bytes).decode('utf-8').rstrip('=')
    return token

def generate_simple_token():
    """生成易记的简单令牌（本地测试用）"""
    import random
    import string
    # 生成类似 xxxx-xxxx-xxxx 格式
    parts = []
    for _ in range(3):
        part = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        parts.append(part)
    return '-'.join(parts)

if __name__ == "__main__":
    print("🔐 安全令牌生成器")
    print("-" * 40)
    
    simple = generate_simple_token()
    print(f"简单令牌（推荐本地测试）: {simple}")
    
    secure = generate_token()
    print(f"高强度令牌（生产环境）: {secure[:20]}...")
    
    print("-" * 40)
    print("💡 使用方式:")
    print("1. 复制上方令牌")
    print("2. 填入手机端PWA的'访问令牌'字段")
    print("3. 确保Python服务端使用相同令牌")
