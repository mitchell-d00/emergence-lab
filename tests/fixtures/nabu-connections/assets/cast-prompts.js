'use strict';
(() => {
  for (const button of document.querySelectorAll('[data-copy-starter]')) {
    button.addEventListener('click', async () => {
      const source = document.getElementById(button.dataset.copyStarter);
      const status = button.parentElement.querySelector('.starter-status');
      if (!source || !status) return;
      try {
        if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(source.textContent);
        status.textContent = 'Copied. Paste it into your chat.';
      } catch {
        status.textContent = 'Select the starter text above and copy it manually.';
      }
    });
  }
})();
