# process_csv_files.py
import os
import csv
import re

# === 配置参数区域 ===
CSV_FOLDER_PATH = r"D:\zjj\vscode\Graduation_Project\make-csv"
OUTPUT_FILE_PATH = r"D:\zjj\vscode\Graduation_Project\cleaning\merged_clusters.csv"
# === 配置结束 ===

def extract_base_name(filename):
    """
    从文件名中提取基础名称（去除数字后缀和其他扩展名）
    例如: gate-clusters02.csv -> gate
         test123.csv -> test
    """
    # 获取不带扩展名的文件名
    name_without_ext = os.path.splitext(filename)[0]
    
    # 移除数字后缀（如 -clusters02, _02, 123 等）
    base_name = re.sub(r'[-_]*[0-9]+$', '', name_without_ext)
    
    # 移除特定后缀如 -clusters, _clusters 等
    base_name = re.sub(r'[-_]*(clusters?|data|points).*$', '', base_name, flags=re.IGNORECASE)
    
    # 提取字母部分作为最终的基础名称
    letters = re.findall(r'[a-zA-Z]+', base_name)
    
    if letters:
        return ''.join(letters).lower()
    else:
        # 如果没有字母，使用原始文件名的一部分
        clean_name = re.sub(r'[^a-zA-Z0-9]', '', name_without_ext)[:5] or 'default'
        return clean_name.lower()

def generate_global_id(prefix, number):
    """生成全局ID"""
    formatted_number = str(number).zfill(7)
    return f"{prefix}{formatted_number}"

def process_and_merge_csv_files(folder_path, output_path):
    """
    处理文件夹中的所有CSV文件并合并成一个新的CSV文件
    """
    if not os.path.exists(folder_path):
        print(f"文件夹不存在: {folder_path}")
        return False
    
    # 获取所有CSV文件（按文件名排序以保证顺序一致）
    csv_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.csv')]
    csv_files.sort()
    
    if not csv_files:
        print(f"在 {folder_path} 中未找到CSV文件")
        return False
    
    print(f"找到 {len(csv_files)} 个CSV文件:")
    for csv_file in csv_files:
        print(f"  - {csv_file}")
    
    print("\n开始处理并合并...")
    
    # 创建输出目录（如果不存在）
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # 全局计数器，用于生成连续的Global_id
    global_counter = 1
    merged_rows = []
    
    # 处理每个CSV文件
    for csv_file in csv_files:
        file_path = os.path.join(folder_path, csv_file)
        base_name = extract_base_name(csv_file)
        
        try:
            # 读取CSV文件
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                # 处理每一行
                for row in reader:
                    # 更新Name列为提取的基础名称
                    row['Name'] = base_name
                    
                    # 生成新的Global_id（使用全局计数器）
                    new_global_id = generate_global_id(base_name, global_counter)
                    row['Global_id'] = new_global_id
                    
                    # 添加到合并列表
                    merged_rows.append(row)
                    
                    # 增加全局计数器
                    global_counter += 1
            
            print(f"已处理文件: {csv_file} (基础名称: {base_name})")
            
        except Exception as e:
            print(f"处理文件 {csv_file} 时出错: {e}")
            continue
    
    if not merged_rows:
        print("没有数据需要写入")
        return False
    
    # 写入合并后的CSV文件
    try:
        # 使用第一个行的字段名作为表头
        fieldnames = ['Name', 'Global_id', 'Center_X', 'Center_Y', 'Center_Z', 'Point_Count']
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # 写入所有行
            for row in merged_rows:
                # 确保字段顺序正确
                ordered_row = {field: row.get(field, '') for field in fieldnames}
                writer.writerow(ordered_row)
        
        print(f"\n合并完成! 总共处理了 {len(merged_rows)} 行数据")
        print(f"输出文件已保存到: {output_path}")
        return True
        
    except Exception as e:
        print(f"写入合并文件时出错: {e}")
        return False

def main():
    print("=== CSV文件合并处理工具 ===")
    print(f"输入目录: {CSV_FOLDER_PATH}")
    print(f"输出文件: {OUTPUT_FILE_PATH}")
    print("-" * 50)
    
    success = process_and_merge_csv_files(CSV_FOLDER_PATH, OUTPUT_FILE_PATH)
    
    if success:
        print("\n处理完成!")
    else:
        print("\n处理失败!")

if __name__ == "__main__":
    main()