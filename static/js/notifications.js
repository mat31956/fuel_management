(() => {
  const POLL_MS = 2000;

  function getEl(id) {
    return document.getElementById(id);
  }

  function setBadge(count) {
    const badge = getEl('notifications-badge');
    if (!badge) return;

    const safeCount = Number.isFinite(count) ? count : 0;
    if (safeCount > 0) {
      badge.textContent = String(safeCount);
      badge.classList.remove('d-none');
      badge.setAttribute('aria-label', `${safeCount} unread notifications`);
    } else {
      badge.textContent = '';
      badge.classList.add('d-none');
      badge.setAttribute('aria-label', 'No unread notifications');
    }
  }

  function clearExistingItems(menu) {
    menu
      .querySelectorAll('li[data-notification-item], li#notifications-empty')
      .forEach((el) => el.remove());
  }

  function renderEmpty(menu) {
    const li = document.createElement('li');
    li.id = 'notifications-empty';
    li.className = 'px-3 py-2 text-muted small';
    li.textContent = 'No notifications yet.';
    menu.appendChild(li);
  }

  function renderItems(menu, items) {
    if (!Array.isArray(items) || items.length === 0) {
      renderEmpty(menu);
      return;
    }

    for (const item of items) {
      const li = document.createElement('li');
      li.dataset.notificationItem = '1';

      const a = document.createElement('a');
      a.className = 'dropdown-item';
      a.href = item?.open_url || '#';

      const row = document.createElement('div');
      row.className = 'd-flex justify-content-between gap-3';

      const left = document.createElement('div');
      left.className = 'flex-grow-1';

      const title = document.createElement('div');
      if (!item?.is_read) title.classList.add('fw-semibold');
      title.textContent = item?.title || '';
      left.appendChild(title);

      if (item?.message) {
        const msg = document.createElement('div');
        msg.className = 'small text-muted';
        msg.textContent = item.message;
        left.appendChild(msg);
      }

      const time = document.createElement('div');
      time.className = 'small text-muted text-nowrap';
      time.textContent = item?.created_at_display || '';

      row.appendChild(left);
      row.appendChild(time);
      a.appendChild(row);
      li.appendChild(a);
      menu.appendChild(li);
    }
  }

  function updateMenu(data) {
    const menu = getEl('notifications-menu');
    if (!menu) return;

    clearExistingItems(menu);
    renderItems(menu, data?.items);
  }

  function getPollUrl() {
    const url = getEl('notifications-menu')?.dataset?.pollUrl;
    if (url) return url;
    return '/accounts/notifications/poll/';
  }

  let inFlight = false;

  async function pollOnce() {
    if (document.hidden) return;
    if (inFlight) return;

    const menu = getEl('notifications-menu');
    if (!menu) return;

    inFlight = true;
    try {
      const res = await fetch(getPollUrl(), {
        method: 'GET',
        headers: { Accept: 'application/json' },
        cache: 'no-store',
        credentials: 'same-origin',
      });

      if (!res.ok) return;
      const data = await res.json();

      setBadge(Number(data?.unread_count) || 0);
      updateMenu(data);
    } catch {
      // Ignore transient errors (network/server restart).
    } finally {
      inFlight = false;
    }
  }

  function start() {
    const menu = getEl('notifications-menu');
    if (!menu) return;

    pollOnce();
    setInterval(pollOnce, POLL_MS);
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) pollOnce();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
