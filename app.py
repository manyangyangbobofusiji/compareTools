"""文件比较工具 - Flask Web 应用

提供文件比较的REST API接口，支持：
- 文件上传比较
- 文本直接比较
- 流式比较（支持大文件）
- Excel报告导出

Author: 文件查重工具开发团队
Version: 1.0.0
"""

import os
import sys
import uuid
import json
import tempfile
import webbrowser
import threading
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_from_directory,
)

from comparator import compare_files, export_to_excel


# =============================================================================
# 路径处理：支持 PyInstaller 打包
# =============================================================================

def get_templates_dir():
    """获取模板目录路径
    
    Returns:
        str: 模板目录的绝对路径
        
    Note:
        支持PyInstaller打包环境，优先从_MEIPASS目录读取
    """
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, "templates")
    return os.path.join(os.path.dirname(__file__), "templates")


def get_static_dir():
    """获取静态文件目录路径
    
    Returns:
        str: 静态文件目录的绝对路径
        
    Note:
        支持PyInstaller打包环境，优先从_MEIPASS目录读取
    """
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, "static")
    return os.path.join(os.path.dirname(__file__), "static")


# =============================================================================
# Flask应用初始化
# =============================================================================

app = Flask(
    __name__,
    template_folder=get_templates_dir(),
    static_folder=get_static_dir(),
    static_url_path="/static",
)

# 文件上传配置
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 最大上传50MB
app.config["UPLOAD_FOLDER"] = os.path.join(
    os.environ.get("TEMP", os.path.expanduser("~")),
    "file-compare-uploads",
)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# 用于临时存储比较结果，以便后续导出
# Key: UUID, Value: 比较结果字典
comparison_cache = {}


# =============================================================================
# 页面路由
# =============================================================================

@app.route("/")
def index():
    """渲染主页面
    
    Returns:
        HTML: 渲染后的index.html模板
    """
    return render_template("index.html")


# =============================================================================
# 文件比较接口
# =============================================================================

@app.route("/compare", methods=["POST"])
def compare():
    """接收两个文件并返回比较结果
    
    Request:
        POST表单 multipart/form-data:
            - file1: 文件1（必需）
            - file2: 文件2（必需）
    
    Returns:
        JSON: 包含比较结果的字典
        
    Error Responses:
        400: 未上传文件或文件名为空
        500: 比较过程中发生错误
        
    Note:
        支持的文件格式：.docx, .pdf, .txt, .md等
        上传文件会在比较完成后自动删除
    """
    # 检查是否上传了文件
    if "file1" not in request.files or "file2" not in request.files:
        return jsonify({"error": "请上传两个文件"}), 400

    f1 = request.files["file1"]
    f2 = request.files["file2"]

    if f1.filename == "" or f2.filename == "":
        return jsonify({"error": "请选择两个文件"}), 400

    # 保存上传文件（使用UUID重命名避免文件名冲突）
    ext1 = os.path.splitext(f1.filename)[1]
    ext2 = os.path.splitext(f2.filename)[1]
    path1 = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}{ext1}")
    path2 = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}{ext2}")
    f1.save(path1)
    f2.save(path2)

    try:
        # 执行文件比较
        result = compare_files(path1, path2)
        
        # 缓存结果用于后续导出
        cache_id = str(uuid.uuid4())
        comparison_cache[cache_id] = result
        result["cache_id"] = cache_id
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": f"比较失败: {str(e)}"}), 500
    finally:
        # 清理上传文件
        try:
            os.remove(path1)
            os.remove(path2)
        except OSError:
            pass


@app.route("/compare-text", methods=["POST"])
def compare_text():
    """接收两段文本并返回比较结果
    
    Request:
        POST JSON:
            - text1: 文本内容1（必需）
            - text2: 文本内容2（必需）
    
    Returns:
        JSON: 包含比较结果的字典
        
    Error Responses:
        400: 未提供JSON数据或文本为空
        500: 比较过程中发生错误
        
    Note:
        适用于用户直接粘贴文本进行比较的场景
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "请提供 JSON 数据"}), 400

    text1 = data.get("text1", "")
    text2 = data.get("text2", "")

    if not text1 or not text2:
        return jsonify({"error": "请提供两段文本"}), 400

    from comparator import (
        split_paragraphs,
        TfidfVectorizer,
        compute_similarity_matrix,
        optimal_matching,
        paragraph_max_scores,
    )

    # 段落分割
    paras1 = split_paragraphs(text1)
    paras2 = split_paragraphs(text2)

    if not paras1 or not paras2:
        return jsonify({"error": "文本段落太少"}), 400

    # 向量化
    all_paras = paras1 + paras2
    vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(2, 4))
    all_vecs = vectorizer.fit_transform(all_paras)

    vecs1 = all_vecs[: len(paras1)]
    vecs2 = all_vecs[len(paras1) :]

    # 计算相似度矩阵
    sim_matrix = compute_similarity_matrix(vecs1, vecs2)

    # 最优匹配
    opt_matches = optimal_matching(sim_matrix)
    file1_best, _ = paragraph_max_scores(sim_matrix)

    # 计算指标
    opt_sim = sum(m[2] for m in opt_matches) / len(opt_matches) if opt_matches else 0
    avg_best_f1 = sum(s for _, s in file1_best) / len(file1_best) if file1_best else 0

    # 构建最佳匹配列表
    matches = []
    for i in range(len(paras1)):
        for j in range(len(paras2)):
            matches.append(
                {
                    "idx1": i,
                    "idx2": j,
                    "similarity": round(sim_matrix[i][j], 4),
                    "para1": paras1[i][:300],
                    "para2": paras2[j][:300],
                }
            )
    matches.sort(key=lambda x: x["similarity"], reverse=True)

    # 已匹配段落对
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

    # 构建结果
    result = {
        "filename1": "文本1",
        "filename2": "文本2",
        "format1": "粘贴文本",
        "format2": "粘贴文本",
        "size1": len(text1),
        "size2": len(text2),
        "paragraphs1": paras1,
        "paragraphs2": paras2,
        "num_paras1": len(paras1),
        "num_paras2": len(paras2),
        "overall_similarity": round(opt_sim, 4),
        "avg_best_f1": round(avg_best_f1, 4),
        "best_matches": matches[:30],
        "paired_paras": paired_paras,
    }
    
    # 缓存结果
    cache_id = str(uuid.uuid4())
    comparison_cache[cache_id] = result
    result["cache_id"] = cache_id
    
    return jsonify(result)


@app.route("/compare-stream", methods=["POST"])
def compare_stream():
    """流式比较两个文本，通过SSE实时推送进度
    
    Request:
        POST JSON:
            - text1: 文本内容1（必需）
            - text2: 文本内容2（必需）
    
    Returns:
        text/event-stream: SSE事件流
            - batch: 批次进度更新
            - final: 最终比较结果
            - error: 错误信息
            
    Note:
        适用于大文件比较，可以实时显示处理进度
        每个批次处理完成后会推送当前进度
    """
    from flask import Response, stream_with_context
    from comparator import compare_files_stream, load_config
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "请提供 JSON 数据"}), 400
    
    text1 = data.get("text1", "")
    text2 = data.get("text2", "")
    
    if not text1 or not text2:
        return jsonify({"error": "请提供两段文本"}), 400
    
    # 读取配置获取批处理参数
    config = load_config()
    batch_size = config.getint("Performance", "BatchSize", fallback=50)
    batch_delay = config.getint("Performance", "BatchDelay", fallback=10)
    
    def generate():
        """生成SSE事件流"""
        try:
            for batch_result in compare_files_stream(text1, text2, batch_size, batch_delay):
                if batch_result["type"] == "batch":
                    # 批次进度更新
                    yield f"data: {json.dumps(batch_result, ensure_ascii=False)}\n\n"
                else:
                    # 最终结果，缓存用于导出
                    cache_id = str(uuid.uuid4())
                    final_for_cache = batch_result.copy()
                    # 移除大数据字段减少缓存占用
                    final_for_cache.pop("all_matches", None)
                    final_for_cache.pop("matrix_partial", None)
                    comparison_cache[cache_id] = final_for_cache
                    batch_result["cache_id"] = cache_id
                    yield f"data: {json.dumps(batch_result, ensure_ascii=False)}\n\n"
        except Exception as e:
            error_result = {"type": "error", "error": str(e)}
            yield f"data: {json.dumps(error_result, ensure_ascii=False)}\n\n"
    
    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )


@app.route("/export-excel", methods=["POST"])
def export_excel():
    """导出比较结果到Excel文件
    
    Request:
        POST JSON:
            - cache_id: 缓存ID（必需）
    
    Returns:
        application/vnd.openxmlformats-officedocument.spreadsheetml.sheet:
            Excel文件下载
            
    Error Responses:
        400: 未提供数据或缺少缓存ID
        404: 缓存不存在或已过期
        500: 导出过程发生错误
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "请提供数据"}), 400

    cache_id = data.get("cache_id")
    if not cache_id:
        return jsonify({"error": "缺少缓存 ID"}), 400

    result = comparison_cache.get(cache_id)
    if not result:
        return jsonify({"error": "缓存不存在或已过期"}), 400

    try:
        # 生成临时Excel文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_dir = tempfile.gettempdir()
        excel_path = os.path.join(temp_dir, f"file_comparison_{timestamp}.xlsx")

        # 导出Excel
        export_to_excel(result, excel_path)

        # 生成下载文件名
        filename = result.get("filename1", "file1") + "_vs_" + result.get("filename2", "file2") + ".xlsx"
        
        return send_from_directory(
            temp_dir,
            os.path.basename(excel_path),
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({"error": f"导出失败: {str(e)}"}), 500


# =============================================================================
# 辅助函数
# =============================================================================

def open_browser():
    """延迟打开浏览器
    
    Note:
        延迟1.5秒确保Flask服务器已启动
        使用守护线程避免阻塞主线程
    """
    import time
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5000")


# =============================================================================
# 应用入口
# =============================================================================

if __name__ == "__main__":
    """Flask开发服务器入口"""
    port = 5000
    
    print("=" * 50)
    print("  文件比较工具")
    print(f"  访问地址: http://127.0.0.1:{port}")
    print("  浏览器窗口将自动打开...")
    print("  Ctrl+C 停止服务")
    print("=" * 50)

    # 启动浏览器线程
    threading.Thread(target=open_browser, daemon=True).start()
    
    # 启动Flask服务器
    app.run(debug=False, host="127.0.0.1", port=port)
