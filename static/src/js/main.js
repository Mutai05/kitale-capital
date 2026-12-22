/**
 * Kitale Capital — Main JavaScript
 *
 * HTMX and Alpine.js are served from the compiled local static assets.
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

  ["htmx:afterRequest", "htmx:sendError", "htmx:timeout", "htmx:sendAbort"].forEach(function (eventName) {
    document.body.addEventListener(eventName, function (evt) {
      releaseSubmittingForm(evt.detail.elt);
    });
  });

  // Show toast messages
  initToasts();

  // Reveal public page sections as they enter the viewport.
  initScrollReveals();
});

function initScrollReveals() {
  const main = document.querySelector("#main");
  if (
    !main ||
    !("IntersectionObserver" in window) ||
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    return;
  }

  const sections = Array.from(main.children).filter(function (element) {
    return element.matches("section, article");
  });
  if (!sections.length) {
    return;
  }

  const observer = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.08, rootMargin: "0px 0px -6% 0px" }
  );

  sections.forEach(function (section, index) {
    section.classList.add("scroll-reveal");
    section.style.setProperty(
      "--reveal-delay",
      `${Math.min(index * 70, 210)}ms`
    );

    const bounds = section.getBoundingClientRect();
    if (bounds.top < window.innerHeight * 0.92 && bounds.bottom > 0) {
      section.classList.add("is-visible");
    } else {
      observer.observe(section);
    }
  });
}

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

function releaseSubmittingForm(requestElement) {
  const form = requestElement instanceof HTMLFormElement
    ? requestElement
    : requestElement instanceof Element
      ? requestElement.closest("form")
      : null;

  if (!form || form.dataset.submitting !== "true") {
    return;
  }

  form.querySelectorAll('[data-submit-lock="true"]').forEach(function (button) {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    delete button.dataset.submitLock;
  });
  delete form.dataset.submitting;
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
    button.dataset.submitLock = "true";
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
  });
  form.dataset.submitting = "true";
});
