const operator = {
  "name": "Далакян Артур, самозанятый (плательщик НПД)",
  "address": "",
  "mail": "art.dalakyan@yandex.ru",
  "draft": true,
  "formEndpoint": "https://formspree.io/f/mpprjjyy",
  "version": "2026-12-18.1"
}
document.querySelectorAll('[data-field]').forEach(node => {
  node.textContent = operator[node.dataset.field] || 'адрес уточняется'
})
document.querySelectorAll('[data-mail]').forEach(node => {
  node.textContent = operator.mail
  if (/^[^@ ]+@[^@ ]+[.][^@ ]+$/.test(operator.mail)) {
    const link = document.createElement('a')
    link.href = 'mailto:' + operator.mail
    link.textContent = operator.mail
    node.replaceWith(link)
  }
})
if (!operator.draft) document.querySelector('[data-draft]')?.remove()
const contacts = document.querySelector('.contacts')
if (contacts) {
  const fitContacts = () => {
    const items = [...contacts.children]
    items.forEach(item => item.style.fontSize = '')
    const size = parseFloat(getComputedStyle(contacts).fontSize)
    const scale = Math.min(1, ...items.map(item => item.clientWidth / Math.max(1, item.scrollWidth)))
    if (scale < 1) items.forEach(item => item.style.fontSize = size * scale * .99 + 'px')
  }
  document.fonts.ready.then(fitContacts)
  window.addEventListener('resize', fitContacts)
}
