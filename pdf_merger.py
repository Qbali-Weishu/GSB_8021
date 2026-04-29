#!/usr/bin/env python3
import os
import sys
from PyPDF2 import PdfReader, PdfWriter


def parse_page_range(page_range, total_pages):
    """
    解析页码范围，返回要提取的页码列表（从0开始的索引）
    支持的格式：
    - "all" 或 "" - 所有页
    - "1" - 第1页
    - "1,3,5" - 第1,3,5页
    - "1-5" - 第1到5页
    - "1-3,5,7-9" - 组合
    自动处理：
    - 多余空格：如 " 1 , 3 - 5 "
    - 无效输入：抛出明确的异常
    """
    if not page_range or page_range.strip().lower() == "all":
        return list(range(total_pages))
    
    # 清洗输入：去除所有空格
    page_range = page_range.replace(" ", "")
    
    if not page_range:
        return list(range(total_pages))
    
    pages = []
    parts = page_range.split(",")
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        try:
            if "-" in part:
                # 处理范围格式，如 "1-5"
                range_parts = part.split("-")
                if len(range_parts) != 2:
                    raise ValueError(f"无效的范围格式: '{part}'")
                
                start_str, end_str = range_parts
                start_str = start_str.strip()
                end_str = end_str.strip()
                
                if not start_str or not end_str:
                    raise ValueError(f"无效的范围格式: '{part}'")
                
                try:
                    start = int(start_str) - 1
                    end = int(end_str) - 1
                except ValueError:
                    raise ValueError(f"页码必须是数字: '{part}'")
                
                if start < 0:
                    start = 0
                if end >= total_pages:
                    end = total_pages - 1
                
                if start > end:
                    raise ValueError(f"起始页码不能大于结束页码: '{part}'")
                
                pages.extend(range(start, end + 1))
            else:
                # 处理单个页码
                try:
                    page_num = int(part) - 1
                except ValueError:
                    raise ValueError(f"页码必须是数字: '{part}'")
                
                if page_num < 0:
                    raise ValueError(f"页码不能小于1: '{part}'")
                
                if page_num >= total_pages:
                    raise ValueError(f"页码超出范围: '{part}' (文件共 {total_pages} 页)")
                
                pages.append(page_num)
        
        except ValueError as e:
            raise ValueError(f"解析页码范围失败: {e}")
    
    # 去重并保持顺序
    seen = set()
    result = []
    for p in pages:
        if p not in seen:
            seen.add(p)
            result.append(p)
    
    # 排序
    result.sort()
    
    return result


def collect_inputs():
    """
    循环收集用户输入的PDF文件和页码范围
    """
    inputs = []
    file_count = 0
    
    print("=" * 60)
    print("PDF 合并器 - 输入模式")
    print("=" * 60)
    print("请依次输入要合并的PDF文件：")
    print("  - 每次输入一个PDF文件路径")
    print("  - 然后输入要提取的页码范围（如：1,3-5 或 all）")
    print("  - 输入 'done' 作为文件路径结束输入")
    print("=" * 60)
    
    while True:
        file_count += 1
        print(f"\n第 {file_count} 个文件:")
        
        # 输入文件路径
        file_path = input("PDF文件路径 (输入 'done' 结束): ").strip()
        
        if file_path.lower() == 'done':
            if file_count == 1:
                print("未输入任何文件，请先输入至少一个PDF文件。")
                file_count -= 1
                continue
            break
        
        if not file_path:
            print("文件路径不能为空，请重新输入。")
            file_count -= 1
            continue
        
        if not os.path.exists(file_path):
            print(f"错误: 文件 '{file_path}' 不存在。")
            file_count -= 1
            continue
        
        # 检查是否为PDF文件
        if not file_path.lower().endswith('.pdf'):
            print(f"警告: 文件 '{file_path}' 看起来不是PDF文件。")
            confirm = input("是否继续？(y/n): ").strip().lower()
            if confirm != 'y':
                file_count -= 1
                continue
        
        # 获取PDF总页数
        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
        except Exception as e:
            print(f"错误: 无法读取PDF文件 '{file_path}': {e}")
            file_count -= 1
            continue
        
        print(f"  文件总页数: {total_pages}")
        
        # 输入页码范围
        page_range = input("要提取的页码范围 (如: 1,3-5 或 all): ").strip()
        
        try:
            pages = parse_page_range(page_range, total_pages)
        except ValueError as e:
            print(f"错误: 页码范围格式无效: {e}")
            file_count -= 1
            continue
        
        if not pages:
            print("错误: 没有有效的页码被选中。")
            file_count -= 1
            continue
        
        # 显示要提取的页码（转换为1开始的页码）
        display_pages = [p + 1 for p in pages]
        print(f"  将要提取的页码: {display_pages}")
        
        inputs.append({
            'file_path': file_path,
            'pages': pages
        })
    
    return inputs


def merge_pdfs(inputs, output_path):
    """
    合并PDF文件
    """
    writer = PdfWriter()
    page_info = []
    
    for idx, item in enumerate(inputs):
        file_path = item['file_path']
        pages = item['pages']
        
        try:
            reader = PdfReader(file_path)
            
            for page_idx in pages:
                writer.add_page(reader.pages[page_idx])
                page_info.append({
                    'source_file': file_path,
                    'source_page': page_idx + 1  # 转换为1开始的页码
                })
                
            print(f"✓ 已添加: {os.path.basename(file_path)} (页码 {[p+1 for p in pages]})")
            
        except Exception as e:
            print(f"✗ 处理文件 '{file_path}' 时出错: {e}")
            raise
    
    # 写入输出文件
    try:
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        print(f"\n✓ PDF已合并到: {output_path}")
    except Exception as e:
        print(f"✗ 写入输出文件时出错: {e}")
        raise
    
    return page_info


def main():
    # 收集输入
    inputs = collect_inputs()
    
    if not inputs:
        print("没有要合并的文件。")
        sys.exit(1)
    
    # 显示确认信息
    print("\n" + "=" * 60)
    print("输入摘要:")
    print("=" * 60)
    
    total_pages_to_merge = 0
    for idx, item in enumerate(inputs, 1):
        file_name = os.path.basename(item['file_path'])
        pages = [p + 1 for p in item['pages']]
        total_pages_to_merge += len(pages)
        print(f"  {idx}. {file_name} -> 页码 {pages}")
    
    print(f"\n总计: {len(inputs)} 个文件，{total_pages_to_merge} 页")
    print("=" * 60)
    
    # 确认是否继续
    confirm = input("\n确认开始合并？(y/n): ").strip().lower()
    if confirm != 'y':
        print("操作已取消。")
        sys.exit(0)
    
    # 输入输出文件路径
    output_path = input("\n输出PDF文件路径: ").strip()
    if not output_path:
        output_path = "merged_output.pdf"
        print(f"使用默认输出路径: {output_path}")
    
    # 确保输出路径有.pdf扩展名
    if not output_path.lower().endswith('.pdf'):
        output_path += '.pdf'
    
    # 检查输出文件是否已存在，询问是否覆盖
    if os.path.exists(output_path):
        print(f"\n警告: 输出文件已存在: {output_path}")
        overwrite = input("是否覆盖该文件？(y/n): ").strip().lower()
        if overwrite != 'y':
            print("操作已取消。")
            sys.exit(0)
    
    # 执行合并
    print("\n开始合并...")
    try:
        page_info = merge_pdfs(inputs, output_path)
        
        print("\n" + "=" * 60)
        print("合并完成！")
        print("=" * 60)
        print(f"输出文件: {output_path}")
        print(f"总页数: {len(page_info)}")
        print("\n页面来源:")
        for idx, info in enumerate(page_info, 1):
            file_name = os.path.basename(info['source_file'])
            print(f"  页面 {idx}: {file_name} (原页码 {info['source_page']})")
        
    except Exception as e:
        print(f"合并失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()