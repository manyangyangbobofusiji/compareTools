---
name: canvas-design
description: 用于 Canvas 交互式绘图开发。适用于使用 HTML5 Canvas API 创建图形、动画、交互式绘图应用和可视化效果。
---

### Canvas Design 技能

这个技能用于 Canvas 交互式绘图开发，包括：

- HTML5 Canvas API 基础和进阶
- 2D 图形绘制
- 动画和运动效果
- 交互式绘图应用
- 图像处理和滤镜
- Canvas 游戏开发
- 数据可视化 Canvas 实现

### Canvas 基础

**Canvas 创建和上下文：**
```javascript
const canvas = document.getElementById('myCanvas');
const ctx = canvas.getContext('2d');
```

**坐标系：**
- 画布坐标系
- 坐标变换（移动、旋转、缩放）
- 裁剪区域

**基本图形：**
- 矩形（填充和描边）
- 圆形和弧线
- 直线和路径
- 贝塞尔曲线

### 图形绘制

**路径操作：**
- `beginPath()` - 开始路径
- `moveTo()` - 移动画笔
- `lineTo()` - 画线
- `arc()` - 画弧
- `quadraticCurveTo()` - 二次贝塞尔曲线
- `bezierCurveTo()` - 三次贝塞尔曲线
- `closePath()` - 闭合路径
- `fill()` 和 `stroke()` - 填充和描边

**样式设置：**
- 颜色和渐变
- 线宽和线帽
- 阴影效果
- 透明度
- 复合操作

**渐变和图案：**
- 线性渐变（Linear Gradient）
- 径向渐变（Radial Gradient）
- 图案填充（Pattern）

### 文本处理

**文本绘制：**
- `fillText()` - 填充文本
- `strokeText()` - 描边文本
- 字体和样式设置
- 文本对齐
- 文本度量

**高级文本：**
- 垂直文本
- 文本换行
- 文本渐变
- 文本阴影

### 图像处理

**图像绘制：**
- `drawImage()` - 绘制图像
- 图像缩放和裁剪
- 图像平铺

**像素操作：**
- `getImageData()` - 获取像素数据
- `putImageData()` - 写入像素数据
- `createImageData()` - 创建像素数据

**滤镜效果：**
- 灰度（Grayscale）
- 模糊（Blur）
- 反转（Invert）
- 亮度调整
- 对比度调整
- 饱和度调整

### 动画和运动

**动画基础：**
- requestAnimationFrame
- 动画循环
- 时间控制
- 帧率管理

**运动效果：**
- 线性运动
- 缓动函数（Easing）
- 弹性动画
- 物理模拟
- 粒子系统

**变换操作：**
- 平移（translate）
- 旋转（rotate）
- 缩放（scale）
- 矩阵变换（transform）

### 交互设计

**鼠标交互：**
- 点击检测
- 拖拽实现
- 悬停效果
- 画笔工具

**触摸交互：**
- 单指触摸
- 多点触控
- 手势识别
- 缩放和旋转

**拖拽和放置：**
- 拖拽状态管理
- 碰撞检测
- 放置区域
- 视觉反馈

### Canvas 优化

**性能优化：**
- 脏矩形更新
- 离屏 Canvas
- 图层分离
- 对象池
- 批量绘制

**内存管理：**
- 及时清理
- 避免内存泄漏
- 资源释放
- 缓存策略

**响应式设计：**
- Canvas 尺寸调整
- 设备像素比
- 窗口缩放适配
- 触摸设备优化

### Canvas 框架和库

**绘图库：**
- **Paper.js** - 矢量图形库
- **Fabric.js** - Canvas 对象模型
- **Konva.js** - 2D  Canvas 框架
- **Two.js** - 2D 绘图库

**游戏引擎：**
- **Phaser** - HTML5 游戏引擎
- **PixiJS** - WebGL 渲染
- **CreateJS** - Canvas 动画

**可视化库：**
- **D3.js** - 数据驱动文档
- **ECharts** - 图表库
- **Chart.js** - 图表库

### 实际应用

**绘图应用：**
- 画板工具
- 图片编辑器
- 流程图编辑器
- 白板应用

**可视化：**
- 数据图表
- 关系图谱
- 地图可视化
- 实时监控

**游戏开发：**
- 2D 小游戏
- 动画效果
- 粒子特效
- 交互式故事

**多媒体：**
- 视频处理
- 照片编辑
- 图像滤镜
- 照片合成

### 适用场景

- 创建交互式绘图应用
- 开发 Canvas 游戏
- 实现数据可视化
- 图像处理和滤镜
- 动画和特效开发
- 在线白板应用
- 图片编辑器
- 可视化编辑器
