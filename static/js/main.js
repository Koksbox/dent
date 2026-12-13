(() => {
  'use strict';

  /* ——— Burger / more menu ——— */
  const burger = document.getElementById('burgerBtn');
  const mobileNav = document.getElementById('mobileNav');

  if (burger && mobileNav) {
    const header = document.querySelector('.site-header');
    const setOpen = (open) => {
      mobileNav.classList.toggle('is-open', open);
      mobileNav.hidden = !open;
      burger.setAttribute('aria-expanded', String(open));
      header?.classList.toggle('is-menu-open', open);
      document.body.classList.toggle('is-menu-open', open);
      const lockScroll = open && window.matchMedia('(max-width: 899px)').matches;
      document.body.style.overflow = lockScroll ? 'hidden' : '';
    };

    burger.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      setOpen(!mobileNav.classList.contains('is-open'));
    });

    mobileNav.querySelectorAll('a, button').forEach((el) => {
      el.addEventListener('click', () => {
        // leave booking buttons to open modal; still close menu
        setOpen(false);
      });
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && mobileNav.classList.contains('is-open')) {
        setOpen(false);
      }
    });

    document.addEventListener('click', (event) => {
      if (!mobileNav.classList.contains('is-open')) return;
      if (mobileNav.contains(event.target) || burger.contains(event.target)) return;
      setOpen(false);
    });
  }

  /* ——— Booking modal ——— */
  const bookingModal = document.getElementById('bookingModal');
  const bookingForm = document.getElementById('bookingForm');

  if (bookingModal && bookingForm) {
    const formView = bookingModal.querySelector('[data-booking-form-view]');
    const successView = bookingModal.querySelector('[data-booking-success-view]');
    const errorEl = bookingModal.querySelector('[data-booking-error]');
    const successText = bookingModal.querySelector('[data-booking-success-text]');
    const submitBtn = bookingForm.querySelector('.booking-submit');
    const phoneInput = bookingForm.querySelector('input[name="phone"]');
    let lastFocus = null;

    const getCsrf = () => {
      const input = bookingForm.querySelector('input[name="csrfmiddlewaretoken"]');
      return input ? input.value : '';
    };

    const formatPhone = (value) => {
      const digits = value.replace(/\D/g, '').slice(0, 11);
      let d = digits;
      if (!d) return '';
      if (d[0] === '8') d = `7${d.slice(1)}`;
      if (d[0] !== '7') d = `7${d}`;
      const parts = [
        '+7',
        d.slice(1, 4) ? ` (${d.slice(1, 4)}` : '',
        d.slice(1, 4) && d.length >= 4 ? ')' : '',
        d.slice(4, 7) ? ` ${d.slice(4, 7)}` : '',
        d.slice(7, 9) ? `-${d.slice(7, 9)}` : '',
        d.slice(9, 11) ? `-${d.slice(9, 11)}` : '',
      ];
      return parts.join('');
    };

    const openBooking = () => {
      lastFocus = document.activeElement;
      bookingModal.hidden = false;
      bookingModal.classList.add('is-open');
      document.body.classList.add('is-booking-open');
      formView.hidden = false;
      successView.hidden = true;
      errorEl.hidden = true;
      errorEl.textContent = '';
      bookingForm.reset();
      if (phoneInput) phoneInput.value = '+7';
      window.setTimeout(() => {
        bookingForm.querySelector('input[name="name"]')?.focus();
      }, 20);
    };

    const closeBooking = () => {
      bookingModal.classList.remove('is-open');
      bookingModal.hidden = true;
      document.body.classList.remove('is-booking-open');
      if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
    };

    document.querySelectorAll('[data-open-booking]').forEach((el) => {
      el.addEventListener('click', (event) => {
        event.preventDefault();
        openBooking();
      });
    });

    bookingModal.querySelectorAll('[data-booking-close]').forEach((el) => {
      el.addEventListener('click', closeBooking);
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && bookingModal.classList.contains('is-open')) {
        closeBooking();
      }
    });

    phoneInput?.addEventListener('input', () => {
      const start = phoneInput.selectionStart;
      const before = phoneInput.value;
      phoneInput.value = formatPhone(phoneInput.value);
      if (document.activeElement === phoneInput && before === phoneInput.value) {
        phoneInput.setSelectionRange(start, start);
      }
    });

    bookingForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      errorEl.hidden = true;
      errorEl.textContent = '';

      const name = bookingForm.name.value.trim();
      const phone = bookingForm.phone.value.trim();
      const consent = bookingForm.consent.checked;

      if (!name || name.length < 2) {
        errorEl.textContent = 'Укажите ФИО.';
        errorEl.hidden = false;
        bookingForm.name.focus();
        return;
      }
      if (phone.replace(/\D/g, '').length < 11) {
        errorEl.textContent = 'Укажите корректный номер телефона.';
        errorEl.hidden = false;
        bookingForm.phone.focus();
        return;
      }
      if (!consent) {
        errorEl.textContent = 'Нужно согласие на обработку персональных данных.';
        errorEl.hidden = false;
        return;
      }

      submitBtn.disabled = true;
      submitBtn.textContent = 'Отправляем…';

      try {
        const response = await fetch('/api/booking/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrf(),
          },
          body: JSON.stringify({ name, phone, consent: true }),
        });
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
          throw new Error(data.error || 'Не удалось отправить заявку. Попробуйте ещё раз.');
        }
        if (successText && data.message) successText.textContent = data.message;
        formView.hidden = true;
        successView.hidden = false;
      } catch (err) {
        errorEl.textContent = err.message || 'Ошибка отправки.';
        errorEl.hidden = false;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Отправить заявку';
      }
    });

    if (new URLSearchParams(window.location.search).get('booking') === '1') {
      openBooking();
    }
  }

  /* ——— Price list search / filters ——— */
  const priceRoot = document.querySelector('[data-price-catalog]');
  if (priceRoot) {
    const searchInput = priceRoot.querySelector('[data-price-search]');
    const countEl = priceRoot.querySelector('[data-price-count]');
    const emptyEl = document.querySelector('[data-price-empty]');
    const resetBtn = document.querySelector('[data-price-reset]');
    const items = [...document.querySelectorAll('[data-price-item]')];
    const groups = [...document.querySelectorAll('[data-price-group]')];
    const filterBtns = [...priceRoot.querySelectorAll('[data-price-filter]')];
    const categoryBtns = [...priceRoot.querySelectorAll('[data-price-category]')];

    let activeFilter = 'all';
    let activeCategory = 'all';

    const normalize = (value) =>
      (value || '').toLowerCase().replace(/ё/g, 'е').trim();

    const setPressed = (buttons, attr, value) => {
      buttons.forEach((btn) => {
        const on = btn.getAttribute(attr) === value;
        btn.classList.toggle('is-active', on);
        btn.setAttribute('aria-pressed', String(on));
      });
    };

    const matchItem = (el, query) => {
      if (activeCategory !== 'all' && el.dataset.category !== activeCategory) return false;
      if (activeFilter === 'priced' && el.dataset.priced !== '1') return false;
      if (activeFilter === 'promo' && el.dataset.promo !== '1') return false;
      if (!query) return true;
      const hay = normalize(el.dataset.search || el.textContent);
      return query.split(/\s+/).every((word) => hay.includes(word));
    };

    const apply = () => {
      const query = normalize(searchInput?.value || '');
      let visible = 0;

      items.forEach((el) => {
        const show = matchItem(el, query);
        el.hidden = !show;
        el.classList.toggle('is-hidden', !show);
        if (show) visible += 1;
      });

      groups.forEach((group) => {
        const any = [...group.querySelectorAll('[data-price-item]')].some(
          (el) => !el.classList.contains('is-hidden') && !el.hidden,
        );
        const showGroup =
          any && (activeCategory === 'all' || group.dataset.category === activeCategory);
        group.hidden = !showGroup;
        group.classList.toggle('is-hidden', !showGroup);
      });

      if (countEl) {
        if (query || activeFilter !== 'all' || activeCategory !== 'all') {
          countEl.textContent = `Найдено: ${visible}`;
        } else {
          countEl.textContent = `${items.length} позиций в прайсе`;
        }
      }

      if (emptyEl) emptyEl.hidden = visible > 0;
    };

    filterBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        activeFilter = btn.getAttribute('data-price-filter') || 'all';
        setPressed(filterBtns, 'data-price-filter', activeFilter);
        apply();
      });
    });

    categoryBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        activeCategory = btn.getAttribute('data-price-category') || 'all';
        setPressed(categoryBtns, 'data-price-category', activeCategory);
        apply();
      });
    });

    searchInput?.addEventListener('input', apply);
    resetBtn?.addEventListener('click', () => {
      if (searchInput) searchInput.value = '';
      activeFilter = 'all';
      activeCategory = 'all';
      setPressed(filterBtns, 'data-price-filter', 'all');
      setPressed(categoryBtns, 'data-price-category', 'all');
      apply();
      searchInput?.focus();
    });

    apply();
  }

  /* Highlight deep-linked service on detail pages */
  const hashTarget = window.location.hash;
  if (hashTarget && hashTarget.startsWith('#svc-')) {
    const target = document.querySelector(hashTarget);
    if (target) {
      target.classList.add('is-target');
      window.setTimeout(() => target.classList.remove('is-target'), 2600);
    }
  }

  /* ——— Services catalog: grouped directions + search ——— */
  const root = document.querySelector('[data-catalog]');
  if (!root) return;

  const searchInput = root.querySelector('[data-catalog-search]');
  const countEl = root.querySelector('[data-catalog-count]');
  const emptyEl = root.querySelector('[data-catalog-empty]');
  const resetBtn = root.querySelector('[data-catalog-reset]');
  const groups = [...root.querySelectorAll('[data-catalog-group]')];
  const jumpLinks = [...root.querySelectorAll('[data-catalog-jump]')];
  const items = [...root.querySelectorAll('[data-catalog-item]')];

  let activeJump = 'all';

  const normalize = (value) =>
    (value || '')
      .toLowerCase()
      .replace(/ё/g, 'е')
      .trim();

  const setJump = (value) => {
    activeJump = value;
    jumpLinks.forEach((link) => {
      const on = link.getAttribute('data-catalog-jump') === value;
      link.classList.toggle('is-active', on);
    });
  };

  const matchSearch = (el, query) => {
    if (!query) return true;
    const hay = normalize(el.dataset.search || el.textContent);
    return query.split(/\s+/).filter(Boolean).every((word) => hay.includes(word));
  };

  const apply = () => {
    const query = normalize(searchInput?.value || '');
    let visibleItems = 0;
    let visibleGroups = 0;

    groups.forEach((group) => {
      const slug = group.dataset.slug || '';
      const jumpOk = activeJump === 'all' || activeJump === slug;
      const groupItems = [...group.querySelectorAll('[data-catalog-item]')];
      let shownInGroup = 0;

      groupItems.forEach((el) => {
        const show = jumpOk && matchSearch(el, query);
        el.hidden = !show;
        el.classList.toggle('is-hidden', !show);
        if (show) {
          shownInGroup += 1;
          visibleItems += 1;
        }
      });

      const groupMatch = jumpOk && (shownInGroup > 0 || (!query && matchSearch(group, query)));
      const showGroup = jumpOk && (query ? shownInGroup > 0 : true);
      group.hidden = !showGroup;
      group.classList.toggle('is-hidden', !showGroup);
      if (showGroup) visibleGroups += 1;
    });

    if (countEl) {
      if (query || activeJump !== 'all') {
        countEl.textContent = `Найдено: ${visibleItems} услуг · ${visibleGroups} направлений`;
      } else {
        countEl.textContent = `${items.length} услуг · ${groups.length} направлений`;
      }
    }

    if (emptyEl) emptyEl.hidden = visibleItems > 0 || visibleGroups > 0;
  };

  jumpLinks.forEach((link) => {
    link.addEventListener('click', (event) => {
      const value = link.getAttribute('data-catalog-jump') || 'all';
      if (value === 'all') {
        event.preventDefault();
        setJump('all');
        apply();
        root.scrollIntoView({ behavior: 'smooth', block: 'start' });
        return;
      }
      setJump(value);
      apply();
    });
  });

  searchInput?.addEventListener('input', apply);

  resetBtn?.addEventListener('click', () => {
    if (searchInput) searchInput.value = '';
    setJump('all');
    apply();
    searchInput?.focus();
  });

  const params = new URLSearchParams(window.location.search);
  const q = params.get('q');
  const dir = params.get('dir') || params.get('category');
  if (q && searchInput) searchInput.value = q;
  if (dir) setJump(dir);

  setJump(activeJump);
  apply();
})();
