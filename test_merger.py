#!/usr/bin/env python3
import os
import sys
import subprocess
from PyPDF2 import PdfReader

# 导入PDF合并器的核心函数
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdf_merger import parse_page_range, merge_pdfs


def verify_pdf_content(pdf_path, expected_page_sources):
    """
    验证PDF的内容是否符合预期
    返回: (是否成功, 详细信息)
    """
    print(f"\n正在验证: {pdf_path}")
    print("-" * 60)
    
    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        expected_total = len(expected_page_sources)
        
        print(f"  实际总页数: {total_pages}")
        print(f"  预期总页数: {expected_total}")
        
        if total_pages != expected_total:
            return False, f"页数不匹配: 预期 {expected_total} 页，实际 {total_pages} 页"
        
        # 验证每一页
        all_pass = True
        details = []
        
        for page_idx in range(total_pages):
            expected = expected_page_sources[page_idx]
            page = reader.pages[page_idx]
            
            # 提取页面文本
            text = page.extract_text()
            
            # 检查是否包含预期的标识
            # 预期格式: {"file": "pdf_2pages.pdf", "page": 1, "label": "PDF A"}
            has_file = expected["file"] in text
            has_page = f"Page {expected['page']}" in text
            has_label = expected["label"] in text
            
            status = "✓" if (has_file and has_page and has_label) else "✗"
            
            if status == "✗":
                all_pass = False
            
            detail = (
                f"  {status} 页面 {page_idx + 1}: "
                f"预期来自 {expected['file']} 第 {expected['page']} 页 "
                f"({expected['label']})"
            )
            details.append(detail)
            
            if status == "✗":
                details.append(f"        检测到的文本: {text[:200]}...")
        
        for d in details:
            print(d)
        
        if all_pass:
            return True, "所有页面验证通过！"
        else:
            return False, "部分页面验证失败！"
            
    except Exception as e:
        return False, f"验证过程出错: {e}"


def run_test():
    """
    运行完整的测试流程
    """
    print("=" * 70)
    print("PDF 合并器 - 自动化测试")
    print("=" * 70)
    
    test_dir = "/Volumes/Data/PROJECT/GSB/26_4_29/8021/test_pdfs"
    output_dir = "/Volumes/Data/PROJECT/GSB/26_4_29/8021/test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    # 步骤1: 生成测试PDF
    print("\n[步骤1/4] 生成测试PDF文件...")
    result = subprocess.run(
        [sys.executable, "/Volumes/Data/PROJECT/GSB/26_4_29/8021/generate_test_pdfs.py"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"  ✗ 生成测试PDF失败: {result.stderr}")
        return False
    print("  ✓ 测试PDF生成成功")
    
    # 步骤2: 准备合并配置
    print("\n[步骤2/4] 准备合并配置...")
    
    # 测试场景:
    # - pdf_2pages.pdf (2页): 全部使用
    # - pdf_3pages.pdf (3页): 只使用第1页
    # - pdf_4pages.pdf (4页): 全部使用
    
    inputs = [
        {
            'file_path': os.path.join(test_dir, "pdf_2pages.pdf"),
            'pages': [0, 1]  # 第1和第2页
        },
        {
            'file_path': os.path.join(test_dir, "pdf_3pages.pdf"),
            'pages': [0]  # 只取第1页
        },
        {
            'file_path': os.path.join(test_dir, "pdf_4pages.pdf"),
            'pages': [0, 1, 2, 3]  # 全部4页
        }
    ]
    
    output_path = os.path.join(output_dir, "merged_test.pdf")
    
    print("  合并配置:")
    print(f"    1. pdf_2pages.pdf -> 全部 2 页")
    print(f"    2. pdf_3pages.pdf -> 只取第 1 页")
    print(f"    3. pdf_4pages.pdf -> 全部 4 页")
    print(f"  预期总页数: 2 + 1 + 4 = 7 页")
    
    # 步骤3: 执行合并
    print("\n[步骤3/4] 执行PDF合并...")
    try:
        page_info = merge_pdfs(inputs, output_path)
        print(f"  ✓ 合并成功，生成 {len(page_info)} 页")
    except Exception as e:
        print(f"  ✗ 合并失败: {e}")
        return False
    
    # 步骤4: 验证结果
    print("\n[步骤4/4] 验证合并结果...")
    
    # 定义预期的页面来源
    expected_page_sources = [
        # 来自 pdf_2pages.pdf 的 2 页
        {"file": "pdf_2pages.pdf", "page": 1, "label": "PDF A"},
        {"file": "pdf_2pages.pdf", "page": 2, "label": "PDF A"},
        # 来自 pdf_3pages.pdf 的 1 页
        {"file": "pdf_3pages.pdf", "page": 1, "label": "PDF B"},
        # 来自 pdf_4pages.pdf 的 4 页
        {"file": "pdf_4pages.pdf", "page": 1, "label": "PDF C"},
        {"file": "pdf_4pages.pdf", "page": 2, "label": "PDF C"},
        {"file": "pdf_4pages.pdf", "page": 3, "label": "PDF C"},
        {"file": "pdf_4pages.pdf", "page": 4, "label": "PDF C"},
    ]
    
    success, message = verify_pdf_content(output_path, expected_page_sources)
    
    print("\n" + "=" * 70)
    if success:
        print("✓ 测试通过！")
        print(f"  输出文件: {output_path}")
        print(f"  {message}")
    else:
        print("✗ 测试失败！")
        print(f"  {message}")
    print("=" * 70)
    
    return success


if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
