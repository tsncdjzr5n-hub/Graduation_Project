# las_birch_clustering.py
import numpy as np
import pandas as pd
import laspy
from sklearn.cluster import Birch
import os
import re
import csv
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# === 配置参数区域 ===
# 输入输出路径配置
LAS_FILE_PATH = r"D:\zjj\vscode\Graduation_Project\las-cloud\telegragh_pole02.las"
CSV_FILE_PATH = r"D:\zjj\vscode\Graduation_Project\make-csv\telegraph_pole01_clusters02.csv"

# Birch聚类参数配置
BRICH_THRESHOLD = 3.5       # 聚类半径阈值
BRICH_BRANCHING_FACTOR = 50 # 分支因子
MIN_POINTS_PER_CLUSTER = 1200 # 每个聚类最小点数

# === 配置结束 ===

def read_las_file(file_path):
    """
    读取LAS文件中的点云数据
    """
    try:
        # 使用laspy读取LAS文件
        with laspy.open(file_path) as las_file:
            las = las_file.read()
            # 提取XYZ坐标
            points = np.vstack((las.x, las.y, las.z)).T
            print(f"成功读取 {len(points)} 个点")
            return points
    except Exception as e:
        print(f"读取LAS文件时出错: {e}")
        return None

def perform_birch_clustering(points, threshold, branching_factor):
    """
    使用Birch算法进行点云聚类
    """
    try:
        # 创建Birch聚类器
        birch = Birch(
            threshold=threshold,
            branching_factor=branching_factor,
            n_clusters=None  # 自动确定聚类数量
        )
        
        # 执行聚类
        cluster_labels = birch.fit_predict(points)
        n_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
        print(f"Birch聚类完成，共识别到 {n_clusters} 个聚类")
        
        return cluster_labels
    except Exception as e:
        print(f"Birch聚类时出错: {e}")
        return None

def extract_cluster_info(points, labels, min_points_per_cluster):
    """
    提取每个聚类的信息（中心点、点数等）
    """
    clusters = []
    
    # 获取唯一的聚类标签（排除噪声点-1）
    unique_labels = set(labels)
    if -1 in unique_labels:
        unique_labels.remove(-1)
    
    for label in unique_labels:
        # 获取属于当前聚类的所有点
        cluster_points = points[labels == label]
        
        # 如果点数少于阈值，则跳过
        if len(cluster_points) < min_points_per_cluster:
            continue
            
        # 计算聚类中心
        center = np.mean(cluster_points, axis=0)
        
        # 添加聚类信息
        clusters.append({
            "id": int(label),
            "name": f"cluster_{label}",
            "center": center.tolist(),
            "count": len(cluster_points)
        })
    
    print(f"提取了 {len(clusters)} 个有效聚类信息")
    return clusters

def visualize_clusters(points, labels, clusters):
    """
    可视化聚类结果
    """
    try:
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        # 绘制所有点云数据，使用灰色显示未分类的点
        noise_mask = labels == -1
        if np.any(noise_mask):
            noise_points = points[noise_mask]
            ax.scatter(noise_points[:, 0], noise_points[:, 1], noise_points[:, 2], 
                      c='lightgray', s=0.1, alpha=0.5, label='Noise')
        
        # 为每个聚类分配不同颜色
        unique_labels = set(labels)
        if -1 in unique_labels:
            unique_labels.remove(-1)
            
        colors = plt.cm.tab10(np.linspace(0, 1, len(unique_labels)))
        
        for i, label in enumerate(unique_labels):
            cluster_mask = labels == label
            cluster_points = points[cluster_mask]
            
            # 查找对应聚类信息以获取点数
            cluster_info = next((c for c in clusters if c["id"] == label), None)
            point_count = cluster_info["count"] if cluster_info else len(cluster_points)
            
            ax.scatter(cluster_points[:, 0], cluster_points[:, 1], cluster_points[:, 2], 
                      c=[colors[i]], s=0.5, alpha=0.8, 
                      label=f'Cluster {label} ({point_count} pts)')
        
        ax.set_xlabel('X Coordinate')
        ax.set_ylabel('Y Coordinate')
        ax.set_zlabel('Z Coordinate')
        ax.set_title('Point Cloud Clustering Results (Birch Algorithm)')
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        
        plt.tight_layout()
        plt.show()
        
    except Exception as e:
        print(f"可视化聚类结果时出错: {e}")

def create_enhanced_csv(las_file_path, csv_file_path, clusters):
    """
    创建增强版CSV文件，包含完整聚类信息
    """
    filename = os.path.basename(las_file_path)
    name_without_ext = os.path.splitext(filename)[0]
    prefix = extract_prefix_from_filename(filename)
    
    # 确保CSV文件的目录存在
    csv_dir = os.path.dirname(csv_file_path)
    if csv_dir:
        os.makedirs(csv_dir, exist_ok=True)
    
    with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Name', 'Global_id', 'Center_X', 'Center_Y', 'Center_Z', 'Point_Count']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for i, cluster in enumerate(clusters):
            global_id = generate_global_id(prefix, i + 1)
            center = cluster["center"]
            
            writer.writerow({
                'Name': name_without_ext,
                'Global_id': global_id,
                'Center_X': f"{center[0]:.3f}",
                'Center_Y': f"{center[1]:.3f}",
                'Center_Z': f"{center[2]:.3f}",
                'Point_Count': cluster["count"]
            })
    
    print(f"CSV文件已生成: {csv_file_path}")
    print(f"共生成 {len(clusters)} 个聚类记录")

def generate_global_id(prefix, number):
    """生成全局ID"""
    formatted_number = str(number).zfill(7)
    return f"{prefix}{formatted_number}"

def extract_prefix_from_filename(filename):
    """从文件名提取前缀"""
    name_without_ext = os.path.splitext(filename)[0]
    letters = re.findall(r'[a-zA-Z]', name_without_ext)
    if len(letters) >= 2:
        return ''.join(letters[:2]).upper()
    elif len(letters) == 1:
        return letters[0].upper() + 'A'
    else:
        return 'XX'

def check_prerequisites():
    """
    检查前提条件
    """
    errors = []
    
    # 检查输入文件是否存在
    if not os.path.exists(LAS_FILE_PATH):
        errors.append(f"输入文件不存在: {LAS_FILE_PATH}")
    
    return errors

def main():
    print("=== 点云Birch聚类处理 ===")
    print(f"输入文件: {LAS_FILE_PATH}")
    print(f"CSV文件: {CSV_FILE_PATH}")
    print(f"Birch Threshold: {BRICH_THRESHOLD}")
    print(f"Birch Branching Factor: {BRICH_BRANCHING_FACTOR}")
    print(f"Min Points Per Cluster: {MIN_POINTS_PER_CLUSTER}")
    print("-" * 50)
    
    # 检查前提条件
    errors = check_prerequisites()
    if errors:
        print("错误:")
        for error in errors:
            print(f"  - {error}")
        return
    
    # 读取LAS文件
    print("正在读取LAS文件...")
    points = read_las_file(LAS_FILE_PATH)
    if points is None:
        print("无法读取点云数据")
        return
    
    # 执行Birch聚类
    print("正在进行Birch聚类...")
    cluster_labels = perform_birch_clustering(
        points, 
        BRICH_THRESHOLD, 
        BRICH_BRANCHING_FACTOR
    )
    if cluster_labels is None:
        print("聚类失败")
        return
    
    # 提取聚类信息
    print("正在提取聚类信息...")
    clusters = extract_cluster_info(
        points, 
        cluster_labels, 
        MIN_POINTS_PER_CLUSTER
    )
    
    # 显示结果
    print(f"\n检测到 {len(clusters)} 个聚类:")
    for i, cluster in enumerate(clusters):
        center = cluster["center"]
        count = cluster["count"]
        print(f"  聚类 {i+1}: {count} 个点, 中心坐标: ({center[0]:.2f}, {center[1]:.2f}, {center[2]:.2f})")
    
    # 询问是否查看图像
    show_visualization = input(f"\n是否查看聚类可视化图像? (y/n): ")
    if show_visualization.lower() in ['y', 'yes', '是']:
        print("正在生成聚类可视化图像...")
        visualize_clusters(points, cluster_labels, clusters)
        print("图像显示完成")
    
    # 询问是否导出CSV
    export_csv = input(f"\n是否导出聚类结果到CSV文件? (y/n): ")
    if export_csv.lower() in ['y', 'yes', '是']:
        # 生成CSV文件
        create_enhanced_csv(LAS_FILE_PATH, CSV_FILE_PATH, clusters)
        print("CSV文件导出完成!")
    else:
        print("已取消导出CSV文件")
    
    print("\n处理完成!")

if __name__ == "__main__":
    main()