// Kept free of browser state so these behaviours can be tested directly.
export function clockReading(timestamp) {
  // All three hands must describe the same instant, in India Standard Time.
  const local = new Date(timestamp + 330 * 60 * 1000);
  const h = local.getUTCHours(), m = local.getUTCMinutes(), s = local.getUTCSeconds();
  return {
    angles: [(h % 12) * 30 + m / 2 + s / 120, m * 6 + s / 10, s * 6],
    label: local.toISOString().slice(11, 16) + ' IST'
  };
}

export function nextChoice(key, current, count) {
  if (count < 1) return null;
  switch (key) {
    case 'ArrowLeft': return (current + count - 1) % count;
    case 'ArrowRight': return (current + 1) % count;
    case 'Home': return 0;
    case 'End': return count - 1;
    default: return null;
  }
}

export function preferredTopic(query, drafts, fallback) {
  const requested = new URLSearchParams(query).get('topic');
  return drafts.has(requested) ? requested : fallback;
}

export function composeEmail(address, topic, body) {
  return 'mailto:' + address + '?subject=' + encodeURIComponent('Servieon Labs | ' + topic)
    + '&body=' + encodeURIComponent(body);
}

export async function copyDraft(text, writeText, fallback) {
  if (!text.trim()) return false;
  try {
    await writeText(text);
    return true;
  } catch {
    try { return Boolean(fallback()); }
    catch { return false; }
  }
}
