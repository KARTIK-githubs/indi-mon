const form = document.querySelector('#identify');
const input = document.querySelector('#photo');
const preview = document.querySelector('#preview');
const drop = document.querySelector('#drop-zone');
const progress = document.querySelector('#progress');
let previewUrl;

function showPhoto(file) {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = file ? URL.createObjectURL(file) : undefined;
  preview.hidden = !previewUrl;
  if (previewUrl) preview.src = previewUrl;
  else preview.removeAttribute('src');
}

input.addEventListener('change', () => showPhoto(input.files[0]));
drop.addEventListener('dragover', event => {
  if (!event.dataTransfer.types.includes('Files')) return;
  event.preventDefault();
  drop.dataset.drag = 'true';
});
drop.addEventListener('dragleave', () => delete drop.dataset.drag);
drop.addEventListener('drop', event => {
  event.preventDefault();
  delete drop.dataset.drag;
  const file = event.dataTransfer.files[0];
  if (!file) return;
  const transfer = new DataTransfer();
  transfer.items.add(file);
  input.files = transfer.files;
  showPhoto(file);
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  const data = new FormData(form, event.submitter);
  if (event.submitter?.name === 'sample') {
    data.delete('photo');
    const image = event.submitter.querySelector('img');
    showPhoto();
    preview.src = image.src;
    preview.hidden = false;
  }
  const submits = [...form.querySelectorAll('button[type="submit"]')];
  submits.forEach(button => button.disabled = true);
  progress.textContent = 'Analyzing the image…';
  try {
    const response = await fetch(form.action, {method: 'POST', body: data});
    const html = new DOMParser().parseFromString(await response.text(), 'text/html');
    const result = html.querySelector('#result');
    if (!result) throw new Error('Missing result');
    document.querySelector('#result').replaceWith(result);
    result.focus();
    progress.textContent = '';
  } catch {
    progress.textContent = 'The result could not be loaded. Please try again.';
  } finally {
    submits.forEach(button => button.disabled = false);
  }
});
