# generate_from_logo.py
from PIL import Image
import os

def generate_icons_from_logo(logo_path):
    """从现有logo生成所有PWA图标"""
    if not os.path.exists(logo_path):
        print(f"错误: 找不到 {logo_path}")
        return
    
    # 打开原始logo
    logo = Image.open(logo_path)
    
    # 确保是RGBA模式
    if logo.mode != 'RGBA':
        logo = logo.convert('RGBA')
    
    # 创建输出目录
    output_dir = "icons"
    os.makedirs(output_dir, exist_ok=True)
    
    # 需要的尺寸
    sizes = [72, 96, 128, 144, 152, 167, 180, 192, 384, 512]
    
    print(f"🎨 从 {logo_path} 生成图标...")
    
    for size in sizes:
        # 创建方形画布
        canvas = Image.new('RGBA', (size, size), '#0a0a0a')
        
        # 调整logo大小（保持比例，留边距）
        padding = size // 10
        max_size = size - (padding * 2)
        
        # 按比例缩放
        logo.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        # 居中粘贴
        x = (size - logo.width) // 2
        y = (size - logo.height) // 2
        canvas.paste(logo, (x, y), logo)
        
        # 转换为RGB（去除透明）保存
        final = Image.new('RGB', (size, size), '#0a0a0a')
        final.paste(canvas, mask=canvas.split()[3])  # 使用alpha通道作为mask
        
        output_path = os.path.join(output_dir, f"icon-{size}x{size}.png")
        final.save(output_path, 'PNG', quality=95)
        print(f"✓ {size}x{size}")
    
    print(f"\n✅ 完成！图标保存在: {os.path.abspath(output_dir)}")

if __name__ == "__main__":
    # 使用您的logo.png
    generate_icons_from_logo("logo.png")
