#!/usr/bin/env python3
"""测试高亮功能"""

def test_highlight_function():
    """测试修复后的高亮函数"""
    print("测试高亮功能修复".center(60, "="))
    
    # 测试用例
    test_cases = [
        {
            "name": "完全相同",
            "text1": "Python 的应用领域非常广泛，包括 web 开发、数据分析、人工智能、科学计算、自动化测试、网络爬虫、游戏开发等。",
            "text2": "Python 的应用领域非常广泛，包括 web 开发、数据分析、机器学习、科学计算、自动化测试、网络爬虫、游戏开发等。",
        },
        {
            "name": "部分相似",
            "text1": "这是一段测试文本，用于验证高亮功能是否正常工作。",
            "text2": "这段文本用于测试，验证功能是否正常工作。",
        },
        {
            "name": "中文匹配",
            "text1": "文件查重工具是一个非常有用的应用程序。",
            "text2": "文件比较工具是一个非常有用的应用。",
        },
    ]
    
    print("\n测试用例:")
    for i, tc in enumerate(test_cases, 1):
        print(f"\n[{i}] {tc['name']}")
        print(f"  文件1: {tc['text1'][:50]}...")
        print(f"  文件2: {tc['text2'][:50]}...")
        
        # 模拟新算法的匹配逻辑
        text_chars = list(tc['text1'])
        is_matched = [False] * len(text_chars)
        compare_text = tc['text2']
        
        min_match_len = 2
        for i_char in range(len(text_chars) - min_match_len + 1):
            for length in range(min(len(text_chars) - i_char, 20), min_match_len - 1, -1):
                substring = ''.join(text_chars[i_char:i_char+length])
                if substring in compare_text:
                    for j in range(i_char, i_char + length):
                        is_matched[j] = True
                    break
        
        matched_count = sum(is_matched)
        match_pct = (matched_count / len(text_chars)) * 100
        print(f"  匹配字符数: {matched_count}/{len(text_chars)} ({match_pct:.1f}%)")
        
        # 显示匹配结果
        result = []
        for char, matched in zip(text_chars, is_matched):
            if matched:
                result.append(f"\033[91m{char}\033[0m")  # 红色高亮
            else:
                result.append(char)
        print(f"  高亮结果: {''.join(result)[:60]}...")
    
    print("\n" + "="*60)
    print("测试完成！")
    print("\n注意：新算法会高亮两个文本中相同的连续字符序列（至少2个字符）")

if __name__ == "__main__":
    test_highlight_function()
