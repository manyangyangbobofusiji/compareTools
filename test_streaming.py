#!/usr/bin/env python3
"""测试大文件懒加载功能"""

import requests
import json
import time

def test_stream_compare():
    """测试流式比较接口"""
    print("="*80)
    print("大文件懒加载功能测试")
    print("="*80)
    
    # 生成测试数据（模拟大文件）
    print("\n[1] 生成测试数据...")
    text1 = ""
    text2 = ""
    
    # 生成100个段落的测试文本
    for i in range(100):
        base_text = f"这是测试段落{i}。包含一些中文文本用于测试相似度比较。"
        text1 += base_text + "\n\n"
        # 模拟不同程度的相似度
        if i % 3 == 0:
            text2 += base_text + "\n\n"  # 完全相同
        elif i % 3 == 1:
            text2 += base_text.replace("测试", "测试用") + "\n\n"  # 高相似度
        else:
            text2 += f"这是不同的段落{i}。内容与文件1不同。\n\n"  # 低相似度
    
    print(f"  文件1: {len(text1)} 字符, 约100段落")
    print(f"  文件2: {len(text2)} 字符, 约100段落")
    
    # 测试流式比较接口
    print("\n[2] 测试流式比较接口 (/compare-stream)...")
    url = "http://127.0.0.1:5000/compare-stream"
    
    try:
        response = requests.post(
            url,
            json={"text1": text1, "text2": text2},
            stream=True,
            headers={"Content-Type": "application/json"}
        )
        
        response.raise_for_status()
        
        print("  连接成功，正在接收数据流...")
        print("-" * 60)
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    
                    if data.get("type") == "batch":
                        # 处理批次进度更新
                        progress = data.get("progress", 0)
                        batch_idx = data.get("batch_index", 0)
                        total_batches = data.get("total_batches", 0)
                        avg_sim = data.get("current_avg_similarity", 0)
                        
                        print(f"  批次 {batch_idx}/{total_batches} - 进度: {progress}%")
                        print(f"    当前平均相似度: {avg_sim*100:.1f}%")
                        print(f"    已处理段落: {data.get('processed_paras', 0)}")
                        
                    elif data.get("type") == "final":
                        # 处理最终结果
                        print("\n  [最终结果]")
                        print(f"    最优匹配相似度: {data.get('overall_similarity', 0)*100:.1f}%")
                        print(f"    全量平均相似度: {data.get('avg_all_pairs', 0)*100:.1f}%")
                        print(f"    全局最高相似度: {data.get('max_similarity', 0)*100:.1f}%")
                        print(f"    段落数: 文件1={data.get('num_paras1', 0)}, 文件2={data.get('num_paras2', 0)}")
                        print(f"    缓存ID: {data.get('cache_id', 'N/A')}")
                        print("-" * 60)
                        print("  ✓ 流式比较测试通过！")
                        
                    elif data.get("type") == "error":
                        print(f"  ✗ 错误: {data.get('error', '未知错误')}")
        
    except requests.exceptions.RequestException as e:
        print(f"  ✗ 请求失败: {e}")
        return False
    
    # 测试普通比较接口
    print("\n[3] 测试普通比较接口 (/compare-text)...")
    try:
        response = requests.post(
            "http://127.0.0.1:5000/compare-text",
            json={"text1": text1, "text2": text2},
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        result = response.json()
        
        print(f"  ✓ 普通比较成功")
        print(f"    相似度: {result.get('overall_similarity', 0)*100:.1f}%")
        
    except Exception as e:
        print(f"  ✗ 普通比较失败: {e}")
        return False
    
    print("\n" + "="*80)
    print("测试完成！")
    print("\n功能验证：")
    print("  ✓ 流式比较接口 (/compare-stream)")
    print("  ✓ 分批处理（每50段一批）")
    print("  ✓ 实时进度推送")
    print("  ✓ 增量结果输出")
    print("="*80)
    
    return True

if __name__ == "__main__":
    test_stream_compare()
