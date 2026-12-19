/**
 * Kitale Capital — Main JavaScript
 *
 * HTMX and Alpine.js are loaded via CDN in the base template.
 * This file handles any additional JS that doesn't belong in a component.
 */

// HTMX global CSRF configuration
document.addEventListener("DOMContentLoaded", function () {
  // Attach CSRF token to all HTMX requests
  document.body.addEventListener("htmx:configRequest", function (evt) {
    const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]");
    if (csrfToken) {
      evt.detail.headers["X-CSRFToken"] = csrfToken.value;
    }
  });

  // Scroll to top of HTMX-swapped content
  document.body.addEventListener("htmx:afterSwap", function (evt) {
    // Only scroll if the target is not in the viewport
    const target = evt.detail.target;
    if (target && !isInViewport(target)) {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });

  // Show toast messages
  initToasts();
});

function isInViewport(el) {
  const rect = el.getBoundingClientRect();
  return rect.top >= 0 && rect.top <= window.innerHeight;
}

function initToasts() {
  const toasts = document.querySelectorAll("[data-toast]");
  toasts.forEach(function (toast) {
    setTimeout(function () {
      toast.style.opacity = "0";
      toast.style.transition = "opacity 0.5s";
      setTimeout(() => toast.remove(), 500);
    }, 5000);
  });
}

document.addEventListener("submit", function (event) {
  const form = event.target;
  if (!(form instanceof HTMLFormElement) || form.dataset.submitting === "true") {
    return;
  }

  const submitters = form.querySelectorAll('button[type="submit"], input[type="submit"]');
  submitters.forEach(function (button) {
    if (button.disabled) {
      return;
    }
    button.dataset.originalLabel = button.innerHTML;
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
  });
  form.dataset.submitting = "true";
});
