#!/usr/bin/env python3
"""
环境配置验证脚本
Environment Configuration Verification Script
"""

import sys
import subprocess
import pkg_resources

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    print(f"Python版本: {sys.version}")
    if version.major == 3 and version.minor >= 8:
        print("✅ Python版本符合要求 (3.8+)")
        return True
    else:
        print("❌ Python版本过低，需要3.8+")
        return False

def check_virtual_environment():
    """检查是否在虚拟环境中"""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ 运行在虚拟环境中")
        print(f"   虚拟环境路径: {sys.prefix}")
        return True
    else:
        print("❌ 未在虚拟环境中运行")
        return False

def check_required_packages():
    """检查必需包是否安装"""
    required_packages = ['fastapi', 'uvicorn', 'neo4j', 'pandas', 'torch', 'transformers', 'pydantic']
    
    installed_packages = {pkg.key for pkg in pkg_resources.working_set}
    
    success = True
    for package in required_packages:
        if package in installed_packages:
            print(f"✅ {package} 已安装")
        else:
            print(f"❌ {package} 未安装")
            success = False
    
    return success

def main():
    """主验证函数"""
    print("=" * 50)
    print("项目环境验证")
    print("Project Environment Verification")
    print("=" * 50)
    
    results = []
    results.append(check_python_version())
    results.append(check_virtual_environment())
    results.append(check_required_packages())
    
    print("=" * 50)
    if all(results):
        print("🎉 环境配置成功！可以开始项目开发。")
        print("Environment configured successfully! Ready to start development.")
    else:
        print("⚠️ 环境配置存在问题，请检查上述错误。")
        print("Environment configuration has issues, please check errors above.")
    print("=" * 50)

if __name__ == "__main__":
    main()