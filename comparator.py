"""文件比较核心模块：段落分割、向量提取、相似度计算
支持 .docx / .txt / .md / .py / .json / .csv / .html 等多种格式
"""

import os
import re
import math
from collections import Counter


# ── 文件读取（格式自动识别） ──────────────────────────────────────

def _detect_format(path):
    """根据扩展名判断文件格式"""
    ext = os.path.splitext(path)[1].lower()
    mapping = {
        ".docx":  "docx",
        ".doc":   "docx",   # 旧版 .doc 也尝试用 python-docx 读取
        ".pdf":   "pdf",
        ".xlsx":  "xlsx",
        ".pptx":  "pptx",
    }
    return mapping.get(ext, "text")


def read_file_text(path):
    """读取文件，自动识别格式和编码，返回纯文本"""
    fmt = _detect_format(path)

    if fmt == "docx":
        return _read_docx(path)
    elif fmt == "pdf":
        return _read_pdf(path)
    else:
        return _read_text(path)


def _read_docx(path):
    """读取 .docx 文件"""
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

    # 也提取表格内容
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))

    return "\n\n".join(paragraphs) if paragraphs else ""


def _read_pdf(path):
    """读取 PDF 文件（简易文本提取）"""
    try:
        import pdfplumber
    except ImportError:
        try:
            import PyPDF2
        except ImportError:
            raise ValueError("需要安装 pdfplumber 或 PyPDF2: pip install pdfplumber")

        pages = []
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
        return "\n\n".join(pages)

    pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    return "\n\n".join(pages)


def _read_text(path):
    """读取纯文本文件，自动检测编码"""
    # 先用 chardet 检测编码
    encoding = _detect_encoding(path)

    try:
        with open(path, "r", encoding=encoding) as f:
            return f.read()
    except (UnicodeDecodeError, UnicodeError):
        # 降级方案：逐个编码尝试
        for enc in ["utf-8", "gbk", "gb2312", "gb18030", "big5", "shift-jis", "euc-kr", "latin-1"]:
            try:
                with open(path, "r", encoding=enc) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue
        raise ValueError(f"无法解码文件: {path}")


def _detect_encoding(path):
    """使用 chardet 检测文件编码"""
    try:
        import chardet
    except ImportError:
        return "utf-8"

    with open(path, "rb") as f:
        raw = f.read(10000)
        result = chardet.detect(raw)
        encoding = result.get("encoding", "utf-8")
        confidence = result.get("confidence", 0)

        # 低置信度时回退
        if confidence < 0.5:
            return "utf-8"

        # 归一化编码名
        encoding = encoding.lower().replace("-", "")
        mapping = {
            "utf8":        "utf-8",
            "utf8sig":     "utf-8-sig",
            "utf16":       "utf-16",
            "ascii":       "utf-8",
            "gb2312":      "gbk",
            "gb18030":     "gbk",
            "big5":        "big5",
            "shiftjis":    "shift-jis",
            "shift_jis":   "shift-jis",
            "euckr":       "euc-kr",
            "euc-kr":      "euc-kr",
            "iso88591":    "latin-1",
            "iso-8859-1":  "latin-1",
            "cp1252":      "windows-1252",
        }
        return mapping.get(encoding, encoding)


# ── 段落分割 ──────────────────────────────────────────────────────

def split_paragraphs(text, min_len=10):
    """将文本智能分割为段落"""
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


# ── TF-IDF 向量化（纯 Python） ────────────────────────────────────

class TfidfVectorizer:
    """轻量级 TF-IDF 向量化器，使用字符 n-gram（适合中文）"""

    def __init__(self, max_features=3000, ngram_range=(2, 4)):
        self.max_features = max_features
        self.ngram_range = ngram_range
        self.vocab_ = {}
        self.idf_ = []

    def _tokenize(self, text):
        """将文本转换为 n-gram 特征"""
        text = text.lower()
        tokens = []
        for n in range(self.ngram_range[0], self.ngram_range[1] + 1):
            for i in range(len(text) - n + 1):
                tokens.append(text[i : i + n])
        return tokens

    def fit_transform(self, documents):
        """拟合词汇表并转换文档为 TF-IDF 向量"""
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
            total_terms = len(tokens) or 1
            for i, term in enumerate(top_features):
                tf_val = tf.get(term, 0) / total_terms
                vec[i] = tf_val * self.idf_[i]
            vectors.append(vec)

        return vectors


# ── 相似度计算 ────────────────────────────────────────────────────

def cosine_similarity(vec1, vec2):
    """计算两个向量的余弦相似度"""
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def compute_similarity_matrix(vecs1, vecs2):
    """计算两组向量之间的相似度矩阵"""
    return [[cosine_similarity(v1, v2) for v2 in vecs2] for v1 in vecs1]


def optimal_matching(sim_matrix):
    """基于贪心算法的最优段落匹配（一对一）

    将所有 (i, j) 按相似度从高到低排序，逐对匹配，
    确保每个文件1的段落最多匹配一个文件2的段落，反之亦然。

    返回: [(idx1, idx2, similarity), ...]
    """
    n1 = len(sim_matrix)
    n2 = len(sim_matrix[0]) if n1 > 0 else 0
    min_n = min(n1, n2)

    # 收集所有配对，按相似度降序排列
    pairs = []
    for i in range(n1):
        for j in range(n2):
            pairs.append((sim_matrix[i][j], i, j))
    pairs.sort(reverse=True, key=lambda x: x[0])

    # 贪心选取最优匹配
    used_i = set()
    used_j = set()
    matches = []
    for sim, i, j in pairs:
        if len(matches) >= min_n:
            break
        if i not in used_i and j not in used_j:
            matches.append((i, j, sim))
            used_i.add(i)
            used_j.add(j)

    return matches


def paragraph_max_scores(sim_matrix):
    """每个段落的最佳匹配分数

    返回:
        file1_best: 文件1每个段落的最佳匹配 [(best_j, score), ...]
        file2_best: 文件2每个段落的最佳匹配 [(best_i, score), ...]
    """
    n1 = len(sim_matrix)
    n2 = len(sim_matrix[0]) if n1 > 0 else 0

    file1_best = []
    for i in range(n1):
        best_j = max(range(n2), key=lambda j: sim_matrix[i][j])
        file1_best.append((best_j, sim_matrix[i][best_j]))

    file2_best = []
    for j in range(n2):
        best_i = max(range(n1), key=lambda i: sim_matrix[i][j])
        file2_best.append((best_i, sim_matrix[best_i][j]))

    return file1_best, file2_best


# ── 文件信息 ──────────────────────────────────────────────────────

FILE_TYPE_LABELS = {
    "docx": "Word 文档",
    "pdf":  "PDF 文档",
    "xlsx": "Excel 表格",
    "pptx": "PPT 演示",
    "text": "文本文件",
}


def get_file_info(path):
    """获取文件的元信息"""
    ext = os.path.splitext(path)[1].lower()
    fmt = _detect_format(path)
    return {
        "filename": os.path.basename(path),
        "size": os.path.getsize(path),
        "format": fmt,
        "format_label": FILE_TYPE_LABELS.get(fmt, ext.upper()),
    }


# ── 主入口 ────────────────────────────────────────────────────────

def compare_files(path1, path2):
    """比较两个文件，返回完整结果"""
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

    # ── 基于最优匹配的相似度计算（不受顺序影响）──
    # 获取最优一对一匹配
    opt_matches = optimal_matching(sim_matrix)
    # 每个段落的最佳匹配
    file1_best, file2_best = paragraph_max_scores(sim_matrix)

    # 总体相似度：基于最优匹配的平均值
    opt_sim = sum(m[2] for m in opt_matches) / len(opt_matches) if opt_matches else 0
    # 文件1段落最佳匹配的平均值
    avg_best_f1 = sum(s for _, s in file1_best) / len(file1_best) if file1_best else 0
    # 全量平均（所有段落对）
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

    # 最优匹配段落对（已配对，用于逐段对比显示）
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

    # 未配对的段落（段落数不一致时多余的段落）
    matched_i = {m[0] for m in opt_matches}
    matched_j = {m[1] for m in opt_matches}
    unmatched1 = [{"idx": i, "para": paras1[i]} for i in range(len(paras1)) if i not in matched_i]
    unmatched2 = [{"idx": j, "para": paras2[j]} for j in range(len(paras2)) if j not in matched_j]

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
        "paragraphs1": paras1,
        "paragraphs2": paras2,
        "num_paras1": len(paras1),
        "num_paras2": len(paras2),
        "similarity_matrix": sim_matrix,
        # 三种相似度指标
        "overall_similarity": round(opt_sim, 4),       # 最优匹配平均（主指标）
        "avg_all_pairs": round(overall_sim, 4),         # 全量平均（参考）
        "max_similarity": round(max_sim, 4),            # 全局最高
        "avg_best_f1": round(avg_best_f1, 4),           # 文件1每段最佳匹配均值
        # 匹配结果
        "optimal_matches": opt_matches,                  # 原始 [(i,j,sim)]
        "paired_paras": paired_paras,                    # 已配对的段落详情
        "unmatched_paras_1": unmatched1,                 # 未配对的段落（文件1）
        "unmatched_paras_2": unmatched2,                 # 未配对的段落（文件2）
        "best_matches": matches[:30],
    }
