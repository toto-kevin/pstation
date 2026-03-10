# generate_icons.py
from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """创建深色主题的AI Agent图标"""
    # 创建深色背景
    img = Image.new('RGB', (size, size), '#0a0a0a')
    draw = ImageDraw.Draw(img)
    
    # 计算比例
    padding = size // 8
    center = size // 2
    
    # 绘制外圈发光效果
    for i in range(3):
        glow_size = size // 2 - padding + (i * 2)
        alpha = 80 - i * 20
        draw.ellipse(
            [center - glow_size, center - glow_size, 
             center + glow_size, center + glow_size],
            outline=(0, 122, 255, alpha),  # 蓝色发光
            width=2
        )
    
    # 绘制主圆形背景
    main_radius = size // 2 - padding
    draw.ellipse(
        [center - main_radius, center - main_radius,
         center + main_radius, center + main_radius],
        fill='#1c1c1e',  # 卡片背景色
        outline='#007AFF',
        width=3
    )
    
    # 绘制机器人/AI符号
    # 头部圆形
    head_radius = main_radius // 3
    head_y = center - head_radius // 2
    draw.ellipse(
        [center - head_radius, head_y - head_radius,
         center + head_radius, head_y + head_radius],
        fill='#007AFF'
    )
    
    # 眼睛
    eye_size = head_radius // 4
    left_eye_x = center - head_radius // 2
    right_eye_x = center + head_radius // 2
    eye_y = head_y
    
    draw.ellipse(
        [left_eye_x - eye_size, eye_y - eye_size,
         left_eye_x + eye_size, eye_y + eye_size],
        fill='white'
    )
    draw.ellipse(
        [right_eye_x - eye_size, eye_y - eye_size,
         right_eye_x + eye_size, eye_y + eye_size],
        fill='white'
    )
    
    # 身体/底座
    body_width = head_radius * 1.5
    body_height = head_radius
    body_top = head_y + head_radius + padding // 2
    
    draw.rounded_rectangle(
        [center - body_width//2, body_top,
         center + body_width//2, body_top + body_height],
        radius=10,
        fill='#2c2c2e',
        outline='#007AFF',
        width=2
    )
    
    # 天线
    antenna_height = head_radius
    draw.line(
        [center, head_y - head_radius, center, head_y - head_radius - antenna_height],
        fill='#007AFF',
        width=3
    )
    draw.ellipse(
        [center - 3, head_y - head_radius - antenna_height - 6,
         center + 3, head_y - head_radius - antenna_height],
        fill='#007AFF'
    )
    
    # 保存
    img.save(output_path, 'PNG', quality=95)
    print(f"✓ 生成: {output_path} ({size}x{size})")

def generate_all_icons():
    """生成所有需要的图标尺寸"""
    sizes = [72, 96, 128, 144, 152, 167, 180, 192, 384, 512]
    
    # 创建输出目录
    output_dir = "icons"
    os.makedirs(output_dir, exist_ok=True)
    
    print("🎨 生成PWA图标...")
    
    for size in sizes:
        output_path = os.path.join(output_dir, f"icon-{size}x{size}.png")
        create_icon(size, output_path)
    
    # 生成maskable版本（Android自适应图标）
    create_maskable_icon(192, os.path.join(output_dir, "icon-maskable.png"))
    
    print(f"\n✅ 完成！共生成 {len(sizes) + 1} 个图标")
    print(f"📁 输出目录: {os.path.abspath(output_dir)}")

def create_maskable_icon(size, output_path):
    """创建Android自适应图标（安全边距更大）"""
    img = Image.new('RGB', (size, size), '#0a0a0a')
    draw = ImageDraw.Draw(img)
    
    # 更大的padding，确保在maskable形状中完整显示
    padding = size // 5
    center = size // 2
    main_radius = size // 2 - padding
    
    # 简化版图标
    draw.ellipse(
        [center - main_radius, center - main_radius,
         center + main_radius, center + main_radius],
        fill='#1c1c1e',
        outline='#007AFF',
        width=3
    )
    
    # 简单的AI符号
    inner_radius = main_radius // 2
    draw.ellipse(
        [center - inner_radius, center - inner_radius,
         center + inner_radius, center + inner_radius],
        fill='#007AFF'
    )
    
    # 中心点
    dot_size = inner_radius // 3
    draw.ellipse(
        [center - dot_size, center - dot_size,
         center + dot_size, center + dot_size],
        fill='white'
    )
    
    img.save(output_path, 'PNG')
    print(f"✓ 生成: {output_path} (maskable)")

if __name__ == "__main__":
    generate_all_icons()
