# 文件查重工具 - 发布说明

## 版本信息
- **版本号**: 1.0.0
- **发布日期**: 2026-05-31

## 文件说明

### 核心文件
| 文件名 | 说明 | 大小 |
|--------|------|------|
| `FileCompareTool.exe` | 应用程序主程序 | ~26.64 MB |
| `toolConfig.ini` | 配置文件 | 可编辑 |

### 配置文件 (toolConfig.ini)

配置文件包含以下配置项：

#### 1. SimilarityLevels - 相似度级别配置
```ini
高相似度 = 0.9, 1.01, FFFF5050
中相似度 = 0.5, 0.9, FFFFCC00
低相似度 = 0.0, 0.5, FFE6E6E6
```

#### 2. ExcelFormat - Excel导出格式配置
```ini
HeaderColor = FF4472C4  ; 表头颜色
FontSize = 11            ; 字体大小
```

#### 3. Performance - 性能配置
```ini
BatchSize = 50           ; 每批处理的段落数
BatchDelay = 10          ; 批次间延迟（毫秒）
StreamingMode = true     ; 启用流式处理
LargeFileThreshold = 1048576  ; 大文件阈值（1MB）
```

## 使用方法

### 首次运行
1. 确保目标电脑已安装 **Microsoft Visual C++ Redistributable**
2. 将 `FileCompareTool.exe` 和 `toolConfig.ini` 放在同一目录下
3. 双击 `FileCompareTool.exe` 运行程序
4. 程序会自动打开浏览器并访问 http://127.0.0.1:5000

### 功能说明
- **上传文件比较**: 支持 .docx, .pdf, .txt 等多种格式
- **文本直接比较**: 直接粘贴文本进行比对
- **热力图可视化**: 点击单元格查看详细对比
- **Excel报告导出**: 下载详细的比较报告

## 系统要求

### 最低要求
- Windows 7 或更高版本
- 64位操作系统
- 100MB 可用磁盘空间
- 网络浏览器（Chrome、Edge、Firefox等）

### 推荐配置
- Windows 10 或更高版本
- 8GB 内存
- 200MB 可用磁盘空间

## 常见问题

### Q: 运行时报错"缺少DLL"
**A**: 请安装 Microsoft Visual C++ Redistributable 2015-2022

### Q: 配置文件修改后不生效
**A**: 配置文件必须与 exe 文件在同一目录，且修改后需要重启程序

### Q: 大文件比较很慢
**A**: 可以在配置文件中调整 BatchSize 参数，或启用 StreamingMode

### Q: 如何更改访问端口
**A**: 编辑 toolConfig.ini 中的 Port 配置项

## 技术支持

如有问题，请联系开发团队。

## 更新日志

### v1.0.0 (2026-05-31)
- 初始版本发布
- 支持多种文件格式
- 热力图可视化
- Excel报告导出
- 大文件流式处理
