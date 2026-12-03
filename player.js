(() => {
  const player = document.getElementById('anime-player');
  if (!player) return;

  const saveUrl = player.dataset.saveUrl;
  const csrfToken = player.dataset.csrf;
  const startPosition = Number(player.dataset.startPosition || 0);
  let lastSaved = -1;

  player.addEventListener('loadedmetadata', () => {
    if (startPosition > 0 && Number.isFinite(player.duration) && startPosition < player.duration - 3) {
      player.currentTime = startPosition;
    }
  });

  async function saveProgress() {
    if (!saveUrl || !Number.isFinite(player.currentTime)) return;
    const position = Math.floor(player.currentTime);
    if (position < 1 || position === lastSaved) return;
    lastSaved = position;
    try {
      await fetch(saveUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({ position_sec: position }),
        credentials: 'same-origin',
        keepalive: true,
      });
    } catch (error) {
      lastSaved = -1;
    }
  }

  player.addEventListener('timeupdate', () => {
    if (Math.floor(player.currentTime) % 15 === 0) saveProgress();
  });
  player.addEventListener('pause', saveProgress);
  player.addEventListener('ended', () => {
    lastSaved = -1;
    saveProgress();
  });
  window.addEventListener('pagehide', saveProgress);
})();
