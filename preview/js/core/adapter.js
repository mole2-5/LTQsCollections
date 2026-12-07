/* 平台适配层：网页预览用 WebAdapter 本地 mock 所有平台能力。
   业务层只调用 H.platform.*，代码中不出现任何 wx. / tt. 判断。 */
(function (H) {
  'use strict';
  class WebAdapter {
    constructor() { this.name = 'web'; this.mock = true; }
    vibrate(pattern) {
      if (navigator.vibrate) { try { navigator.vibrate(pattern); } catch (e) { /* 能力不可用则静默 */ } }
    }
    share(payload) {
      if (navigator.share) return navigator.share(payload).catch(function () { return false; });
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(location.href).then(function () { return true; });
      }
      return Promise.resolve(false);
    }
    getSystemInfo() {
      return {
        platform: 'web', mock: true,
        touch: ('ontouchstart' in window) || navigator.maxTouchPoints > 0,
        dpr: window.devicePixelRatio || 1,
        width: window.innerWidth, height: window.innerHeight
      };
    }
    storageAvailable() {
      try { localStorage.setItem('__probe__', '1'); localStorage.removeItem('__probe__'); return true; }
      catch (e) { return false; }
    }
    safeArea() {
      return { top: 'env(safe-area-inset-top)', bottom: 'env(safe-area-inset-bottom)' };
    }
  }
  H.PlatformAdapter = WebAdapter;
})(window.Hanoi = window.Hanoi || {});
