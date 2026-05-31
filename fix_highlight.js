  function highlightCommonParts(text, compareText) {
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
    
    const compareCharSet = new Set(compareText.split(''));
    for (let i = 0; i < textChars.length; i++) {
      if (!isMatched[i] && compareCharSet.has(textChars[i])) {
        isMatched[i] = true;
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
  }
