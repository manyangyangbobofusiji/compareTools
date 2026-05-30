"""文件比较工具 - Flask Web 应用"""

import os
import sys
import uuid
import json
import webbrowser
import threading

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_from_directory,
    abort,
)

from comparator import compare_files

# ── 路径处理：支持 PyInstaller 打包 ──────────────────────────────
def get_templates_dir():
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, "templates")
    return os.path.join(os.path.dirname(__file__), "templates")


def get_static_dir():
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, "static")
    return os.path.join(os.path.dirname(__file__), "static")


app = Flask(
    __name__,
    template_folder=get_templates_dir(),
    static_folder=get_static_dir(),
    static_url_path="/static",
)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB max upload
app.config["UPLOAD_FOLDER"] = os.path.join(
    os.environ.get("TEMP", os.path.expanduser("~")),
    "file-compare-uploads",
)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/compare", methods=["POST"])
def compare():
    """接收两个文件并返回比较结果"""
    # 检查是否上传了文件
    if "file1" not in request.files or "file2" not in request.files:
        return jsonify({"error": "请上传两个文件"}), 400

    f1 = request.files["file1"]
    f2 = request.files["file2"]

    if f1.filename == "" or f2.filename == "":
        return jsonify({"error": "请选择两个文件"}), 400

    # 保存上传文件
    ext1 = os.path.splitext(f1.filename)[1]
    ext2 = os.path.splitext(f2.filename)[1]
    path1 = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}{ext1}")
    path2 = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}{ext2}")
    f1.save(path1)
    f2.save(path2)

    try:
        result = compare_files(path1, path2)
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
    """接收两段文本并返回比较结果"""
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

    paras1 = split_paragraphs(text1)
    paras2 = split_paragraphs(text2)

    if not paras1 or not paras2:
        return jsonify({"error": "文本段落太少"}), 400

    all_paras = paras1 + paras2
    vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(2, 4))
    all_vecs = vectorizer.fit_transform(all_paras)

    vecs1 = all_vecs[: len(paras1)]
    vecs2 = all_vecs[len(paras1) :]

    sim_matrix = compute_similarity_matrix(vecs1, vecs2)

    # 最优匹配
    opt_matches = optimal_matching(sim_matrix)
    file1_best, _ = paragraph_max_scores(sim_matrix)

    opt_sim = sum(m[2] for m in opt_matches) / len(opt_matches) if opt_matches else 0
    avg_best_f1 = sum(s for _, s in file1_best) / len(file1_best) if file1_best else 0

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

    return jsonify(
        {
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
    )


def open_browser():
    """延迟打开浏览器"""
    import time
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    port = 5000
    print("=" * 50)
    print("  文件比较工具")
    print(f"  访问地址: http://127.0.0.1:{port}")
    print("  浏览器窗口将自动打开...")
    print("  Ctrl+C 停止服务")
    print("=" * 50)

    threading.Thread(target=open_browser, daemon=True).start()
    app.run(debug=False, host="127.0.0.1", port=port)
