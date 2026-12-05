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

  // Highlight this device's button and download card; on an Intel Mac swap the two Mac builds.
  if (os) {
    const tile = document.querySelector(`.hdl[data-os="${os}"]`);
    tile?.classList.add('here');
    document.getElementById('dl-' + os)?.classList.add('here');
    if (os === 'mac' && tile && intelMac()) {
      const main = tile.querySelector('.hdl-main'), alt = tile.querySelector('.hdl-alt');
      main.href = tile.dataset.intelHref;
      main.querySelector('small').textContent = tile.dataset.intelSmall;
      alt.href = tile.dataset.intelAltHref;
      alt.textContent = tile.dataset.intelAlt;
    }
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
