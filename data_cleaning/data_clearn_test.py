import pandas as pd
import numpy as np
import struct
import os
from pathlib import Path
import uuid
from typing import Dict, List, Tuple, Optional
import json
from sklearn.cluster import DBSCAN
from collections import defaultdict

class PointCloudProcessor:
    def __init__(self):
        self.global_id_mapping = {}
        self.component_counter = 0
        self.semantic_categories = {
            'window': ['window', 'fenestration', 'glazing'],
            'door': ['door', 'entrance', 'exit'],
            'column': ['column', 'pillar', 'support'],
            'wall': ['wall', 'partition', 'facade'],
            'slab': ['slab', 'floor', 'ceiling'],
            'beam': ['beam', 'girder', 'lintel'],
            'air_condition': ['air-condition', 'hvac', 'ac', 'aircondition'],
            'pipe': ['pipe', 'conduit', 'duct'],
            'stairs': ['stair', 'staircase', 'steps'],
            'fence': ['fence', 'railing', 'barrier']
        }
    
    def load_point_cloud(self, file_path: str) -> pd.DataFrame:
        """加载点云文件"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.las' or file_ext == '.laz':
            return self._load_las_file(file_path)
        elif file_ext == '.bin':
            return self._load_bin_file(file_path)
        else:
            raise ValueError(f"不支持的格式: {file_ext}")
    
    def _load_bin_file(self, file_path: str) -> pd.DataFrame:
        """加载CloudCompare导出的BIN格式点云文件"""
        try:
            print(f"开始读取BIN文件: {file_path}")
            
            # 获取文件大小
            file_size = os.path.getsize(file_path)
            print(f"文件大小: {file_size} 字节")
            
            # 尝试不同的点云格式
            formats_to_try = [
                # 格式1: 每点3个float (x, y, z) - 12字节
                {'name': '3 floats per point', 'bytes_per_point': 12, 'struct_format': 'fff'},
                # 格式2: 每点3个float坐标 + 3个byte颜色 - 15字节
                {'name': '3 floats + 3 bytes', 'bytes_per_point': 15, 'struct_format': 'fffBBB'},
                # 格式3: 每点3个float坐标 + 3个float颜色 - 24字节
                {'name': '3 floats + 3 floats', 'bytes_per_point': 24, 'struct_format': 'ffffff'},
                # 格式4: 每点3个double坐标 - 24字节
                {'name': '3 doubles per point', 'bytes_per_point': 24, 'struct_format': 'ddd'},
                # 格式5: 每点3个float坐标 + 1个float强度 - 16字节
                {'name': '3 floats + 1 float', 'bytes_per_point': 16, 'struct_format': 'ffff'},
            ]
            
            with open(file_path, 'rb') as f:
                data = f.read()
                
            # 尝试每种格式
            for fmt in formats_to_try:
                bytes_per_point = fmt['bytes_per_point']
                struct_format = fmt['struct_format']
                
                # 检查文件大小是否能被这种格式整除
                if file_size % bytes_per_point == 0:
                    num_points = file_size // bytes_per_point
                    print(f"尝试格式: {fmt['name']}, 每点 {bytes_per_point} 字节, 预计点数: {num_points}")
                    
                    try:
                        points = []
                        for i in range(num_points):
                            start = i * bytes_per_point
                            end = start + bytes_per_point
                            point_data = data[start:end]
                            
                            # 解包数据
                            unpacked = struct.unpack(struct_format, point_data)
                            
                            # 提取坐标
                            if fmt['name'] == '3 floats per point':
                                x, y, z = unpacked
                                points.append([x, y, z])
                            elif fmt['name'] == '3 floats + 3 bytes':
                                x, y, z, r, g, b = unpacked
                                points.append([x, y, z, r, g, b])
                            elif fmt['name'] == '3 floats + 3 floats':
                                x, y, z, r, g, b = unpacked
                                points.append([x, y, z, r, g, b])
                            elif fmt['name'] == '3 doubles per point':
                                x, y, z = unpacked
                                points.append([x, y, z])
                            elif fmt['name'] == '3 floats + 1 float':
                                x, y, z, intensity = unpacked
                                points.append([x, y, z, intensity])
                        
                        if points:
                            # 创建DataFrame
                            if fmt['name'] == '3 floats per point':
                                df = pd.DataFrame(points, columns=['x', 'y', 'z'])
                            elif fmt['name'] == '3 floats + 3 bytes' or fmt['name'] == '3 floats + 3 floats':
                                df = pd.DataFrame(points, columns=['x', 'y', 'z', 'r', 'g', 'b'])
                            elif fmt['name'] == '3 doubles per point':
                                df = pd.DataFrame(points, columns=['x', 'y', 'z'])
                            elif fmt['name'] == '3 floats + 1 float':
                                df = pd.DataFrame(points, columns=['x', 'y', 'z', 'intensity'])
                            
                            print(f"成功使用格式 '{fmt['name']}' 读取 {len(df)} 个点")
                            return df
                            
                    except struct.error as e:
                        print(f"格式 '{fmt['name']}' 解析失败: {e}")
                        continue
            
            # 如果标准格式都失败，尝试通用方法
            print("标准格式解析失败，尝试通用方法...")
            return self._load_bin_generic(file_path)
                    
        except Exception as e:
            print(f"加载BIN文件时出错: {e}")
            raise
    
    def _load_bin_generic(self, file_path: str) -> pd.DataFrame:
        """通用方法加载BIN文件"""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            # 尝试解析为浮点数数组，但处理不完整的数据
            num_floats = len(data) // 4
            remainder = len(data) % 4
            
            print(f"数据长度: {len(data)} 字节, 可解析为 {num_floats} 个浮点数, 剩余 {remainder} 字节")
            
            if num_floats < 3:
                raise ValueError("数据不足以构成一个点")
            
            # 解析可用的浮点数
            floats = struct.unpack(f'{num_floats}f', data[:num_floats*4])
            
            # 每3个浮点数组成一个点
            points = []
            for i in range(0, num_floats, 3):
                if i + 2 < len(floats):
                    x, y, z = floats[i], floats[i+1], floats[i+2]
                    points.append([x, y, z])
            
            if not points:
                raise ValueError("无法解析任何点云数据")
            
            # 创建DataFrame
            df = pd.DataFrame(points, columns=['x', 'y', 'z'])
            print(f"通用方法成功读取 {len(df)} 个点")
            
            return df
            
        except Exception as e:
            print(f"通用方法加载BIN文件时出错: {e}")
            raise
    
    def _load_las_file(self, file_path: str) -> pd.DataFrame:
        """加载LAS文件"""
        try:
            import laspy
            las = laspy.read(file_path)
            
            # 提取点云数据并转换为实际坐标
            points = np.vstack((las.x * las.header.scales[0] + las.header.offsets[0],
                               las.y * las.header.scales[1] + las.header.offsets[1],
                               las.z * las.header.scales[2] + las.header.offsets[2])).transpose()
            
            # 创建DataFrame
            df = pd.DataFrame(points, columns=['x', 'y', 'z'])
            
            # 添加其他属性
            if hasattr(las, 'red') and hasattr(las, 'green') and hasattr(las, 'blue'):
                df['r'] = las.red
                df['g'] = las.green
                df['b'] = las.blue
            
            if hasattr(las, 'intensity'):
                df['intensity'] = las.intensity
            
            # 尝试提取分类信息（如果有）
            if hasattr(las, 'classification'):
                df['raw_classification'] = las.classification
            
            print(f"成功加载LAS文件: {file_path}")
            print(f"点云数量: {len(df)}")
            
            return df
            
        except ImportError:
            print("laspy库未安装，无法读取LAS文件")
            raise
        except Exception as e:
            print(f"加载LAS文件时出错: {e}")
            raise
    
    def load_and_process_multiple_components(self, folder_path: str) -> pd.DataFrame:
        """批量加载文件夹中的所有点云文件，每个文件视为一个构件"""
        # 支持的文件格式
        supported_formats = ['.bin', '.las', '.laz']
        point_cloud_files = []
        
        for fmt in supported_formats:
            point_cloud_files.extend(list(Path(folder_path).glob(f"*{fmt}")))
        
        if not point_cloud_files:
            raise ValueError(f"在文件夹 {folder_path} 中未找到点云文件")
        
        print(f"找到 {len(point_cloud_files)} 个点云文件")
        
        all_components = []
        
        for i, file_path in enumerate(point_cloud_files):
            print(f"\n处理文件 {i+1}/{len(point_cloud_files)}: {file_path.name}")
            
            try:
                # 加载点云数据
                df = self.load_point_cloud(str(file_path))
                
                # 为这个构件生成全局ID
                component_id = f"component_{self.component_counter}"
                global_id = str(uuid.uuid4())
                self.global_id_mapping[component_id] = global_id
                self.component_counter += 1
                
                # 从文件名提取语义标签
                semantic_label = self._extract_semantic_from_filename(file_path.name)
                
                # 为这个构件中的所有点分配相同的构件ID和全局ID
                df['semantic_label'] = semantic_label
                df['component_id'] = component_id
                df['global_id'] = global_id
                df['source_file'] = file_path.name
                
                all_components.append(df)
                print(f"成功处理 {file_path.name}: {len(df)} 个点")
                
            except Exception as e:
                print(f"处理文件 {file_path.name} 时出错: {e}")
                continue
        
        if not all_components:
            raise ValueError("没有成功加载任何点云文件")
        
        # 合并所有构件数据
        combined_df = pd.concat(all_components, ignore_index=True)
        print(f"\n合并后总点数: {len(combined_df)}")
        print(f"成功处理的构件数量: {len(point_cloud_files)}")
        
        return combined_df
    
    def _extract_semantic_from_filename(self, filename: str) -> str:
        """从文件名中提取语义标签"""
        filename_lower = filename.lower()
        
        for category, keywords in self.semantic_categories.items():
            for keyword in keywords:
                if keyword in filename_lower:
                    return category
        
        # 如果无法识别，使用文件名（不含扩展名）作为标签
        return Path(filename).stem
    
    def create_component_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """创建构件汇总表"""
        if 'global_id' not in df.columns or 'component_id' not in df.columns:
            raise ValueError("数据中缺少构件ID或全局ID")
        
        summary_data = []
        
        # 按构件ID分组
        for component_id in df['component_id'].unique():
            if component_id == 'unclassified':
                continue
                
            component_points = df[df['component_id'] == component_id]
            global_id = component_points['global_id'].iloc[0]
            semantic_label = component_points['semantic_label'].iloc[0] if 'semantic_label' in df.columns else 'unknown'
            
            summary = {
                'component_id': component_id,
                'global_id': global_id,
                'semantic_label': semantic_label,
                'point_count': len(component_points),
                'centroid_x': component_points['x'].mean(),
                'centroid_y': component_points['y'].mean(),
                'centroid_z': component_points['z'].mean(),
                'bounding_box': self._calculate_bounding_box(component_points),
            }
            
            # 添加颜色信息（如果有）
            if 'r' in df.columns and 'g' in df.columns and 'b' in df.columns:
                summary['color_avg'] = self._calculate_average_color(component_points)
            
            # 添加源文件信息（如果有）
            if 'source_file' in df.columns:
                summary['source_file'] = component_points['source_file'].iloc[0]
            
            summary_data.append(summary)
        
        return pd.DataFrame(summary_data)
    
    def _calculate_bounding_box(self, points: pd.DataFrame) -> Dict:
        """计算构件的边界框"""
        return {
            'min_x': points['x'].min(),
            'max_x': points['x'].max(),
            'min_y': points['y'].min(),
            'max_y': points['y'].max(),
            'min_z': points['z'].min(),
            'max_z': points['z'].max()
        }
    
    def _calculate_average_color(self, points: pd.DataFrame) -> Dict:
        """计算平均颜色"""
        return {
            'r': points['r'].mean(),
            'g': points['g'].mean(),
            'b': points['b'].mean()
        }
    
    def export_for_visualization(self, df: pd.DataFrame, output_path: str):
        """导出为可视化格式"""
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 创建构件摘要
        summary_df = self.create_component_summary(df)
        
        # 保存为JSON格式，便于Web可视化
        output_data = {
            'metadata': {
                'total_points': len(df),
                'total_components': len(summary_df),
                'semantic_distribution': df['semantic_label'].value_counts().to_dict() if 'semantic_label' in df.columns else {}
            },
            'components': summary_df.to_dict('records')
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"数据已导出到: {output_path}")
        print(f"总点数: {len(df)}")
        print(f"识别出的构件数量: {len(summary_df)}")
    
    def process_multiple_files_as_components(self, input_folder: str, output_file: str):
        """处理多个文件，每个文件视为一个构件"""
        print("开始批量加载点云文件...")
        df = self.load_and_process_multiple_components(input_folder)
        
        print("导出可视化数据...")
        self.export_for_visualization(df, output_file)
        
        return df

# 使用示例
if __name__ == "__main__":
    processor = PointCloudProcessor()
    
    # 处理多个文件，每个文件视为一个构件
    input_folder = r"D:\张俊杰\vscode\毕设\las-cloud"  # 替换为包含点云文件的文件夹路径
    output_file = os.path.join(input_folder, "components_summary.json")
    
    print(f"输入文件夹: {input_folder}")
    print(f"输出文件: {output_file}")
    
    try:
        result_df = processor.process_multiple_files_as_components(input_folder, output_file)
        print("处理完成！")
        
        # 查看构件摘要
        summary = processor.create_component_summary(result_df)
        print("\n构件摘要:")
        print(summary[['component_id', 'global_id', 'semantic_label', 'point_count', 'source_file']])
        
    except Exception as e:
        print(f"处理过程中出错: {e}")
        import traceback
        traceback.print_exc()