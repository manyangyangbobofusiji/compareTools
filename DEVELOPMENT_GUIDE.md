# 文件查重工具 - 项目开发规范

## 1. 项目概述

### 1.1 项目定位
- **项目名称**: 文件查重工具 (File Compare Tool)
- **功能描述**: 针对两个文件进行对比，检查是否存在重复内容
- **核心特性**:
  - 支持多种文件格式（.docx, .pdf, .txt, .md等）
  - 中文分词优化（集成jieba分词）
  - 相似度矩阵热力图可视化
  - Excel报告导出
  - 大文件流式处理支持

### 1.2 技术栈
| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | Flask | 2.0+ |
| 语言 | Python | 3.9+ |
| 数据库 | SQLite | 内置 |
| 前端 | HTML/CSS/JavaScript | 原生 |
| Excel处理 | openpyxl | 3.1+ |

---

## 2. 目录结构

```
file-compare-tool/
├── app.py                 # Flask 应用入口
├── comparator.py          # 核心比较算法模块
├── toolConfig.ini         # 配置文件
├── requirements.txt       # 依赖声明
├── templates/             # HTML 模板
│   └── index.html         # 主页面模板
├── .trae/                 # Trae 技能配置（可选）
│   └── skills/            # 自定义技能目录
├── tests/                 # 测试文件（可选）
│   ├── test_comparator.py
│   └── test_streaming.py
└── README.md              # 项目说明文档
```

### 目录职责说明
| 目录 | 职责 | 是否必需 |
|------|------|----------|
| `templates/` | 前端HTML模板 | 必需 |
| `.trae/skills/` | Trae自定义技能 | 可选 |
| `tests/` | 测试用例 | 可选 |

---

## 3. 编码规范

### 3.1 Python 编码规范

#### 3.1.1 命名规范
- **模块/文件**: 小写，使用下划线分隔（如 `comparator.py`）
- **类**: PascalCase（如 `TfidfVectorizer`）
- **函数/方法**: snake_case（如 `compare_files`）
- **变量**: snake_case（如 `sim_matrix`）
- **常量**: UPPER_CASE_WITH_UNDERSCORES（如 `MAX_FEATURES = 3000`）

#### 3.1.2 格式规范
- 使用 **4空格** 缩进（禁止使用Tab）
- 每行最大长度 **120字符**
- 文件编码 **UTF-8**
- 函数/类注释使用 **Google风格**

#### 3.1.3 类型提示
- 所有公共函数必须添加类型提示
- 避免使用 `any` 类型，除非有明确理由并添加注释

#### 3.1.4 错误处理
- 使用自定义异常类（如 `AppError`）
- 禁止直接抛出字符串
- 关键操作必须有 try-except 包裹

### 3.2 前端编码规范

#### 3.2.1 HTML规范
- 使用语义化标签
- 标签属性使用双引号
- 缩进使用2空格
- ID和class使用 kebab-case

#### 3.2.2 CSS规范
- 使用 BEM 命名规范（如 `.summary-card`, `.match-highlight`）
- 使用 CSS 变量定义主题色
- 避免使用 `!important`（除非必要）

#### 3.2.3 JavaScript规范
- 使用 `const`/`let` 替代 `var`
- 函数命名使用 camelCase
- 避免全局变量污染
- 使用 `'use strict'`

---

## 4. 配置管理

### 4.1 配置文件结构

配置文件位于 `toolConfig.ini`，包含以下节：

```ini
[SimilarityLevels]
高相似度 = 0.9, 1.01, FFFF5050
中相似度 = 0.5, 0.9, FFFFCC00
低相似度 = 0.0, 0.5, FFE6E6E6

[ExcelFormat]
HeaderColor = FF4472C4
FontSize = 11

[Performance]
BatchSize = 50
BatchDelay = 10
StreamingMode = true
LargeFileThreshold = 1048576
```

### 4.2 配置项说明

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `BatchSize` | 流式处理每批段落数 | 50 |
| `BatchDelay` | 批次间延迟(ms) | 10 |
| `StreamingMode` | 是否启用流式模式 | true |
| `LargeFileThreshold` | 大文件阈值(字节) | 1MB |

### 4.3 配置加载规则
1. 应用启动时加载 `toolConfig.ini`
2. 配置缺失时使用默认值
3. 配置变更需重启应用生效

---

## 5. 开发流程

### 5.1 开发环境搭建

```bash
# 安装依赖
pip install -r requirements.txt

# 运行开发服务器
python app.py

# 访问地址
http://127.0.0.1:5000
```

### 5.2 代码提交规范

采用 **Conventional Commits** 规范：

| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新增功能 | `feat: 添加Excel导出功能` |
| `fix` | 修复bug | `fix: 修复高亮功能` |
| `docs` | 文档更新 | `docs: 更新README` |
| `style` | 代码格式 | `style: 格式化代码` |
| `refactor` | 重构 | `refactor: 优化比较算法` |
| `test` | 测试 | `test: 添加单元测试` |

### 5.3 测试规范

- 单元测试：`python -m pytest tests/test_comparator.py`
- 集成测试：`python test_streaming.py`
- 测试覆盖率目标：≥80%

---

## 6. 性能优化约束

### 6.1 大文件处理策略

1. **流式处理**：超过阈值的文件启用流式比较
2. **分批写入**：Excel导出每50段写入一次
3. **内存限制**：避免一次性加载超大文件到内存

### 6.2 算法优化原则

1. 使用生成器替代列表（减少内存占用）
2. 矩阵运算使用向量化操作
3. 避免重复计算（使用缓存）

### 6.3 前端优化

1. 使用事件委托减少DOM事件绑定
2. 虚拟滚动处理大量数据
3. CSS动画使用transform

---

## 7. 安全规范

### 7.1 文件上传安全

1. 限制文件大小（最大50MB）
2. 验证文件扩展名白名单
3. 文件内容安全扫描
4. 使用UUID重命名上传文件

### 7.2 路径安全

1. 禁止路径遍历攻击
2. 使用 `os.path.join` 拼接路径
3. 验证用户输入路径

### 7.3 输出安全

1. HTML输出使用 `escHtml()` 转义
2. 避免XSS攻击
3. 日志不记录敏感信息

---

## 8. 部署规范

### 8.1 生产环境

```bash
# 使用Gunicorn部署
pip install gunicorn
gunicorn -w 4 app:app

# 或使用PyInstaller打包
pyinstaller --onefile app.py
```

### 8.2 环境变量

生产环境需设置以下环境变量：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `FLASK_ENV` | 运行环境 | production |
| `MAX_CONTENT_LENGTH` | 最大上传大小 | 50MB |
| `UPLOAD_FOLDER` | 上传目录 | /tmp |

---

## 9. 版本控制规范

### 9.1 分支策略

- `main`: 主分支，稳定版本
- `develop`: 开发分支
- `feature/*`: 功能分支
- `bugfix/*`: 修复分支

### 9.2 提交规则

- 每个提交只包含一个逻辑变更
- 提交信息清晰描述变更内容
- 提交前运行测试确保通过

---

## 附录：核心模块说明

### comparator.py

**主要功能**:
1. 文件读取（支持多种格式）
2. 段落分割
3. TF-IDF向量化
4. 相似度矩阵计算
5. 最优匹配算法
6. Excel导出

**核心函数**:
- `compare_files(path1, path2)` - 完整文件比较
- `compare_files_stream(text1, text2)` - 流式比较
- `export_to_excel(result, output_path)` - Excel导出

### app.py

**主要功能**:
1. Flask应用配置
2. 文件上传处理
3. REST API端点
4. SSE流式推送
5. 静态资源服务

**API端点**:
| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 主页面 |
| `/compare` | POST | 文件比较 |
| `/compare-text` | POST | 文本比较 |
| `/compare-stream` | POST | 流式比较 |
| `/export-excel` | POST | Excel导出 |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-31  
**适用项目**: 文件查重工具