// Minimal service worker so the pages can be installed as apps.
// It does not cache anything: license checks always use live data.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", () => {});
