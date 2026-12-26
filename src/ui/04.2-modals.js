  // [SEC-04.2] SHARED UI & MODALS · JS · modal veil/card core
  /* ---------- modal core ---------- */
  openModal(html, dismissable) {
    this.closeModal();
    const veil = document.createElement('div');
    veil.className = 'modal-veil';
    veil.innerHTML = `<div class="modal">${html}</div>`;
    if (dismissable) veil.addEventListener('mousedown', e => { if (e.target === veil) this.closeModal(); });
    document.getElementById('modal-root').appendChild(veil);
    this._veil = veil; this.modalOpen = true;
    return veil;
  },
  closeModal() {
    if (this._veil) { this._veil.remove(); this._veil = null; }
    this.modalOpen = false;
  },

