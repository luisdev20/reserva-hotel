/* Resaltado de sintaxis sin dependencias externas.
   Se ejecuta antes de imprimir el PDF con Edge/Chrome. */
(function () {
  const escapeHtml = (s) => s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  const tokenRe = /(\/\/[^\n]*|#[^\n]*|"[^"\n]*"|'[^'\n]*'|@[A-Za-z_]\w*|\b(?:abstract|async|await|boolean|break|case|catch|class|const|continue|default|delete|do|double|else|enum|export|extends|false|final|finally|float|for|from|function|if|implements|import|in|instanceof|int|interface|let|long|new|null|of|package|private|protected|public|readonly|record|return|sealed|short|static|super|switch|synchronized|this|throw|throws|true|try|typeof|var|void|volatile|while|String|LocalDate|LocalDateTime|List|Optional|Long|Integer|Double|Boolean)\b|\b\d+(?:\.\d+)?\b)/g;

  function highlight(text, lang) {
    const safe = escapeHtml(text);
    if (lang === 'conf') {
      return safe.replace(/(#[^\n]*)/g, '<span class="tok-com">$1</span>');
    }
    return safe.replace(tokenRe, (m) => {
      if (m.startsWith('//') || m.startsWith('#')) return '<span class="tok-com">' + m + '</span>';
      if (m.startsWith('"') || m.startsWith("'")) return '<span class="tok-str">' + m + '</span>';
      if (m.startsWith('@')) return '<span class="tok-ann">' + m + '</span>';
      if (/^\d/.test(m)) return '<span class="tok-num">' + m + '</span>';
      return '<span class="tok-key">' + m + '</span>';
    });
  }

  document.querySelectorAll('.code').forEach((code) => {
    const lang = code.dataset.lang || 'java';
    code.querySelectorAll('.lc').forEach((line) => {
      line.innerHTML = highlight(line.textContent, lang);
    });
  });
})();
