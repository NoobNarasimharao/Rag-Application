export function generateSessionId(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

export function getSessionId(): string {
  let sessionId = localStorage.getItem('isro_session_id');
  if (!sessionId) {
    sessionId = generateSessionId();
    localStorage.setItem('isro_session_id', sessionId);
  }
  return sessionId;
}

export function clearSessionId(): void {
  localStorage.removeItem('isro_session_id');
}
