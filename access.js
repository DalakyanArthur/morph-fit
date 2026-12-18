const form = document.querySelector('#waitlist')
const feedback = document.querySelector('#feedback')
const submit = form.querySelector('.send')

form.addEventListener('submit', async event => {
  event.preventDefault()
  if (submit.disabled || !form.reportValidity()) return
  submit.disabled = true
  feedback.className = ''
  feedback.textContent = 'Отправляем заявку…'
  const data = {
    email: form.elements.email.value.trim(),
    _subject: 'Morph Fit — заявка на ранний доступ'
  }
  try {
    const response = await fetch(form.action, {
      method: 'POST',
      headers: {'Content-Type':'application/json', 'Accept':'application/json'},
      body: JSON.stringify(data),
      signal: AbortSignal.timeout(30000)
    })
    if (!response.ok) throw Error()
    window.morphGoal?.('signup')
    form.reset()
    form.hidden = true
    feedback.textContent = 'Заявка отправлена. Когда откроем доступ, приглашение придёт на указанную почту.'
  } catch {
    feedback.className = 'error'
    feedback.textContent = 'Не удалось отправить заявку. Попробуй ещё раз.'
  } finally {
    submit.disabled = false
  }
})
