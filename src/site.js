// Reality File Transfer site: point the main button at the right download, mark that card, open screenshots large.
(() => {
  const ua = navigator.userAgent;
  const plat = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '';
  const os = /pico/i.test(ua) ? 'pico'
    : /Win/i.test(plat) || /Windows/i.test(ua) ? 'win'
    : (/Mac/i.test(plat) || /Macintosh/i.test(ua)) && !('ontouchend' in document) ? 'mac'
    : '';

  // Intel or Apple silicon? Browsers only hint at it through the GPU name; default to Apple silicon.
  const intelMac = () => {
    try {
      const gl = document.createElement('canvas').getContext('webgl');
      const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
      const r = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : '';
      return /Intel|AMD|Radeon|NVIDIA/i.test(r) && !/Apple/i.test(r);
    } catch { return false; }
  };

  const btn = document.querySelector('[data-primary]');
  if (btn && os) {
    let href = btn.dataset[os];
    if (os === 'mac' && intelMac()) href = document.querySelector('[data-file="mac-x64"]').href;
    btn.href = href;
    btn.querySelector('span').textContent = btn.dataset['label' + os[0].toUpperCase() + os.slice(1)];
    if (os === 'mac') document.querySelector('[data-intel]').hidden = false;
    document.getElementById('dl-' + os)?.classList.add('here');
  }

  // Screenshots open at full size.
  const box = document.querySelector('.lightbox');
  const img = box && box.querySelector('img');
  document.querySelectorAll('button.zoom').forEach((b) => b.addEventListener('click', () => {
    const src = b.querySelector('img');
    img.src = src.dataset.full;
    img.alt = src.alt;
    box.showModal();
  }));
  box?.addEventListener('click', () => box.close());
})();
