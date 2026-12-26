#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Source Engine Model Porter
一站式起源引擎模型编译/反编译辅助工具
适用于 L4D2 → GMod 等 Source 引擎模型移植

使用方法:
  python source_porter.py
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

class SourceModelPorter:
    def __init__(self):
        self.work_dir = Path.cwd() / "porter_workspace"
        self.work_dir.mkdir(exist_ok=True)
        self.config_file = self.work_dir / "config.json"
        self.load_config()

    def load_config(self):
        default = {
            "crowbar_path": "",
            "studiomdl_path": "",
            "gmod_bin": "",
            "output_dir": str(self.work_dir / "output")
        }
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            self.config = default
            self.save_config()

    def save_config(self):
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def print_menu(self):
        print("\n" + "="*50)
        print("  Source Engine Model Porter")
        print("  起源引擎模型一站式编译/反编译工具")
        print("="*50)
        print("1. 设置工具路径 (Crowbar / studiomdl)")
        print("2. 准备移植工作区")
        print("3. 生成 GMod QC 模板")
        print("4. 生成反编译批处理脚本")
        print("5. 生成编译批处理脚本")
        print("6. 查看当前配置")
        print("7. 打开工作目录")
        print("0. 退出")
        print("="*50)

    def set_paths(self):
        print("\n--- 设置工具路径 ---")
        print("提示: Crowbar 下载地址 https://github.com/ZeqMacaw/Crowbar/releases")
        crowbar = input("Crowbar.exe 路径 (留空跳过): ").strip().strip('"')
        if crowbar:
            self.config["crowbar_path"] = crowbar

        print("\nGMod bin 目录示例: C:\\Program Files (x86)\\Steam\\steamapps\\common\\GarrysMod\\bin")
        gmod_bin = input("GMod bin 目录路径 (留空跳过): ").strip().strip('"')
        if gmod_bin:
            self.config["gmod_bin"] = gmod_bin
            studiomdl = Path(gmod_bin) / "studiomdl.exe"
            if studiomdl.exists():
                self.config["studiomdl_path"] = str(studiomdl)
                print(f"已自动找到 studiomdl: {studiomdl}")

        self.save_config()
        print("配置已保存")

    def prepare_workspace(self):
        print("\n--- 准备工作区 ---")
        mdl_path = input("输入 .mdl 文件路径: ").strip().strip('"')
        if not mdl_path or not Path(mdl_path).exists():
            print("文件不存在")
            return

        model_name = Path(mdl_path).stem
        project_dir = self.work_dir / model_name
        project_dir.mkdir(exist_ok=True)

        mdl = Path(mdl_path)
        for ext in ['.mdl', '.vvd', '.dx90.vtx', '.phy', '.ani']:
            src = mdl.with_suffix(ext)
            if src.exists():
                shutil.copy2(src, project_dir / src.name)
                print(f"已复制: {src.name}")

        print(f"\n工作区已创建: {project_dir}")
        print("请把对应的材质文件夹也复制到工作区 materials/ 下")

    def generate_qc(self):
        print("\n--- 生成 GMod QC 模板 ---")
        model_name = input("模型名称 (例如 nene): ").strip() or "model"
        materials_path = input("材质路径 (例如 models/sheepylord/nn/): ").strip() or "models/materials/"

        qc_content = f'''// GMod 移植 QC 模板
// 由 Source Model Porter 生成
// 使用前请先用 Crowbar 反编译原始 .mdl，然后把 SMD 文件名替换到下面

$modelname "models/{model_name}/{model_name}.mdl"

$surfaceprop "flesh"

$body "body" "{model_name}_reference.smd"

$cdmaterials "{materials_path}"

$player
$mostlyopaque

$sequence "reference" "{model_name}_reference.smd" fps 1

// 反编译后如果有 idle / walk 等动画，可以在这里添加
// $sequence "idle" "idle.smd" fps 30 loop

$collisionjoints "{model_name}_physics.smd"
{{
	$mass 80
	$inertia 10
	$damping 0.01
	$rotdamping 0.01
}}

// 基础 Hitbox（可按需调整）
$hbox 0 "ValveBiped.Bip01_Head1" -3 -3 -3 3 3 3
$hbox 1 "ValveBiped.Bip01_Spine2" -4 -4 -8 4 4 8
'''

        qc_path = self.work_dir / f"{model_name}.qc"
        with open(qc_path, 'w', encoding='utf-8') as f:
            f.write(qc_content)

        print(f"QC 模板已生成: {qc_path}")
        print("反编译完成后，把 SMD 文件名替换进这个 QC 即可编译")

    def generate_decompile_bat(self):
        crowbar = self.config.get("crowbar_path", "")
        if not crowbar or not Path(crowbar).exists():
            print("请先设置正确的 Crowbar 路径")
            return

        bat_content = f'''@echo off
chcp 65001 >nul
echo Source Model Decompile Script
echo.

set CROWBAR="{crowbar}"
set MDL_FILE=%1

if "%MDL_FILE%"=="" (
    echo 用法: decompile.bat model.mdl
    pause
    exit /b
)

echo 正在反编译 %MDL_FILE% ...
%CROWBAR% -decompile "%MDL_FILE%" -output "decompiled"
echo 完成。结果在 decompiled 文件夹。
pause
'''
        bat_path = self.work_dir / "decompile.bat"
        with open(bat_path, 'w', encoding='utf-8') as f:
            f.write(bat_content)
        print(f"反编译脚本已生成: {bat_path}")
        print("用法: 把 .mdl 拖到 decompile.bat 上")

    def generate_compile_bat(self):
        studiomdl = self.config.get("studiomdl_path", "")
        if not studiomdl:
            print("请先设置 GMod bin 路径以自动定位 studiomdl")
            return

        bat_content = f'''@echo off
chcp 65001 >nul
echo Source Model Compile Script (GMod)
echo.

set STUDIOMDL="{studiomdl}"
set QC_FILE=%1

if "%QC_FILE%"=="" (
    echo 用法: compile.bat model.qc
    pause
    exit /b
)

echo 正在编译 %QC_FILE% ...
%STUDIOMDL% "%QC_FILE%"
echo 完成。
pause
'''
        bat_path = self.work_dir / "compile.bat"
        with open(bat_path, 'w', encoding='utf-8') as f:
            f.write(bat_content)
        print(f"编译脚本已生成: {bat_path}")

    def show_config(self):
        print("\n当前配置:")
        print(json.dumps(self.config, indent=2, ensure_ascii=False))

    def open_workspace(self):
        path = str(self.work_dir)
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])
        print(f"已尝试打开: {path}")

    def run(self):
        while True:
            self.print_menu()
            choice = input("请选择: ").strip()
            if choice == "1":
                self.set_paths()
            elif choice == "2":
                self.prepare_workspace()
            elif choice == "3":
                self.generate_qc()
            elif choice == "4":
                self.generate_decompile_bat()
            elif choice == "5":
                self.generate_compile_bat()
            elif choice == "6":
                self.show_config()
            elif choice == "7":
                self.open_workspace()
            elif choice == "0":
                print("退出")
                break
            else:
                print("无效选项")


if __name__ == "__main__":
    porter = SourceModelPorter()
    porter.run()
