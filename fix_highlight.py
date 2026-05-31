#!/usr/bin/env python3
"""修复高亮功能bug"""

import re

def fix_highlight_function():
    """修复 highlightCommonParts 函数"""
    with open('templates/index.html', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定义旧函数模式
    old_pattern = r'  function highlightCommonParts\(text, compareText\) \{[\s\S]*?\n  \}'
    
    # 新函数
    new_func = '''  function highlightCommonParts(text, compareText) {
    if (!text || !compareText) {
      return escHtml(text || '') || '<span class="match-normal"></span>';
    }
    
    const textChars = text.split('');
    const isMatched = new Array(textChars.length).fill(false);
    
    const minMatchLen = 2;
    for (let i = 0; i < textChars.length - minMatchLen + 1; i++) {
      for (let len = Math.min(20, textChars.length - i); len >= minMatchLen; len--) {
        const substring = textChars.slice(i, i + len).join('');
        if (compareText.includes(substring)) {
          for (let j = i; j < i + len; j++) {
            isMatched[j] = true;
          }
          i += len - 1;
          break;
        }
      }
    }
    
    let result = '';
    let inMatch = false;
    for (let i = 0; i < textChars.length; i++) {
      const char = textChars[i];
      const matched = isMatched[i];
      
      if (matched && !inMatch) {
        result += '<span class="match-highlight">';
        inMatch = true;
      } else if (!matched && inMatch) {
        result += '</span>';
        inMatch = false;
      }
      
      result += escHtml(char);
    }
    
    if (inMatch) {
      result += '</span>';
    }
    
    return result;
  }'''
    
    # 替换
    new_content = re.sub(old_pattern, new_func, content)
    
    if new_content == content:
        print("未找到旧函数，可能已经被修改")
        return False
    
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✓ 高亮函数已修复")
    return True

if __name__ == "__main__":
    fix_highlight_function()
