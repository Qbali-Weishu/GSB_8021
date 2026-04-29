#!/usr/bin/env python3
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


def create_test_pdf(file_path, page_count, label):
    """
    创建测试PDF文件，每页都有明确的标识
    """
    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter
    
    for page_num in range(1, page_count + 1):
        # 设置字体和大小
        c.setFont("Helvetica-Bold", 36)
        
        # 页面标题
        c.drawCentredString(width / 2, height - inch * 2, f"{label}")
        
        # 页码
        c.setFont("Helvetica-Bold", 72)
        c.drawCentredString(width / 2, height / 2, f"Page {page_num}")
        
        # 详细信息
        c.setFont("Helvetica", 14)
        c.drawCentredString(width / 2, height - inch * 4, f"File: {os.path.basename(file_path)}")
        c.drawCentredString(width / 2, height - inch * 4.5, f"Total Pages: {page_count}")
        
        # 底部标识
        c.setFont("Helvetica", 12)
        c.drawCentredString(width / 2, inch, f"[Generated Test PDF - {label}]")
        
        # 添加边框以便识别
        c.setStrokeColorRGB(0, 0, 0)
        c.setLineWidth(3)
        c.rect(inch * 0.5, inch * 0.5, width - inch, height - inch)
        
        c.showPage()
    
    c.save()
    print(f"✓ 已创建: {file_path} ({page_count} 页)")


def main():
    # 使用相对路径，基于当前脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    test_dir = os.path.join(script_dir, "test_pdfs")
    os.makedirs(test_dir, exist_ok=True)
    
    print("=" * 60)
    print("生成测试PDF文件")
    print("=" * 60)
    
    # 创建3个测试PDF
    # 文件1: 2页 (封面)
    create_test_pdf(
        os.path.join(test_dir, "pdf_2pages.pdf"),
        page_count=2,
        label="PDF A (2 Pages)"
    )
    
    # 文件2: 3页 (目录)
    create_test_pdf(
        os.path.join(test_dir, "pdf_3pages.pdf"),
        page_count=3,
        label="PDF B (3 Pages)"
    )
    
    # 文件3: 4页 (正文)
    create_test_pdf(
        os.path.join(test_dir, "pdf_4pages.pdf"),
        page_count=4,
        label="PDF C (4 Pages)"
    )
    
    print("\n" + "=" * 60)
    print("测试PDF文件已生成:")
    print("=" * 60)
    print(f"  输出目录: {test_dir}")
    print(f"  1. pdf_2pages.pdf  - 2 页 (测试用例: 全部使用)")
    print(f"  2. pdf_3pages.pdf  - 3 页 (测试用例: 只使用第1页)")
    print(f"  3. pdf_4pages.pdf  - 4 页 (测试用例: 全部使用)")
    print("=" * 60)


if __name__ == "__main__":
    main()