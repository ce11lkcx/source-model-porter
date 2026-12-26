# Source Engine Model Porter

一站式起源引擎模型编译 / 反编译辅助工具。

适用于 L4D2、GMod、CS:S 等 Source 引擎之间的模型移植。

## 功能

- 设置 Crowbar 和 GMod studiomdl 路径
- 自动准备工作区并复制模型文件（.mdl / .vvd / .dx90.vtx / .phy）
- 生成适合 GMod 的 QC 模板
- 生成一键反编译 / 编译批处理脚本
- 保存配置，方便重复使用

## 使用方法

1. 安装 Python 3.8+
2. 下载 Crowbar：https://github.com/ZeqMacaw/Crowbar/releases
3. 运行：

```bash
python source_porter.py
```

4. 按菜单操作：
   - 先设置工具路径
   - 准备移植工作区
   - 生成 QC 模板
   - 生成批处理脚本

## 推荐工作流（L4D2 → GMod）

1. 用本工具准备工作区和 QC
2. 用 Crowbar 反编译原始 .mdl
3. 把反编译出的 SMD 文件名填进生成的 QC
4. 用本工具生成的 compile.bat 或 Crowbar 的 Compile 页面进行编译
5. 把编译结果和材质复制到 GMod 对应目录

## 注意事项

- 实际的反编译和编译仍依赖 Crowbar 和 studiomdl.exe
- 本工具负责组织文件、生成模板和批处理，降低操作门槛
- 骨骼建议保持 ValveBiped 标准，兼容性最好

## 相关链接

- Crowbar: https://github.com/ZeqMacaw/Crowbar
- 本项目配套的 Nene 模型移植仓库: https://github.com/ce11lkcx/gmod-ayachi-nene-port
