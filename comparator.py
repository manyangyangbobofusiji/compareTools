"""文件比较核心模块：段落分割、向量提取、相似度计算

支持 .docx / .txt / .md / .py / .json / .csv / .html 等多种格式
支持增量比较和大文件流式处理
"""

import os
import re
import math
import time
import configparser
from collections import Counter
from pathlib import Path


# =============================================================================
# 配置管理
# =============================================================================

def load_config():
    """加载 toolConfig.ini 配置文件
    
    Returns:
        configparser.ConfigParser: 解析后的配置对象
        
    Note:
        使用 RawConfigParser 避免键名被转为小写
        配置不存在时使用默认配置
    """
    config = configparser.RawConfigParser()
    config_path = Path(__file__).parent / "toolConfig.ini"
    
    # 默认配置（当配置文件不存在时使用）
    default_config = {
        "SimilarityLevels": {
            "高相似度": "0.9, 1.0, FFFF5050",
            "中相似度": "0.5, 0.9, FFFFCC00",
            "低相似度": "0.0, 0.5, FFE6E6E6"
        },
        "ExcelFormat": {
            "HeaderColor": "FF4472C4",
            "FontSize": "11",
            "HeaderFontSize": "11"
        },
        "Performance": {
            "BatchSize": "50",
            "BatchDelay": "10",
            "StreamingMode": "true",
            "LargeFileThreshold": "1048576"
        },
        "Application": {
            "Name": "文件查重工具",
            "Version": "1.0.0",
            "Port": "5000",
            "Host": "127.0.0.1",
            "AutoOpenBrowser": "true",
            "MaxUploadSize": "52428800"
        }
    }
    
    if config_path.exists():
        config.read(config_path, encoding='utf-8')
    else:
        config.read_dict(default_config)
    
    return config


def get_version():
    """获取当前版本号，只有修改代码时才递增修订号(C)
    
    Returns:
        str: 版本号字符串，格式为 A.B.C
        
    Note:
        版本号格式: 主版本号(A).次版本号(B).修订号(C)
        - A: 重大功能变更
        - B: 新增功能或改进
        - C: 修复bug或小修改（自动递增）
        
        版本号递增规则：
        - 检查关键代码文件的修改时间
        - 如果代码文件比版本记录文件新，则递增修订号
        - 多次启动或调用不修改版本号
    """
    config = load_config()
    config_path = Path(__file__).parent / "toolConfig.ini"
    version_file = Path(__file__).parent / ".version"
    
    # 获取当前版本号（从配置文件）
    current_version = config.get("Application", "Version", fallback="1.0.0")
    
    # 解析版本号
    parts = current_version.split('.')
    if len(parts) == 3:
        major = int(parts[0])
        minor = int(parts[1])
        patch = int(parts[2])
    else:
        major, minor, patch = 1, 0, 0
    
    # 检查是否需要递增版本号
    need_increment = False
    
    if version_file.exists():
        # 获取版本文件的修改时间
        version_mtime = version_file.stat().st_mtime
        
        # 检查关键代码文件的修改时间
        code_files = [
            Path(__file__),  # comparator.py
            Path(__file__).parent / "app.py",
            Path(__file__).parent / "templates" / "index.html"
        ]
        
        for code_file in code_files:
            if code_file.exists():
                code_mtime = code_file.stat().st_mtime
                if code_mtime > version_mtime:
                    need_increment = True
                    break
    else:
        # 如果版本文件不存在，认为需要初始化
        need_increment = True
    
    # 只有需要时才递增版本号
    if need_increment:
        patch += 1
        new_version = f"{major}.{minor}.{patch}"
        
        # 更新配置文件中的版本号
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 使用正则表达式替换版本号
            import re
            content = re.sub(
                r'(version\s*=\s*)\d+\.\d+\.\d+',
                r'\g<1>' + new_version,
                content,
                flags=re.IGNORECASE
            )
            
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(content)
        else:
            if not config.has_section("Application"):
                config.add_section("Application")
            config.set("Application", "Version", new_version)
            
            with open(config_path, 'w', encoding='utf-8') as f:
                config.write(f)
        
        # 更新版本记录文件（使用当前时间戳）
        version_file.touch()
        
        return new_version
    else:
        # 返回当前版本号，不修改
        return current_version


def parse_similarity_levels(config):
    """解析相似度级别配置
    
    Args:
        config: ConfigParser配置对象
        
    Returns:
        list: 相似度级别列表，每项为(名称, 最小值, 最大值, 颜色)的元组
        
    Example:
        >>> levels = parse_similarity_levels(config)
        >>> levels[0]
        ('高相似度', 0.9, 1.0, 'FFFF5050')
    """
    levels = []
    for key in config["SimilarityLevels"]:
        value = config["SimilarityLevels"][key]
        # 解析格式：最低值, 最高值, 颜色
        parts = [p.strip() for p in value.split(",")]
        if len(parts) >= 3:
            min_sim = float(parts[0])
            max_sim = float(parts[1])
            color = parts[2].upper()
            # 确保颜色是8位ARGB格式
            if len(color) == 6:
                color = "FF" + color
            levels.append((key, min_sim, max_sim, color))
    return levels


# 缓存全局配置，避免重复加载
_CONFIG = load_config()
_SIMILARITY_LEVELS = parse_similarity_levels(_CONFIG)


# =============================================================================
# 文件格式检测
# =============================================================================

def _detect_format(path):
    """检测文件格式
    
    Args:
        path: 文件路径
        
    Returns:
        str: 文件格式标识符 (docx/doc/pdf/xlsx/pptx/text)
    """
    ext = os.path.splitext(path)[1].lower()
    mapping = {
        ".docx":  "docx",
        ".doc":   "doc",
        ".pdf":   "pdf",
        ".xlsx":  "xlsx",
        ".pptx":  "pptx",
    }
    return mapping.get(ext, "text")


def read_file_text(path):
    """读取文件，自动识别格式和编码，返回纯文本
    
    Args:
        path: 文件路径
        
    Returns:
        str: 文件的纯文本内容
        
    Raises:
        ValueError: 当文件格式不支持或缺少依赖库时抛出
    """
    fmt = _detect_format(path)

    if fmt == "docx":
        return _read_docx(path)
    elif fmt == "doc":
        raise ValueError("暂不支持 .doc 格式（旧版 Word 二进制格式）。请使用 Microsoft Word 或其他工具将其转换为 .docx 格式后再进行比较。")
    elif fmt == "pdf":
        return _read_pdf(path)
    else:
        return _read_text(path)


def read_file_with_progress(file_path, progress_callback):
    """支持进度回调的文件读取（适用于大文件）
    
    Args:
        file_path: 文件路径
        progress_callback: 进度回调函数，签名：callback(filename, bytes_read, file_size, progress)
            - filename: 文件名
            - bytes_read: 已读取字节数
            - file_size: 文件总字节数
            - progress: 进度百分比 (0-100)
        
    Returns:
        str: 文件的纯文本内容
        
    Note:
        每次读取1MB后调用进度回调
        回调频率限制：每秒最多2次（约500KB间隔）
        适用于 .txt/.md/.py/.json/.csv/.html 等纯文本格式
        对于 .docx/.pdf 等特殊格式，使用普通读取方式
    """
    import time
    
    fmt = _detect_format(file_path)
    
    # 特殊格式不支持流式读取，直接返回
    if fmt in ("docx", "doc", "pdf", "xlsx", "pptx"):
        text = read_file_text(file_path)
        # 为特殊格式调用一次回调表示完成
        filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        progress_callback(filename, file_size, file_size, 100)
        return text
    
    # 获取文件大小
    file_size = os.path.getsize(file_path)
    filename = os.path.basename(file_path)
    
    # 流式读取纯文本文件
    encodings = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1"]
    last_callback_time = 0
    callback_interval = 0.5  # 回调间隔（秒），每秒最多2次
    
    for enc in encodings:
        try:
            # 首先尝试确定编码
            with open(file_path, "r", encoding=enc) as f:
                # 检查是否能正常读取
                f.read(1)
            
            # 使用该编码流式读取
            bytes_read = 0
            chunks = []
            chunk_size = 1024 * 1024  # 每次读取1MB
            
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    
                    # 尝试解码
                    try:
                        chunks.append(chunk.decode(enc))
                    except UnicodeDecodeError:
                        # 解码失败，使用errors='ignore'
                        chunks.append(chunk.decode(enc, errors='ignore'))
                    
                    bytes_read += len(chunk)
                    
                    # 限制回调频率
                    current_time = time.time()
                    if current_time - last_callback_time >= callback_interval:
                        progress = min(100, int(bytes_read / file_size * 100))
                        progress_callback(filename, bytes_read, file_size, progress)
                        last_callback_time = current_time
            
            # 确保最后一次回调
            if bytes_read < file_size or last_callback_time == 0:
                progress_callback(filename, file_size, file_size, 100)
            
            return "".join(chunks)
            
        except UnicodeDecodeError:
            continue
    
    # 所有编码都失败，使用errors='ignore'
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
        progress_callback(filename, file_size, file_size, 100)
        return text


def _read_docx(path):
    """读取 .docx 文件
    
    Args:
        path: 文件路径
        
    Returns:
        str: 提取的文本内容
        
    Raises:
        ValueError: 需要安装 python-docx 库
    """
    try:
        from docx import Document
    except ImportError:
        raise ValueError("需要安装 python-docx: pip install python-docx")

    doc = Document(path)
    paragraphs = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)

    # 提取表格内容
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))

    return "\n\n".join(paragraphs) if paragraphs else ""


def _read_pdf(path):
    """读取 PDF 文件（简易文本提取）
    
    Args:
        path: 文件路径
        
    Returns:
        str: 提取的文本内容
        
    Raises:
        ValueError: 需要安装 pdfplumber 或 PyPDF2 库
    """
    try:
        import pdfplumber
    except ImportError:
        try:
            import PyPDF2
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                text = "\n".join(page.extract_text() for page in reader.pages)
            return text
        except ImportError:
            raise ValueError("需要安装 pdfplumber: pip install pdfplumber")

    with pdfplumber.open(path) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    return text


def _read_text(path):
    """读取纯文本文件，自动识别编码
    
    Args:
        path: 文件路径
        
    Returns:
        str: 文件内容
        
    Note:
        尝试多种编码（utf-8, gbk, gb2312, gb18030, latin-1）
        都失败时使用 errors='ignore' 忽略错误字符
    """
    encodings = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1"]
    for enc in encodings:
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


# =============================================================================
# 段落分割
# =============================================================================

def split_paragraphs(text, min_len=10):
    """将文本智能分割为段落
    
    Args:
        text: 输入文本
        min_len: 最小段落长度，默认为10
        
    Returns:
        list: 段落列表
        
    Strategy:
        1. 按空行分割（双换行）
        2. 如果段落太少，按单换行分割
        3. 如果段落仍然很少或太长，按句子分割并合并
    """
    if not text or not text.strip():
        return []

    text = text.strip()

    # 策略1: 按空行分割（双换行）
    paras = re.split(r"\n\s*\n", text)
    paras = [p.strip() for p in paras if p.strip() and len(p.strip()) >= min_len]

    # 策略2: 如果段落太少，按单换行分割
    if len(paras) <= 1:
        paras = [p.strip() for p in text.split("\n") if p.strip() and len(p.strip()) >= min_len]

    # 策略3: 段落仍然很少或段落太长，按句子分割
    if len(paras) <= 2 or any(len(p) > 3000 for p in paras):
        sentences = re.split(r"(?<=[。！？.!?\n])\s*", text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) >= min_len]
        # 合并短句
        merged = []
        buf = ""
        for s in sentences:
            if len(buf) + len(s) < 80:
                buf += s
            else:
                if buf:
                    merged.append(buf)
                buf = s
        if buf:
            merged.append(buf)
        paras = merged if merged else sentences

    return paras if paras else [text]


# =============================================================================
# TF-IDF 向量化
# =============================================================================

class TfidfVectorizer:
    """轻量级 TF-IDF 向量化器，使用字符 n-gram（适合中文）
    
    Attributes:
        max_features: 最大特征数
        ngram_range: n-gram范围
        vocab_: 词汇表
        idf_: 逆文档频率
        
    Example:
        >>> vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(2, 4))
        >>> vectors = vectorizer.fit_transform(documents)
    """
    
    def __init__(self, max_features=3000, ngram_range=(2, 4)):
        """初始化向量化器
        
        Args:
            max_features: 最大特征数，默认为3000
            ngram_range: 字符n-gram范围，默认为(2,4)
        """
        self.max_features = max_features
        self.ngram_range = ngram_range
        self.vocab_ = {}
        self.idf_ = []

    def _tokenize(self, text):
        """将文本转换为 n-gram 特征
        
        Args:
            text: 输入文本
            
        Returns:
            list: n-gram token列表
        """
        text = text.lower()
        tokens = []
        for n in range(self.ngram_range[0], self.ngram_range[1] + 1):
            for i in range(len(text) - n + 1):
                tokens.append(text[i : i + n])
        return tokens

    def fit_transform(self, documents):
        """拟合词汇表并转换文档为 TF-IDF 向量
        
        Args:
            documents: 文档列表
            
        Returns:
            list: TF-IDF向量列表
        """
        doc_freq = Counter()
        doc_tokens = []

        for doc in documents:
            tokens = self._tokenize(doc)
            doc_tokens.append(tokens)
            unique_tokens = set(tokens)
            for t in unique_tokens:
                doc_freq[t] += 1

        top_features = [t for t, _ in doc_freq.most_common(self.max_features)]
        self.vocab_ = {t: i for i, t in enumerate(top_features)}

        n_docs = len(documents)
        self.idf_ = []
        for term in top_features:
            df = doc_freq.get(term, 0)
            idf = math.log((n_docs + 1) / (df + 1)) + 1
            self.idf_.append(idf)

        vectors = []
        for tokens in doc_tokens:
            vec = [0.0] * len(top_features)
            tf = Counter(tokens)
            for term, count in tf.items():
                if term in self.vocab_:
                    idx = self.vocab_[term]
                    vec[idx] = (1 + math.log(count)) * self.idf_[idx]
            # L2 归一化
            norm = math.sqrt(sum(v * v for v in vec))
            if norm > 0:
                vec = [v / norm for v in vec]
            vectors.append(vec)

        return vectors

    def transform(self, documents):
        """转换新文档（使用已拟合的词汇表）
        
        Args:
            documents: 文档列表
            
        Returns:
            list: TF-IDF向量列表
        """
        return self.fit_transform(documents)


# =============================================================================
# 相似度计算
# =============================================================================

def cosine_similarity_batch(v1, vectors):
    """计算 v1 与一组向量的余弦相似度
    
    Args:
        v1: 查询向量
        vectors: 向量列表
        
    Returns:
        list: 相似度列表
        
    Note:
        使用批量点积计算，假设向量已L2归一化
    """
    if not vectors:
        return []
    return [sum(a * b for a, b in zip(v1, v)) for v in vectors]


def compute_similarity_matrix(vecs1, vecs2):
    """计算两个向量集合的相似度矩阵
    
    Args:
        vecs1: 第一个文档集合的向量列表
        vecs2: 第二个文档集合的向量列表
        
    Returns:
        list: 相似度矩阵，matrix[i][j] 表示 vecs1[i] 与 vecs2[j] 的相似度
        
    Time Complexity:
        O(n1 * n2 * d)，d为向量维度
    """
    n1, n2 = len(vecs1), len(vecs2)
    matrix = []
    for i in range(n1):
        row = cosine_similarity_batch(vecs1[i], vecs2)
        matrix.append(row)
    return matrix


# =============================================================================
# 最优匹配算法
# =============================================================================

def optimal_matching(sim_matrix):
    """求最优一对一匹配（贪心近似算法）
    
    Args:
        sim_matrix: 相似度矩阵
        
    Returns:
        list: 匹配列表，每项为(idx1, idx2, similarity)
        
    Algorithm:
        1. 将所有段落对按相似度降序排序
        2. 依次遍历，选取未匹配的相似度最高的配对
        3. 时间复杂度 O(n^2 * log(n))
        
    Note:
        使用贪心算法，适用于大多数场景
        对于严格要求最优解的场景，需要使用匈牙利算法
    """
    n1 = len(sim_matrix)
    n2 = len(sim_matrix[0]) if n1 > 0 else 0
    used_i, used_j = set(), set()
    matches = []

    # 按相似度从高到低排序
    pairs = []
    for i in range(n1):
        for j in range(n2):
            pairs.append((sim_matrix[i][j], i, j))
    pairs.sort(reverse=True)

    for sim, i, j in pairs:
        if i not in used_i and j not in used_j:
            matches.append((i, j, sim))
            used_i.add(i)
            used_j.add(j)

    return matches


def paragraph_max_scores(sim_matrix):
    """计算每个段落的最优匹配得分
    
    Args:
        sim_matrix: 相似度矩阵
        
    Returns:
        tuple: (file1_best, file2_best)
            - file1_best: 文件1每个段落的最佳匹配列表
            - file2_best: 文件2每个段落的最佳匹配列表
    """
    n1 = len(sim_matrix)
    n2 = len(sim_matrix[0]) if n1 > 0 else 0

    # 文件1每个段落找到最佳匹配
    file1_best = []
    for i in range(n1):
        best_j = max(range(n2), key=lambda j: sim_matrix[i][j])
        file1_best.append((best_j, sim_matrix[i][best_j]))

    # 文件2每个段落找到最佳匹配
    file2_best = []
    for j in range(n2):
        best_i = max(range(n1), key=lambda i: sim_matrix[i][j])
        file2_best.append((best_i, sim_matrix[best_i][j]))

    return file1_best, file2_best


# =============================================================================
# 文件信息
# =============================================================================

FILE_TYPE_LABELS = {
    "docx": "Word 文档",
    "doc":  "Word 旧版",
    "pdf":  "PDF 文档",
    "xlsx": "Excel 表格",
    "pptx": "PPT 演示",
    "text": "文本文件",
}


def get_file_info(path):
    """获取文件的元信息
    
    Args:
        path: 文件路径
        
    Returns:
        dict: 包含 filename, size, format, format_label, char_count, para_count 的字典
    """
    ext = os.path.splitext(path)[1].lower()
    fmt = _detect_format(path)
    text = read_file_text(path)
    paras = split_paragraphs(text)
    return {
        "filename": os.path.basename(path),
        "size": os.path.getsize(path),
        "format": fmt,
        "format_label": FILE_TYPE_LABELS.get(fmt, ext.upper()),
        "char_count": len(text),
        "word_count": len(text.replace(" ", "")),
        "para_count": len(paras),
    }


# =============================================================================
# 流式比较功能（支持大文件）
# =============================================================================

def compare_files_stream(text1, text2, batch_size=50, batch_delay=10):
    """流式比较两个文本，分批返回结果
    
    适用于大文件比较，可以实时显示进度
    
    Args:
        text1: 文件1文本内容
        text2: 文件2文本内容
        batch_size: 每批处理的段落数，默认50
        batch_delay: 每批处理后的延迟（毫秒），默认10
        
    Yields:
        dict: 每批比较结果，包含进度信息
        
    Example:
        for batch in compare_files_stream(text1, text2):
            if batch["type"] == "batch":
                print(f"进度: {batch['progress']}%")
            else:
                print(f"最终相似度: {batch['overall_similarity']}")
    """
    paras1 = split_paragraphs(text1)
    paras2 = split_paragraphs(text2)
    n1, n2 = len(paras1), len(paras2)
    
    # 合并向量化
    all_paras = paras1 + paras2
    vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(2, 4))
    all_vecs = vectorizer.fit_transform(all_paras)
    vecs1 = all_vecs[:n1]
    vecs2 = all_vecs[n1:]
    
    # 分批计算相似度矩阵
    total_batches = (n1 + batch_size - 1) // batch_size
    sim_matrix = []
    all_matches = []
    
    for batch_idx in range(total_batches):
        start_i = batch_idx * batch_size
        end_i = min(start_i + batch_size, n1)
        batch_vecs1 = vecs1[start_i:end_i]
        
        # 计算这批的相似度
        batch_matrix = compute_similarity_matrix(batch_vecs1, vecs2)
        sim_matrix.extend(batch_matrix)
        
        # 收集这批结果
        for i in range(len(batch_matrix)):
            global_i = start_i + i
            for j in range(len(batch_matrix[i])):
                all_matches.append({
                    "idx1": global_i,
                    "idx2": j,
                    "similarity": round(batch_matrix[i][j], 4),
                    "para1": paras1[global_i][:500],
                    "para2": paras2[j][:500],
                })
        
        # 计算当前进度
        progress = min(100, int((end_i / n1) * 100))
        
        # 按相似度排序，获取当前批次最佳匹配
        sorted_matches = sorted(all_matches, key=lambda x: x["similarity"], reverse=True)
        current_best = sorted_matches[:min(30, len(sorted_matches))]
        
        # 计算当前相似度指标
        if all_matches:
            flat_sims = [m["similarity"] for m in all_matches]
            current_avg = sum(flat_sims) / len(flat_sims)
            current_max = max(flat_sims)
        
        # 生成批次结果
        batch_result = {
            "type": "batch",
            "batch_index": batch_idx + 1,
            "total_batches": total_batches,
            "progress": progress,
            "processed_paras": end_i,
            "total_paras1": n1,
            "total_paras2": n2,
            "current_avg_similarity": round(current_avg if all_matches else 0, 4),
            "current_max_similarity": round(current_max if all_matches else 0, 4),
            "current_best_matches": current_best,
            "matrix_partial": batch_matrix,
        }
        
        yield batch_result
        
        # 批次间延迟
        if batch_delay > 0 and batch_idx < total_batches - 1:
            time.sleep(batch_delay / 1000.0)
    
    # 生成最终结果
    opt_matches = optimal_matching(sim_matrix)
    file1_best, file2_best = paragraph_max_scores(sim_matrix)
    
    # 计算最终指标
    opt_sim = sum(m[2] for m in opt_matches) / len(opt_matches) if opt_matches else 0
    avg_best_f1 = sum(s for _, s in file1_best) / len(file1_best) if file1_best else 0
    flat_sims = [sim_matrix[i][j] for i in range(n1) for j in range(n2)]
    overall_sim = sum(flat_sims) / len(flat_sims) if flat_sims else 0
    max_sim = max(flat_sims) if flat_sims else 0
    
    # 最优匹配段落对
    paired_paras = []
    for i, j, sim in opt_matches:
        paired_paras.append({
            "idx1": i,
            "idx2": j,
            "similarity": round(sim, 4),
            "para1": paras1[i],
            "para2": paras2[j],
        })
    paired_paras.sort(key=lambda x: x["idx1"])
    
    # 未配对的段落
    matched_i = {m[0] for m in opt_matches}
    matched_j = {m[1] for m in opt_matches}
    unmatched1 = [{"idx": i, "para": paras1[i]} for i in range(n1) if i not in matched_i]
    unmatched2 = [{"idx": j, "para": paras2[j]} for j in range(n2) if j not in matched_j]
    
    # 最终结果
    final_result = {
        "type": "final",
        "progress": 100,
        "filename1": "stream",
        "filename2": "stream",
        "paragraphs1": paras1,
        "paragraphs2": paras2,
        "num_paras1": n1,
        "num_paras2": n2,
        "similarity_matrix": sim_matrix,
        "overall_similarity": round(opt_sim, 4),
        "avg_all_pairs": round(overall_sim, 4),
        "max_similarity": round(max_sim, 4),
        "avg_best_f1": round(avg_best_f1, 4),
        "optimal_matches": opt_matches,
        "paired_paras": paired_paras,
        "unmatched_paras_1": unmatched1,
        "unmatched_paras_2": unmatched2,
        "best_matches": sorted(all_matches, key=lambda x: x["similarity"], reverse=True)[:30],
        "all_matches": all_matches,
    }
    
    yield final_result


# =============================================================================
# 主入口函数
# =============================================================================

def compare_files(path1, path2):
    """比较两个文件，返回完整结果
    
    Args:
        path1: 文件1路径
        path2: 文件2路径
        
    Returns:
        dict: 包含以下键的字典:
            - file_info_1, file_info_2: 文件信息
            - filename1, filename2: 文件名
            - paragraphs1, paragraphs2: 段落列表
            - num_paras1, num_paras2: 段落数量
            - similarity_matrix: 相似度矩阵
            - overall_similarity: 最优匹配平均相似度（主指标）
            - avg_all_pairs: 全量平均相似度
            - max_similarity: 全局最高相似度
            - avg_best_f1: 文件1平均最佳匹配
            - paired_paras: 已配对的段落详情
            - unmatched_paras_1, unmatched_paras_2: 未配对段落
            - compare_time: 比较耗时（秒）
            
    Note:
        相似度指标说明:
        - overall_similarity: 基于最优匹配的平均值，适合评估整体相似程度
        - avg_all_pairs: 所有段落对的平均值，可能受段落数量差异影响
        - max_similarity: 最高相似度，表示最相似的段落对
    """
    import time
    start_time = time.time()
    
    info1 = get_file_info(path1)
    info2 = get_file_info(path2)

    text1 = read_file_text(path1)
    text2 = read_file_text(path2)

    paras1 = split_paragraphs(text1)
    paras2 = split_paragraphs(text2)

    if not paras1 or not paras2:
        return {
            "error": "文件段落太少，无法比较",
            "paragraphs1": paras1,
            "paragraphs2": paras2,
            "file_info_1": info1,
            "file_info_2": info2,
        }

    # 合并向量化
    all_paras = paras1 + paras2
    vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(2, 4))
    all_vecs = vectorizer.fit_transform(all_paras)

    vecs1 = all_vecs[: len(paras1)]
    vecs2 = all_vecs[len(paras1) :]

    sim_matrix = compute_similarity_matrix(vecs1, vecs2)

    # 获取最优一对一匹配
    opt_matches = optimal_matching(sim_matrix)
    # 每个段落的最佳匹配
    file1_best, file2_best = paragraph_max_scores(sim_matrix)

    # 计算相似度指标
    opt_sim = sum(m[2] for m in opt_matches) / len(opt_matches) if opt_matches else 0
    avg_best_f1 = sum(s for _, s in file1_best) / len(file1_best) if file1_best else 0
    flat_sims = [sim_matrix[i][j] for i in range(len(paras1)) for j in range(len(paras2))]
    overall_sim = sum(flat_sims) / len(flat_sims) if flat_sims else 0
    max_sim = max(flat_sims) if flat_sims else 0

    # 最佳匹配列表
    matches = []
    for i in range(len(paras1)):
        for j in range(len(paras2)):
            matches.append(
                {
                    "idx1": i,
                    "idx2": j,
                    "similarity": round(sim_matrix[i][j], 4),
                    "para1": paras1[i][:500],
                    "para2": paras2[j][:500],
                }
            )
    matches.sort(key=lambda x: x["similarity"], reverse=True)

    # 最优匹配段落对
    paired_paras = []
    for i, j, sim in opt_matches:
        paired_paras.append(
            {
                "idx1": i,
                "idx2": j,
                "similarity": round(sim, 4),
                "para1": paras1[i],
                "para2": paras2[j],
            }
        )
    paired_paras.sort(key=lambda x: x["idx1"])

    # 未配对的段落
    matched_i = {m[0] for m in opt_matches}
    matched_j = {m[1] for m in opt_matches}
    unmatched1 = [{"idx": i, "para": paras1[i]} for i in range(len(paras1)) if i not in matched_i]
    unmatched2 = [{"idx": j, "para": paras2[j]} for j in range(len(paras2)) if j not in matched_j]

    compare_time = round(time.time() - start_time, 3)
    
    # 统计不同相似度级别的段落数
    high_count = sum(1 for p in paired_paras if p["similarity"] >= 0.9)
    medium_count = sum(1 for p in paired_paras if 0.5 <= p["similarity"] < 0.9)
    low_count = sum(1 for p in paired_paras if p["similarity"] < 0.5)
    
    return {
        "file_info_1": info1,
        "file_info_2": info2,
        "filename1": info1["filename"],
        "filename2": info2["filename"],
        "size1": len(text1),
        "size2": len(text2),
        "file_size1": info1["size"],
        "file_size2": info2["size"],
        "format1": info1["format_label"],
        "format2": info2["format_label"],
        "char_count1": info1["char_count"],
        "char_count2": info2["char_count"],
        "word_count1": info1["word_count"],
        "word_count2": info2["word_count"],
        "paragraphs1": paras1,
        "paragraphs2": paras2,
        "num_paras1": len(paras1),
        "num_paras2": len(paras2),
        "similarity_matrix": sim_matrix,
        "overall_similarity": round(opt_sim, 4),
        "avg_all_pairs": round(overall_sim, 4),
        "max_similarity": round(max_sim, 4),
        "avg_best_f1": round(avg_best_f1, 4),
        "optimal_matches": opt_matches,
        "paired_paras": paired_paras,
        "unmatched_paras_1": unmatched1,
        "unmatched_paras_2": unmatched2,
        "best_matches": matches[:30],
        "compare_time": compare_time,
        "high_similar_count": high_count,
        "medium_similar_count": medium_count,
        "low_similar_count": low_count,
    }


# =============================================================================
# Excel导出功能
# =============================================================================

def export_to_excel(result, output_path):
    """将查重结果导出到 Excel 文件
    
    Args:
        result: compare_files() 返回的结果字典
        output_path: Excel文件保存路径
        
    Returns:
        str: 保存的文件路径
        
    Excel结构:
        Sheet1 (查重概览):
            - 文件基本信息
            - 整体相似度指标
            - 相似度级别统计
            
        Sheet2 (详细对比):
            - 按相似度降序排列的段落对比
            - 包含段落索引、内容、相似度、级别
            
    Note:
        需要安装 openpyxl 库: pip install openpyxl
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    
    # 每次导出时重新读取配置
    config = load_config()
    level_names = parse_similarity_levels(config)
    
    # 从配置文件读取Excel格式配置
    header_color = config.get("ExcelFormat", "HeaderColor", fallback="FF4472C4")
    font_size = config.getint("ExcelFormat", "FontSize", fallback=11)
    header_font_size = config.getint("ExcelFormat", "HeaderFontSize", fallback=11)
    
    wb = Workbook()
    
    # 移除默认Sheet
    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])
    
    # 定义样式
    header_font = Font(bold=True, color="FFFFFF", size=header_font_size)
    header_fill = PatternFill(start_color=header_color, end_color=header_color, fill_type="solid")
    normal_font = Font(size=font_size)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    
    # =========================================================================
    # Sheet1: 整体情况汇总
    # =========================================================================
    ws1 = wb.create_sheet("查重概览", 0)
    
    # 第一部分：文件基本信息
    ws1.append(["文件查重比较报告"])
    ws1.merge_cells("A1:D1")
    title_cell = ws1["A1"]
    title_cell.font = Font(bold=True, size=14)
    title_cell.alignment = center_align
    
    ws1.append([])
    ws1.append(["文件基本信息"])
    ws1.merge_cells("A3:D3")
    ws1["A3"].font = header_font
    ws1["A3"].fill = header_fill
    ws1["A3"].alignment = center_align
    
    ws1.append(["项", "文件1", "文件2", "说明"])
    for col in range(1, 5):
        cell = ws1.cell(row=4, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    
    ws1.append(["文件名", result.get("filename1", ""), result.get("filename2", ""), ""])
    ws1.append(["文件大小", result.get("file_size1", ""), result.get("file_size2", ""), "字节"])
    ws1.append(["段落数量", result.get("num_paras1", ""), result.get("num_paras2", ""), "段"])
    ws1.append(["格式", result.get("format1", ""), result.get("format2", ""), ""])
    
    # 第二部分：整体相似度
    ws1.append([])
    ws1.append(["整体相似度"])
    ws1.merge_cells(f"A{ws1.max_row}:D{ws1.max_row}")
    ws1[f"A{ws1.max_row}"].font = header_font
    ws1[f"A{ws1.max_row}"].fill = header_fill
    ws1[f"A{ws1.max_row}"].alignment = center_align
    
    ws1.append(["最优匹配平均相似度", result.get("overall_similarity", 0) * 100, "", "基于段落最优匹配计算"])
    ws1.append(["全量段落平均相似度", result.get("avg_all_pairs", 0) * 100, "", "所有段落对的平均值"])
    ws1.append(["全局最高相似度", result.get("max_similarity", 0) * 100, "", ""])
    ws1.append(["文件1平均最佳匹配", result.get("avg_best_f1", 0) * 100, "", ""])
    
    # 第三部分：相似度级别统计
    ws1.append([])
    ws1.append(["相似度级别统计"])
    ws1.merge_cells(f"A{ws1.max_row}:D{ws1.max_row}")
    ws1[f"A{ws1.max_row}"].font = header_font
    ws1[f"A{ws1.max_row}"].fill = header_fill
    ws1[f"A{ws1.max_row}"].alignment = center_align
    
    # 统计每个级别的匹配对数量
    paired_paras = result.get("paired_paras", [])
    level_counts = {}
    for name, min_sim, max_sim, _ in level_names:
        count = sum(1 for p in paired_paras if min_sim <= p["similarity"] < max_sim)
        level_counts[name] = count
    
    ws1.append(["相似度级别", "数量", "占比", "颜色标记"])
    for col in range(1, 5):
        cell = ws1.cell(row=ws1.max_row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    
    for name, min_sim, max_sim, color in level_names:
        count = level_counts.get(name, 0)
        total = len(paired_paras) if paired_paras else 1
        percentage = (count / total) * 100 if total > 0 else 0
        ws1.append([name, count, f"{percentage:.1f}%", ""])
        # 标记示例单元格
        example_cell = ws1.cell(row=ws1.max_row, column=4)
        example_cell.fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
        example_cell.alignment = center_align
        example_cell.border = border
    
    # 应用样式
    for row in ws1.iter_rows(min_row=1, max_row=ws1.max_row, min_col=1, max_col=4):
        for cell in row:
            if cell.font != header_font:
                cell.font = normal_font
            if cell.border == Border():
                cell.border = border
            if cell.alignment == Alignment():
                cell.alignment = center_align
    
    # 设置列宽
    ws1.column_dimensions["A"].width = 20
    ws1.column_dimensions["B"].width = 30
    ws1.column_dimensions["C"].width = 30
    ws1.column_dimensions["D"].width = 20
    
    # =========================================================================
    # Sheet2: 详细结果展示
    # =========================================================================
    ws2 = wb.create_sheet("详细对比", 1)
    
    # 标题
    ws2.append(["段落详细对比"])
    ws2.merge_cells("A1:F1")
    ws2["A1"].font = Font(bold=True, size=14)
    ws2["A1"].alignment = center_align
    
    ws2.append([])
    
    # 表头
    ws2.append(["文件1段落索引", "文件2段落索引", "相似度", "文件1段落内容", "文件2段落内容", "相似度级别"])
    for col in range(1, 7):
        cell = ws2.cell(row=3, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = border
    
    # 按相似度从高到低排序
    sorted_pairs = sorted(paired_paras, key=lambda x: x["similarity"], reverse=True)
    
    for pair in sorted_pairs:
        sim = pair["similarity"]
        para1 = pair.get("para1", pair.get("para1", ""))
        para2 = pair.get("para2", pair.get("para2", ""))
        idx1 = pair["idx1"]
        idx2 = pair["idx2"]
        
        # 确定相似度级别和颜色
        level_name = "未知"
        fill_color = level_names[-1][3] if level_names else "FFE6E6E6"
        for name, min_sim, max_sim, color in level_names:
            if min_sim <= sim < max_sim:
                level_name = name
                fill_color = color
                break
        
        row_num = ws2.max_row + 1
        ws2.append([
            idx1,
            idx2,
            sim * 100,
            para1[:200],
            para2[:200],
            level_name
        ])
        
        # 应用样式
        for col in range(1, 7):
            cell = ws2.cell(row=row_num, column=col)
            cell.font = normal_font
            cell.border = border
            # 设置相似度列的颜色
            if col == 3:
                cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                cell.alignment = center_align
                # 根据背景色亮度决定文字颜色
                needs_white = False
                if len(fill_color) >= 8:
                    rgb = fill_color[2:]
                    r = int(rgb[0:2], 16)
                    g = int(rgb[2:4], 16)
                    b = int(rgb[4:6], 16)
                    brightness = (r * 299 + g * 587 + b * 114) / 1000
                    needs_white = brightness < 128
                cell.font = Font(bold=True, color="FFFFFF" if needs_white else "000000")
            elif col == 4 or col == 5:
                cell.alignment = left_align
            else:
                cell.alignment = center_align
    
    # 设置列宽
    ws2.column_dimensions["A"].width = 12
    ws2.column_dimensions["B"].width = 12
    ws2.column_dimensions["C"].width = 12
    ws2.column_dimensions["D"].width = 50
    ws2.column_dimensions["E"].width = 50
    ws2.column_dimensions["F"].width = 15
    
    # 保存文件
    wb.save(output_path)
    return output_path


# 保持向后兼容的别名
export_to_excel_incremental = export_to_excel
