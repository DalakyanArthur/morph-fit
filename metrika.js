(() => {
  if (window.__morphMetrikaReady) return
  window.__morphMetrikaReady = true
  const id = 115196359
  const src = 'https://mc.yandex.ru/metrika/tag.js'
  window.ym = window.ym || function () { (window.ym.a = window.ym.a || []).push(arguments) }
  window.ym.l = Date.now()
  if (![...document.scripts].some(script => script.src.split('?')[0] === src)) {
    const script = document.createElement('script')
    script.async = true
    script.src = src + '?id=' + id
    document.head.appendChild(script)
  }
  window.ym(id, 'init', {
    ssr: true, webvisor: true, clickmap: true, ecommerce: 'dataLayer',
    referrer: document.referrer, url: location.href, accurateTrackBounce: true, trackLinks: true
  })
  setTimeout(() => {
    if (typeof window.ym === 'function') window.ym(id, 'notBounce')
  }, 5000)
  window.morphGoal = name => {
    if (typeof window.ym === 'function') window.ym(id, 'reachGoal', name)
  }
  document.addEventListener('click', event => {
    if (event.target.closest('.cta')) window.morphGoal('cta_click')
  })
})()
